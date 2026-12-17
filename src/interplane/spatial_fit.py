"""Recover a frozen pair's training contract and fit only a four-input residual and bias."""
from math import ceil
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import numpy as np
from sklearn.preprocessing import StandardScaler

from nomad_harness import frontier_fitting, loss_fitting, loss_validation, role_numeric
from nomad_harness.ledger import digest_bytes
from nomad_harness.trial_control import digest, sha256, source, write
from . import paired_heads


WORKER = Path(__file__).with_name('spatial_worker.py')
ARMS = ('pointwise', 'spatial')


def sources():
    files = (__file__, WORKER, paired_heads.__file__, loss_fitting.WORKER, loss_fitting.__file__,
             frontier_fitting.__file__, loss_validation.__file__, role_numeric.__file__)
    return {Path(file).name: source(file) for file in files}


def supervision(data, fold):
    """Reproduce both depth training hashes before discarding their 393-column inputs."""
    reg = paired_heads._authority(data)
    rows, _, _, _, prior, mass = data.batch(fold, dict(routing='split', assignment='parent'))
    recipe = reg['recipe'].copy()
    del recipe['width']
    parents = {}
    for name in (data.primary, data.other):
        ref = data.parent['fits'][fold][name]
        if (ref['source'] != digest(data.patch) or ref['revision'] != data.plan['revision']
                or ref['weights'] != mass or mass is None or ref['seed'] != recipe['seed']
                or ref['fold'] != fold or ref['arm'] != name or ref['activation'] != 'tanh'
                or any(ref[k] != prior[k] for k in ('coordinate_digest', 'train_fields', 'validation_fields',
                                                    'iterations', 'permutations', 'inputs'))):
            raise ValueError('Different training inputs, optimizer or supervision at the two depths')
        parents[name] = ref['fitted_state_hash']
    batch = {k: rows[k] for k in ('y', 'mass', 'lengths')}
    proof = dict(parents=parents, source=digest(data.patch), revision=data.plan['revision'],
                 registration=digest(reg), recipe=recipe, rows=len(batch['y']), sites=len(rows['sites']),
                 weights=mass, **{k: prior[k] for k in ('coordinate_digest', 'train_fields', 'validation_fields',
                                                        'seed', 'iterations', 'permutations')})
    return batch, proof


def standardize(arm, batch, x, sites, base, base_sites):
    """Fit the four scales on the sampled training rows only. Keep the late logits unchanged."""
    if arm not in ARMS:
        raise ValueError('Unknown residual arm')
    for values, offset, count in ((x, base, len(batch['y'])), (sites, base_sites, int(batch['lengths'].sum()))):
        if (values.shape != (count, 4) or offset.shape != (count,)
                or values.dtype != np.float32 or offset.dtype != np.float32
                or not np.isfinite(values).all() or not np.isfinite(offset).all()
                or not np.array_equal(offset, (values[:, 0] + values[:, 1]) / 2)):
            raise ValueError('Expected aligned logit columns and their frozen late average')
        if arm == 'pointwise' and not np.array_equal(values[:, 2:], np.tanh(values[:, :2])):
            raise ValueError('The pointwise control must use only the two central logits')
    scaler = StandardScaler().fit(x)
    if (scaler.var_ <= 0).any():
        raise ValueError('Degenerate residual training column')
    arrays = dict(batch, x=scaler.transform(x), sites=scaler.transform(sites), base=base, base_sites=base_sites)
    return arrays, dict(mean=scaler.mean_, scale=scaler.scale_)


def _collect(output, proof):
    def take(key, shape, dtype):
        return role_numeric.array(output/(key+'.npy'), shape, dtype)

    recipe = proof['recipe']
    epochs = recipe['epochs']
    initial = take('initialization', (32,), np.uint8).tobytes().hex()
    draws = [v.tobytes().hex() for v in take('permutations', (epochs, 32), np.uint8)]
    steps = take('iterations', (), np.int64).item()
    losses = take('training_loss', (epochs,), np.float64)
    penalties = take('penalties', (epochs,), np.float64)
    if (initial != digest_bytes(np.zeros(5, dtype=np.float32).tobytes())
            or steps != epochs * ceil(proof['rows']/recipe['batch']) or steps != proof['iterations']
            or draws != proof['permutations'] or (losses < 0).any()
            or (penalties < 0).any() or (penalties > 1).any() or not penalties.any()):
        raise ValueError('Unexpected initialization, update order, step count or centerline loss')
    state = dict(coefficients=take('coefficients', (4,), np.float32), bias=take('bias', (1,), np.float32))
    peak = take('peak_bytes', (), np.int64).item()
    if peak<=0:
        raise ValueError('Worker peak memory unavailable')
    return state, dict(initialization=initial, training_loss=losses.tolist(), penalties=penalties.tolist(),
                       worker_peak_bytes=peak)


