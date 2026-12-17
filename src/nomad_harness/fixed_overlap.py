"""Single fixed W+E inference change on a completed benchmark, outside adaptive search."""
import json
from pathlib import Path
import time

import numpy as np

from . import grid_features, grid_inference, metrics
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .encoder import cache_spec, sha256
from .engine import root_for, verify_committed_artifacts
from .ledger import Ledger, canonical, digest_bytes
from .map_evidence import aggregate, difference
from .model_state import load_fitted
from .progress import progress
from .provenance import verify_runtime
from .reproduce import validate_receipts
from .smoothing import write_record


STRIDE = grid_features.CORE // 2
ENDPOINTS = ('dice', 'precision', 'recall')


def design(root, config, receipts):
    if config.get('profile') != 'native-benchmark':
        raise ValueError('A completed fixed benchmark is required')
    verify_runtime(config['runtime'])
    ledger = Ledger(root / 'ledger.sqlite')
    try:
        if ledger.state()['state'] != 'complete':
            raise ValueError('Finish the fixed comparison first')
        verify_committed_artifacts(ledger)
        jobs = {r['fold']: r for r in ledger.rows('native')
                if r['state'] == 'committed' and r['method'] == 'W+E'}
    finally:
        ledger.close()
    if set(jobs) != set(GROUPS):
        raise ValueError('Incomplete W+E comparison')
    if config.get('reproduction'):
        if not receipts or sha256(receipts) != config['receipts_sha256']:
            raise ValueError('Supply the original training receipts with --receipts')
        records = json.loads(receipts.read_text())
    else:
        records = {r['key']: json.loads(r['receipt']) for r in jobs.values()}
    validate_receipts({r['key']: records[r['key']] for r in jobs.values()}, ['W+E'])
    folds = {}
    for group, job in jobs.items():
        source = records[job['key']]
        receipt = json.loads(job['receipt'])
        if any(source[k] != receipt[k] for k in ('fitted_state_hash', 'threshold', 'method', 'fold')):
            raise ValueError('Saved head or calibration differs from the training record')
        folds[group] = dict(head=source['fitted_state_hash'], train=sorted(source['train_fields']),
                            test=sorted(source['validation_fields']), parent=job['artifact_hash'],
                            parent_threshold=source['threshold'])
    return dict(folds=folds, method='W+E', stride=STRIDE, core=grid_features.CORE,
                scope='Exploratory fixed comparison on previously studied fields',
                decision='Positive equal-region mean Dice difference over the original W+E grid',
                threshold='Maximize equal-region training Dice within each fold',
                source=dict(comparison=sha256(__file__), projection=sha256(grid_features.__file__),
                            calibration=sha256(metrics.__file__)), encoder=config['encoder_identity'])


def prepare(config, directory, existing, fields, update):
    """Read cached image-only features by identity. New extracts stay with this experiment."""
    model, tokens, hashes = {}, {}, {}
    for i, field in enumerate(fields):
        update(i, f'Preparing {field}')
        image = _read_array(Path(config['data_root']), MANIFEST['fields'][field]['image'],
                            tuple(MANIFEST['shape_yx']))
        _, spec = cache_spec(image, config['encoder_identity'])
        spec.update(translation=[0, 0], stride=STRIDE, implementation=sha256(grid_features.__file__))
        key = digest_bytes(canonical(spec).encode())
        if existing and (existing / (key + '.json')).is_file():
            tokens[field], hashes[field] = grid_inference.read_grid(config, existing, image, 0, STRIDE)
        else:
            tokens[field], hashes[field] = grid_features.features(
                config, directory, image, model, stride=STRIDE,
                update=lambda n, total: update(i, f'Encoding {field} tile {n} of {total}'))
    return tokens, hashes


