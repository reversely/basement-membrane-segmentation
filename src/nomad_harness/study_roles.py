"""Trusted grants and numeric return checks for prospective search work.

Training and inference are separate calls. The controller owns the feature
cache and materializes only the arrays needed for the grant. No study, search,
fold, field or cache key enters the isolated process.
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
import shutil
import sys
import tempfile
import time

import numpy as np
from threadpoolctl import threadpool_info

from . import encoder, grid_features, pitch_control, role_numeric, sampling, study_build
from .contrast_probe import half_contrast
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .isolation import run_numeric
from .ledger import canonical, digest_bytes
from .methods import sample_indices
from .metrics import calibrate
from .research import digest
from .study_recipe import Procedure


SHAPE = tuple(MANIFEST['shape_yx'])
FIELDS = MANIFEST['fields']


def blas_threads(config):
    """Use the original benchmark's solver concurrency unless explicitly registered."""
    threads = config.get('blas_threads')
    if threads is None:
        observed = {x['num_threads'] for x in threadpool_info() if x['user_api'] == 'blas'}
        if len(observed) != 1:
            raise ValueError('Register one BLAS thread count in the study manifest')
        threads = observed.pop()
    if type(threads) is not int or threads <= 0:
        raise ValueError('Invalid BLAS concurrency')
    return threads


@dataclass(frozen=True)
class Split:
    search: str
    fold: str
    phase: str = 'inner'
    offset: int = 0

    def __post_init__(self):
        if self.search not in GROUPS or self.fold not in GROUPS:
            raise ValueError('Unknown study scope')
        if self.phase not in ('inner', 'adaptive', 'confirmation', 'outer'):
            raise ValueError('Unknown study phase')
        if (self.phase == 'outer') != (self.search == self.fold):
            raise ValueError('Wrong development or outer partition')
        if type(self.offset) is not int or self.offset != (10000 if self.phase == 'confirmation' else 0):
            raise ValueError('Wrong training draw for phase')

    @property
    def training(self):
        return tuple(f for f, v in MARKED.items() if v['group'] not in (self.search, self.fold))

    @property
    def targets(self):
        return tuple(f for f, v in FIELDS.items() if v['group'] == self.fold)

    def accepts_frozen(self, source):
        """Only a matched development map may refer back to an inner fit."""
        original = Split(**source)
        if original == self:
            return True
        return self.phase == 'adaptive' and original == Split(self.search, self.fold)


def seal(record):
    return dict(record, receipt=digest(record))


def verify(record):
    if digest({k:v for k,v in record.items() if k != 'receipt'}) != record.get('receipt'):
        raise ValueError('Modified numeric receipt')


def object_path(storage, key):
    if type(key) is not str or len(key) != 64 or set(key) - set('0123456789abcdef'):
        raise ValueError('Invalid content key')
    path = Path(storage)/'objects'/(key+'.npy')
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1 or encoder.sha256(path) != key:
        raise ValueError('Missing or changed numeric object')
    return path


def load(storage, key, shape=SHAPE, kind=np.float32):
    return role_numeric.array(object_path(storage, key), shape, kind)


def _check_scope(split, locks):
    if split.phase != 'outer':
        if locks is not None:
            raise ValueError('A private worker cannot receive global selection state')
        return None
    if not locks or set(locks) != set(GROUPS):
        raise ValueError('All searches must be locked before outer work')
    for group, decision in locks.items():
        verify(decision)
        if decision['search'] != group or decision['state'] not in ('locked', 'blocked'):
            raise ValueError('Incomplete decision barrier')
    return digest(locks)


def _mount_state(storage, root, fitted):
    verify(fitted)
    procedure = Procedure(**fitted['procedure'])
    if (set(fitted['state']) != set(procedure.schema())
            or fitted['fitted_state_hash'] != digest(fitted['state'])):
        raise ValueError('Unexpected fitted state')
    for key, artifact in fitted['state'].items():
        path = object_path(storage, artifact)
        role_numeric.array(path, *procedure.schema()[key])
        shutil.copyfile(path, root/(key+'.npy'))


def _source(config, storage, procedure, image, pitch, dest, models, progress):
    """Read only the requested clean per-image feature entries. Validate before copying."""
    pixels, step = pitch_control.resample(image, pitch, procedure.pitch)
    inputs = dict(image=digest_bytes(image.tobytes()), pitch_nm=pitch, working_pitch_nm=step,
                  working_image=digest_bytes(pixels.tobytes()), working_shape=list(pixels.shape), grids=[])
    if not procedure.encoded:
        return inputs
    identity = config['encoder_identity']
    if identity['recipe'] != encoder.RECIPE:
        raise ValueError('Changed extraction protocol')
    inputs['encoder'] = digest(identity)
    for i, (offset, stride) in enumerate(procedure.grids):
        if (offset, stride) == (0, encoder.CORE):
            cache = Path(config['encoder_cache'])
            key, _ = encoder.cache_spec(pixels, identity)
            if not (cache/(key+'.json')).is_file():
                if 'model' not in models:
                    models['model'] = encoder.load_encoder(Path(config['encoder_checkpoint']),
                                                           identity['checkpoint_sha256'])
                encoder.extract_cache(cache, pixels, identity, models['model'], progress=progress)
            tokens, meta = encoder.open_cache(cache, pixels, identity)
            checksum = meta['sha256']
        else:
            cache = Path(config.get('study_grid_cache', Path(storage)/'grid-cache'))
            tokens, checksum = grid_features.features(config, cache, pixels, models, offset, stride, progress)
        target = dest.with_suffix(f'.tokens-{i}.npy')
        shutil.copyfile(tokens.filename, target)
        if encoder.sha256(target) != checksum:
            raise ValueError('Changed feature volume in transit')
        inputs['grids'].append(dict(offset=offset, stride=stride, tokens=checksum))
    return inputs