def _effective(state):
    schema = dict(mean=((4,), np.float64), scale=((4,), np.float64),
                  coefficients=((4,), np.float32), bias=((1,), np.float32))
    if (set(state) != set(schema) or (state['scale'] <= 0).any()
            or any(state[k].shape != shape or state[k].dtype != dtype or not np.isfinite(state[k]).all()
                   for k, (shape, dtype) in schema.items())):
        raise ValueError('Invalid residual state')
    weights = state['coefficients'] / state['scale']
    intercept = float(state['bias'][0]) - sum(float(m*w) for m, w in zip(state['mean'], weights, strict=True))
    if not np.isfinite(weights).all() or not np.isfinite(intercept):
        raise ValueError('Invalid raw coefficients')
    return dict(weights=weights.tolist(), intercept=intercept)


def restore(out, receipt):
    """Apply these coefficients to raw columns and add the unchanged late logit once."""
    file = out/'state.npz'
    if (receipt['receipt'] != digest({k: v for k, v in receipt.items() if k != 'receipt'})
            or receipt['arm'] not in ARMS or receipt['sources'] != sources()
            or file.is_symlink() or sha256(file) != receipt['fitted_state_hash']):
        raise ValueError('Changed residual fit, source or state')
    with np.load(file, allow_pickle=False) as stored:
        state = dict(stored)
    effective = _effective(state)
    if frontier_fitting.fingerprint(state) != receipt['parameters'] or effective != receipt['effective']:
        raise ValueError('Different residual parameters or effective coefficients')
    return dict(weights=np.asarray(effective['weights'], dtype=np.float64), intercept=effective['intercept'])


def fit(active, data, fold, arm, x, sites, base, base_sites, out):
    bound = sources()
    if active is not data.active or active.replay or active.ledger is None or not callable(data.invoke):
        raise ValueError('Fresh training requires a provisioned numeric job')
    if (arm not in ARMS or active.registration['inputs'] != data.folds
            or any(active.registration['sources'].get(k) != v for k, v in bound.items())):
        raise ValueError('Unregistered residual sources, partition or arm')
    batch, proof = supervision(data, fold)
    rows, state = standardize(arm, batch, x, sites, base, base_sites)
    with TemporaryDirectory(prefix='interplane-residual-') as tmp:
        bundle, inputs, output = [Path(tmp)/k for k in ('source', 'data', 'out')]
        inputs.mkdir()
        np.savez(inputs/'rows.npz', **rows)
        write(inputs/'recipe.json', proof['recipe'])
        loss_validation.bundle(bundle, WORKER, data.patch)
        shutil.copyfile(loss_fitting.WORKER, bundle/'numeric.py')
        if (source(bundle/'worker.py') != bound[WORKER.name]
                or source(bundle/'numeric.py') != bound[loss_fitting.WORKER.name]):
            raise ValueError('Different isolated training source')
        usage = data.invoke(bundle, inputs, output, 'residual', active.design['limits']['fit_seconds'])
        active.ledger.event('isolated_cpu', dict(group=fold, arm=arm, cpu=usage['cpu_seconds']))
        learned, history = _collect(output, proof)
    state.update(learned)
    file = out/'state.npz'
    np.savez_compressed(file, **state)
    record = dict(**proof, **history, fold=fold, arm=arm, sources=bound, usage=usage,
                  training_hashes=frontier_fitting.fingerprint(rows),
                  raw_hashes=frontier_fitting.fingerprint(dict(x=x, sites=sites)),
                  parameters=frontier_fitting.fingerprint(state), effective=_effective(state),
                  fitted_state_hash=sha256(file))
    record['receipt'] = digest(record)
    restore(out, record)
    return record