def predict_fold(root, directory, group, fold, tokens, data, update):
    start, cpu = time.monotonic(), time.process_time()
    path = root / 'objects' / (fold['head'] + '.npz')
    if sha256(path) != fold['head']:
        raise ValueError('Changed fitted head')
    model = load_fitted(path, 'study')
    if model.method != 'W+E':
        raise ValueError('Wrong fixed method')
    maps, masks = {}, {}
    for field in fold['train']:
        update(f'Calibrating {group} on {field}')
        image, masks[field], pitch = study_field(field, data)
        maps[field] = grid_features.predict(model, image, pitch, tokens[field], stride=STRIDE)
    update(f'Choosing the {group} cutoff from training fields')
    threshold = metrics.calibrate(maps, masks, {f: MARKED[f]['group'] for f in maps})
    del maps, masks
    fields = {}
    for field in fold['test']:
        update(f'Predicting {field} with {group} held out')
        spec = MARKED[field]['image']
        image = _read_array(data, spec, tuple(MANIFEST['shape_yx']))
        score = grid_features.predict(model, image, spec['axis_i_step_nm'], tokens[field], stride=STRIDE)
        fields[field] = dict(artifact=grid_inference.save_map(root, directory, field, score),
                             score_bytes=digest_bytes(score.tobytes()))
    return dict(fold=fold, fields=fields, threshold=threshold, seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu)


def paired_masks(before, after, truth):
    parent = metrics.binary_metrics(before, truth)
    changed = metrics.binary_metrics(after, truth)
    added, removed = after & ~before, before & ~after
    return dict(parent=parent, changed=changed,
                delta={k: difference(changed[k], parent[k]) for k in ENDPOINTS},
                recovered=int((added & truth).sum()), lost=int((removed & truth).sum()),
                new_unmarked=int((added & ~truth).sum()), removed_unmarked=int((removed & ~truth).sum()))


def evaluate(root, data, plan, outputs):
    fields, regions = {}, {}
    names = ('parent', 'changed', 'delta')
    if outputs.keys() != plan['folds'].keys():
        raise ValueError('Finish all predictions before scoring')
    for group, fold in plan['folds'].items():
        row = outputs[group]
        if row['fold'] != fold or sorted(row['fields']) != fold['test'] or not np.isfinite(row['threshold']):
            raise ValueError('Fold or cutoff mismatch')
        path = root / 'objects' / (fold['parent'] + '.npz')
        if sha256(path) != fold['parent']:
            raise ValueError('Changed original predictions')
        with np.load(path, allow_pickle=False) as scores:
            for field in fold['test']:
                score = grid_inference.verified_score(root, field, row['fields'][field])
                _, truth, _ = study_field(field, data)
                fields[field] = paired_masks(scores[field] >= fold['parent_threshold'],
                                              score >= row['threshold'], truth)
        regions[group] = {k: aggregate(fields[f][k] for f in fold['test']) for k in names}
    means = {k: aggregate(row[k] for row in regions.values()) for k in names}
    return dict(fields=fields, regions=regions, means=means)


def compare(study_id, weights, features=None, receipts=None):
    root = root_for(study_id)
    directory = root / 'overlap'
    directory.mkdir(exist_ok=True)
    config = json.loads((root / 'config.json').read_text())
    config['encoder_checkpoint'] = str(weights.resolve())
    data = Path(config['data_root'])
    total = len(MARKED) + len(GROUPS) + 1
    with progress(root, 'fixed-overlap', 'Comparing W+E grids on five regions', total) as update:
        plan = design(root, config, receipts)
        path = directory / 'plan.json'
        if path.exists() and json.loads(path.read_text()) != plan:
            raise ValueError('Fixed comparison already registered with a different plan')
        write_record(path, plan)
        tokens, hashes = prepare(config, directory / 'features', features, sorted(MARKED), update)
        outputs = {}
        for i, (group, fold) in enumerate(plan['folds'].items(), len(MARKED)):
            path = directory / (group + '.json')
            if not path.exists():
                result = predict_fold(root, directory, group, fold, tokens, data, lambda s: update(i, s))
                write_record(path, dict(result, features=hashes, plan=sha256(directory / 'plan.json')))
            row = json.loads(path.read_text())
            if row['features'] != hashes or row['plan'] != sha256(directory / 'plan.json'):
                raise ValueError('Different interpolation inputs on resume')
            outputs[group] = row
        update(total-1, 'Scoring all nine images against the supplied drawings')
        result = evaluate(root, data, plan, outputs)
        payload = dict(plan=plan, outputs=outputs, results=result)
        path = directory / 'results.json'
        if path.exists() and json.loads(path.read_text()) != payload:
            raise ValueError('Fixed comparison changed')
        write_record(path, payload)
        print(json.dumps(result['means'], indent=2), flush=True)