@contextmanager
def _grant(storage, candidate, expected):
    storage = Path(storage)
    storage.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=storage, prefix='grant-') as tmp:
        root = Path(tmp)
        code, data, out = root/'source', root/'input', root/'output'
        package = study_build.package(candidate)
        study_build.stage(code, package, expected)
        data.mkdir()
        yield code, data, out


def _call(config, code, data, out, request, allowed, observe, runtime):
    request['blas_threads'] = blas_threads(config)
    (data/'request.json').write_text(canonical(request), encoding='utf-8')
    args = [sys.executable, code/'policy'/'study_worker.py', data]
    if runtime is None:
        usage = run_numeric(args, [code, data], out, timeout=config['worker_timeout_seconds'])
    else:
        from .study_runtime import isolated
        usage = isolated(runtime, code, data, out, config['worker_timeout_seconds'])
    usage.update(role=request['role'], blas_threads=request['blas_threads'],
                 input_bytes=sum(p.stat().st_size for p in data.iterdir()),
                 output_bytes=sum(p.stat().st_size for p in out.iterdir()))
    if observe:
        observe(usage)
    if usage['returncode']:
        raise RuntimeError(f"Isolated {request['role']} exited {usage['returncode']} "+usage['log'][-1500:])
    if {path.name for path in out.iterdir()} != {v+'.npy' for v in allowed} | {'worker.log'}:
        raise ValueError('Missing or unexpected role outputs')
    return {k:v for k,v in usage.items() if k != 'log'}


def _verify_head(out, procedure):
    state = {k:role_numeric.array(out/(k+'.npy'), *schema) for k,schema in procedure.schema().items()}
    for key in ('scale', 'native_scale'):
        if key in state and np.any(state[key] <= 0):
            raise ValueError('Invalid training scale')
    if not 0 < int(state['iterations'][0]) < 1000:
        raise ValueError('Invalid solver convergence')
    if procedure.method == 'N':
        from .capacity_control import projection
        if not np.array_equal(state['matrix'], projection()):
            raise ValueError('Incorrect projection')
    return int(state['iterations'][0])


def _publish(storage, out, name):
    return role_numeric.publish(Path(storage)/'objects', out/(name+'.npy'))


def train(config, storage, split, procedure, *, build, candidate=None, reuse=None, locks=None,
          models=None, progress=None, observe=None, runtime=None):
    started, cpu = time.monotonic(), time.process_time()
    barrier = _check_scope(split, locks)
    if (reuse is None) != (procedure.head == procedure):
        raise ValueError('A map intervention must reuse its frozen parent')
    if candidate is not None and procedure.branch not in ('B-local', 'B-global'):
        raise ValueError('Feature revision does not match procedure')
    if reuse is not None:
        verify(reuse)
        if (reuse['procedure'] != procedure.head.record() or not split.accepts_frozen(reuse['split'])
                or reuse['build'] != build or reuse['barrier'] != barrier
                or reuse['usage']['blas_threads'] != blas_threads(config)):
            raise ValueError('Wrong source for frozen calibration')
    models = {} if models is None else models
    with _grant(storage, candidate, build) as (code, data, out):
        training = split.training
        groups = {f:MARKED[f]['group'] for f in training}
        regions = sorted(set(groups.values()))
        masks, coordinates, sources, names = {}, {}, {}, {}
        for i, field in enumerate(training):
            image, mask, pitch = study_field(field, Path(config['data_root']))
            indices = sample_indices(mask, 'study', int(field[1:])+split.offset)
            if len(indices) != 8192:
                raise ValueError('Incomplete balanced draw')
            plane = data/f'plane-{i:02d}.npz'
            np.savez(plane, image=image, pitch=pitch, mask=mask, group=regions.index(groups[field]),
                     coordinates=indices)
            sources[field] = _source(config, storage, procedure, image, pitch, plane, models, progress)
            sources[field]['drawing'] = digest_bytes(mask.tobytes())
            masks[field], coordinates[field], names[field] = mask, indices.tolist(), plane.stem
        coords = digest(coordinates)
        if reuse:
            if reuse['coordinate_digest'] != coords:
                raise ValueError('Calibration coordinates changed')
            _mount_state(storage, data, reuse)
        request = dict(role='calibrate' if reuse else 'fit', procedure=procedure.record(),
                       revision=candidate is not None)
        allowed = [*names.values(), 'threshold', *([] if reuse else procedure.schema())]
        usage = _call(config, code, data, out, request, allowed, observe, runtime)
        threshold = role_numeric.array(out/'threshold.npy', (), np.float64).item()
        scores = {f:role_numeric.array(out/(name+'.npy'), SHAPE, np.float32) for f,name in names.items()}
        if any(np.ptp(v) == 0 for v in scores.values()) or calibrate(scores, masks, groups) != threshold:
            raise ValueError('Training maps or exact grouped calibration did not verify')
        iterations = reuse['iterations'] if reuse else _verify_head(out, procedure)
        state = reuse['state'] if reuse else {k:_publish(storage, out, k) for k in procedure.schema()}
        return seal(dict(split=asdict(split), procedure=procedure.record(), build=build, barrier=barrier,
                         train_fields=list(training), coordinate_digest=coords, sources=sources,
                         state=state, fitted_state_hash=digest(state), iterations=iterations, threshold=threshold,
                         training_scores={f:_publish(storage, out, name) for f,name in names.items()},
                         frozen_from=reuse['receipt'] if reuse else None, usage=usage,
                         seconds=time.monotonic()-started, cpu_seconds=time.process_time()-cpu+usage['cpu_seconds']))


