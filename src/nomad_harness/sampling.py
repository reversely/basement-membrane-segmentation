"""Physical digital sampling probe on development fields with opposing regional effects."""
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
from scipy import sparse
from scipy.ndimage import map_coordinates

from .data import GROUPS, MARKED, study_field
from .encoder import extract_cache, identity, load_encoder, open_cache, predict_from_tokens, sha256
from .engine import root_for
from .ledger import Ledger
from .methods import predict
from .metrics import binary_metrics
from .model_state import load_fitted
from .provenance import verify_runtime
from .smoothing import write_record
from .supervision import lock_controller


def overlap_weights(length, count):
    """Integral of each source pixel over each output cell, normalized by cell width."""
    if not 0 < count <= length:
        raise ValueError('Area integration requires a positive coarser grid')
    edges = np.linspace(0, length, count+1)
    width = length/count
    rows, cols, weights = [], [], []
    for i, (a,b) in enumerate(zip(edges,edges[1:])):
        for j in range(int(a), int(np.ceil(b))):
            rows.append(i)
            cols.append(j)
            weights.append((min(j+1,b)-max(j,a))/width)
    return sparse.csr_matrix((weights,(rows,cols)), shape=(count,length))


def area_image(image, pitch, target):
    if image.ndim != 2 or image.shape[0] != image.shape[1] or not 0 < pitch <= target:
        raise ValueError('Expected square image and valid physical scale')
    n = image.shape[0]
    count = round(n*pitch/target)
    weights = overlap_weights(n,count)
    averaged = (weights @ (weights @ image).T).T
    return np.rint(averaged).astype(np.uint8), n*pitch/count


def centers(array, shape):
    if array.shape == shape:
        return array.copy()
    axes = [(np.arange(n)+.5)*old/n-.5 for old,n in zip(array.shape, shape)]
    return map_coordinates(array, np.meshgrid(*axes,indexing='ij'), order=1, mode='nearest')


def questions(report):
    result = {}
    for pair, evidence in report['evidence'].items():
        signs = [row['dice'] for row in evidence['regions'].values()]
        if min(signs) < 0 < max(signs):
            result[pair] = pair.split(' vs ')
    return result


def effects(records, a, b):
    regions = {}
    for fold, fields in records.items():
        if not fields:
            continue
        differences = {}
        for mode in ('identity','coarse','round_trip'):
            differences[mode] = mean(v[mode][a]['dice']-v[mode][b]['dice'] for v in fields.values())
        coarse = differences['coarse']-differences['identity']
        restored = differences['round_trip']-differences['identity']
        differences.update(coarse_change=coarse, round_trip_change=restored,
                           finding=('information loss' if restored < 0 else 'grid sensitivity')
                           if coarse < 0 else 'no relative coarsening loss')
        regions[fold] = differences
    targets = [f for f,d in regions.items() if d['finding']=='grid sensitivity']
    return dict(regions=regions, triggered=targets, eligible_for_refit=len(targets)>=2)


def compare(config, root, report, ledger, cache, model):
    start, cpu = time.monotonic(), time.process_time()
    pairs = questions(report)
    search = report['search']
    methods = sorted({name for pair in pairs.values() for name in pair})
    fields = {}
    identifiers = {}
    for fold, observations in report['fields'].items():
        if fold == search or fold not in GROUPS:
            raise ValueError('Invalid development fold')
        fields[fold] = {}
        for field, observation in observations.items():
            spec = MARKED[field]
            if spec['group'] != fold:
                raise ValueError('Field outside fold')
            if round(spec['image']['axis_i_step_nm'],3) != 3.377 or not methods:
                continue
            image, mask, pitch = study_field(field, Path(config['data_root']))
            same, exact = area_image(image, pitch, pitch)
            if not np.array_equal(same,image) or exact != pitch:
                raise ValueError('Identity resampling changed input')
            coarse, realized = area_image(image,pitch,5.510)
            back = centers(coarse,image.shape)
            record = fields[fold][field] = dict(original_pitch_nm=pitch, realized_pitch_nm=realized,
                                              coarse_shape=list(coarse.shape))
            for mode, pixels, step in [('identity',same,pitch),('coarse',coarse,realized),('round_trip',back,pitch)]:
                print(search, fold, field, mode, pixels.shape, flush=True)
                record[mode] = {}
                if any('E' in m for m in methods):
                    directory = config['encoder_cache'] if mode=='identity' else cache
                    if mode != 'identity':
                        extract_cache(directory, pixels, config['encoder_identity'], model)
                    tokens, meta = open_cache(directory, pixels, config['encoder_identity'])
                    record[mode]['tokens'] = meta['sha256']
                for method in methods:
                    key = f'inner/{search}/{fold}/{method}/0'
                    row = ledger.db.execute("SELECT * FROM jobs WHERE key=? AND state='committed'",(key,)).fetchone()
                    receipt = json.loads(row['receipt'])
                    if row['artifact_hash'] != observation[method]['score_hash']:
                        raise ValueError('Changed development parent')
                    state = root/'objects'/(receipt['fitted_state_hash']+'.npz')
                    if sha256(state) != state.stem:
                        raise ValueError('Corrupt head')
                    identifiers[key] = state.stem
                    fitted = load_fitted(state,'study')
                    if fitted.method != method:
                        raise ValueError('Model mismatch')
                    score = (predict_from_tokens(tokens,pixels,step,fitted) if 'E' in method
                             else predict(pixels,step,fitted,'study'))
                    restored = centers(score,image.shape)
                    if mode == 'identity':
                        with np.load(root/'objects'/(row['artifact_hash']+'.npz'),allow_pickle=False) as original:
                            if not np.array_equal(restored,original[field]):
                                raise ValueError('Identity prediction mismatch')
                    record[mode][method] = binary_metrics(restored>=receipt['threshold'],mask)
    return dict(search=search, questions=pairs, fields=fields, heads=identifiers,
                effects={name:effects(fields,*pair) for name,pair in pairs.items()},
                wall_seconds=time.monotonic()-start, cpu_seconds=time.process_time()-cpu,
                implementation=sha256(__file__))


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires development evidence')
    verify_runtime(config['runtime'])
    encoder = config['encoder_identity']
    weights = Path(config['encoder_checkpoint'])
    if identity(weights,encoder['checkpoint_sha256']) != encoder:
        raise ValueError('Encoder mismatch')
    model = None
    directory = root/'sampling'
    directory.mkdir(exist_ok=True)
    with (directory/'analysis.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            for search in GROUPS:
                source = root/'mechanisms'/(search+'.json')
                target = directory/(search+'.json')
                if target.exists():
                    result = json.loads(target.read_text())
                    if result['source']!=sha256(source) or result['implementation']!=sha256(__file__):
                        raise ValueError('Prior sampling record mismatch')
                    continue
                print('Waiting for paired evidence',search,flush=True)
                while not source.exists():
                    started = ledger.db.execute('SELECT started FROM study').fetchone()[0]
                    if ledger.state()['state'] not in ('running','complete') or time.time()-started > config['max_wall_seconds']:
                        raise RuntimeError('Missing paired evidence')
                    time.sleep(15)
                report = json.loads(source.read_text())
                if report['search']!=search or set(report['fields'])!=set(GROUPS)-{search}:
                    raise ValueError('Invalid search evidence')
                if model is None and any('E' in name for name in questions(report)):
                    model = load_encoder(weights,encoder['checkpoint_sha256'])
                result = compare(config,root,report,ledger,directory/'cache',model)
                result['source'] = sha256(source)
                write_record(target,result)
                print(search,result['effects'],flush=True)
        finally:
            ledger.close()
