"""Regenerate native masks from frozen fitted heads without revisiting calibration."""
import json
import math
from pathlib import Path
import shutil
import time
import uuid

import numpy as np

from .data import GROUPS, MARKED, MANIFEST, ROOT, _read_array, study_field
from .encoder import identity, open_cache, predict_from_tokens, sha256
from .engine import root_for, verify_committed_artifacts
from .ledger import Ledger, canonical
from .methods import predict
from .metrics import binary_metrics
from .model_state import load_fitted
from .native_benchmark import report
from .provenance import runtime_identity
from .supervision import lock_controller


def validate_receipts(records, methods):
    expected = {f'native/{group}/{group}/{method}/0' for group in GROUPS for method in methods}
    if set(records) != expected or not methods:
        raise ValueError('Incomplete fixed comparison')
    for key, record in records.items():
        _, group, _, method, _ = key.split('/')
        fields = {f for f in MARKED if MARKED[f]['group'] == group}
        if (record['fold'] != group or record['method'] != method or
                set(record['validation_fields']) != fields or set(record['fields']) != fields or
                set(record['train_fields']) != set(MARKED) - fields or not math.isfinite(record['threshold'])):
            raise ValueError(f'Invalid held-out partition or threshold for {key}')


def regenerate(record, archive, config, objects, token):
    start = time.monotonic()
    digest = record['fitted_state_hash']
    if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
        raise ValueError('Invalid head identifier')
    source = archive/'fitted-state'/f'{digest}.npz'
    if sha256(source) != digest:
        raise ValueError('Saved head digest mismatch')
    fitted = load_fitted(source, 'study')
    if fitted.method != record['method']:
        raise ValueError('Saved method differs from receipt')
    data = Path(config['data_root'])
    scores, caches = {}, {}
    for field in record['validation_fields']:
        spec = MARKED[field]['image']
        image = _read_array(data, spec, tuple(MANIFEST['shape_yx']))
        pitch = spec['axis_i_step_nm']
        if fitted.method in ('E', 'W+E'):
            encoder = config['encoder_identity']
            for name in ('recipe', 'checkpoint_sha256', 'source', 'adapter_sha256'):
                if encoder[name] != record['encoder_identity'][name]:
                    raise ValueError(f'Changed encoder {name}')
            tokens, meta = open_cache(config['encoder_cache'], image, encoder)
            caches[field] = meta['sha256']
            score = predict_from_tokens(tokens, image, pitch, fitted)
        else:
            score = predict(image, pitch, fitted, 'study')
        if score.shape != image.shape or score.dtype != np.float32 or not np.isfinite(score).all():
            raise ValueError('Invalid restored prediction')
        scores[field] = score
    staged = objects/f'{token}.npz'
    np.savez_compressed(staged, **scores)
    score_hash = sha256(staged)
    target = objects/f'{score_hash}.npz'
    staged.replace(target)
    shutil.copyfile(source, objects/source.name)
    # Validation drawings are read only after the regenerated scores are sealed.
    fields, differences = {}, {}
    for field, score in scores.items():
        _, truth, _ = study_field(field, data)
        metrics = binary_metrics(score >= record['threshold'], truth)
        fields[field] = metrics
        differences[field] = {name: value - record['fields'][field][name]
                              for name, value in metrics.items() if value is not None
                              and record['fields'][field][name] is not None}
    return target, dict(fields=fields, threshold=record['threshold'], method=fitted.method,
                        fold=record['fold'], fitted_state_hash=digest, score_hash=score_hash,
                        feature_cache_hashes=caches, differences=differences,
                        wall_seconds=time.monotonic()-start)


def reproduce(study_id, archive, data, cache, weights):
    archive = Path(archive).resolve()
    records = json.loads((archive/'receipts.json').read_text())
    methods = json.loads((archive/'config.json').read_text())['methods']
    validate_receipts(records, methods)
    config = dict(profile='native-benchmark', methods=methods, runtime=runtime_identity(),
                  data_root=str(Path(data).resolve()), encoder_cache=str(Path(cache).resolve()),
                  reproduction=archive.name, receipts_sha256=sha256(archive/'receipts.json'),
                  implementation_sha256=sha256(__file__))
    if set(methods) & {'E', 'W+E'}:
        spec = json.loads((ROOT/'config/encoder.json').read_text())
        config['encoder_identity'] = identity(weights, spec['sha256'])
    root = root_for(study_id)
    objects = root/'objects'
    objects.mkdir(parents=True, exist_ok=True)
    with (root/'controller.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        initialized = False
        try:
            ledger.init(study_id, config)
            initialized = True
            (root/'config.json').write_text(canonical(config))
            verify_committed_artifacts(ledger)
            for record in records.values():
                ledger.enqueue('native', record['fold'], record['fold'], record['method'])
            ledger.set_state('running', 'Regenerating predictions from saved models')
            for job in ledger.rows():
                if job['state'] == 'leased':
                    ledger.fail(job['key'], job['token'], 'Interrupted regeneration', 2)
            pending = sorted(ledger.rows(), key=lambda j: (j['method'] in ('E','W+E'), j['key']))
            for job in pending:
                key = job['key']
                if job['state'] != 'queued':
                    continue
                token = uuid.uuid4().hex
                if not ledger.lease(key, token):
                    raise RuntimeError('Lease lost during regeneration')
                try:
                    path, receipt = regenerate(records[key], archive, config, objects, token)
                    if not ledger.commit(key, token, path, receipt):
                        raise RuntimeError('Stale regeneration result')
                    print(key, {f: round(m['dice'], 6) for f, m in receipt['fields'].items()}, flush=True)
                except Exception as exc:
                    ledger.fail(key, token, str(exc), 2)
                    raise
            verify_committed_artifacts(ledger)
            if ledger.counts().get('committed') != len(records):
                raise RuntimeError('Incomplete reproduction')
            ledger.set_state('complete', 'Predictions regenerated from saved heads and thresholds')
        except Exception as exc:
            if initialized:
                ledger.set_state('blocked', str(exc))
            raise
        finally:
            try:
                if initialized:
                    report(ledger, root)
                    differences = {row['key']: json.loads(row['receipt'])['differences']
                                   for row in ledger.rows() if row['state'] == 'committed'}
                    (root/'differences.json').write_text(json.dumps(differences, indent=2))
            finally:
                ledger.close()