def _clean(config, field, probe):
    spec = FIELDS[field]['image']
    image = _read_array(Path(config['data_root']), spec, SHAPE)
    pitch = spec['axis_i_step_nm']
    if probe == 'half_contrast':
        image = half_contrast(image)
    elif probe in ('identity', 'coarse', 'round_trip'):
        if round(pitch, 3) != 3.377:
            raise ValueError('Digital sampling probes require fine fields')
        if probe == 'identity':
            pixels, step = sampling.area_image(image, pitch, pitch)
            if not np.array_equal(pixels, image) or step != pitch:
                raise ValueError('Changed identity grid')
            image = pixels
        elif probe == 'round_trip':
            image = sampling.centers(sampling.area_image(image, pitch, pitch_control.TARGET_NM)[0], SHAPE)
    elif probe != 'original':
        raise ValueError('Unknown frozen probe')
    return image, pitch


def infer(config, storage, fit, field, *, candidate=None, locks=None, alignment=False,
          probe='original', models=None, progress=None, observe=None, runtime=None):
    started, cpu = time.monotonic(), time.process_time()
    verify(fit)
    split = Split(**fit['split'])
    procedure = Procedure(**fit['procedure'])
    if (fit['barrier'] != _check_scope(split, locks) or field not in split.targets
            or fit['usage']['blas_threads'] != blas_threads(config)
            or fit['train_fields'] != list(split.training) or field in fit['train_fields']):
        raise ValueError('Inference outside the granted partition')
    if alignment and (procedure != Procedure('W+E') or probe != 'original' or split.phase != 'inner'):
        raise ValueError('Invalid half-field control')
    if probe != 'original' and (split.phase == 'outer' or procedure.head != procedure or procedure.pitch != 'native'):
        raise ValueError('Frozen diagnostic outside development scope')
    if probe == 'coarse':
        procedure = Procedure(procedure.method, pitch='fixed')
    with _grant(storage, candidate, fit['build']) as (code, data, out):
        _mount_state(storage, data, fit)
        image, pitch = _clean(config, field, probe)
        plane = data/'input.npz'
        np.savez(plane, image=image, pitch=pitch)
        np.save(data/'threshold.npy', np.float64(fit['threshold']), allow_pickle=False)
        source = _source(config, storage, procedure, image, pitch, plane, {} if models is None else models, progress)
        allowed = ['score', 'mask', 'prediction_seconds']
        if alignment:
            allowed.append('displaced')
        request = dict(role='infer', procedure=procedure.record(), revision=candidate is not None, alignment=alignment)
        usage = _call(config, code, data, out, request, allowed, observe, runtime)
        score = role_numeric.array(out/'score.npy', SHAPE, np.float32)
        mask = role_numeric.array(out/'mask.npy', SHAPE, np.bool_)
        elapsed = role_numeric.array(out/'prediction_seconds.npy', (), np.float64).item()
        if (not 0 < elapsed <= usage['worker_seconds'] or np.ptp(score) == 0
                or not np.array_equal(mask, score >= fit['threshold'])):
            raise ValueError('Invalid prediction or mask threshold')
        if alignment:
            role_numeric.array(out/'displaced.npy', SHAPE, np.float32)
        assets = {key:_publish(storage, out, key) for key in allowed if key != 'prediction_seconds'}
        return seal(dict(field=field, probe=probe, fit=fit['receipt'], source=source, **assets,
                         prediction_seconds=elapsed, usage=usage, seconds=time.monotonic()-started,
                         cpu_seconds=time.process_time()-cpu+usage['cpu_seconds']))
