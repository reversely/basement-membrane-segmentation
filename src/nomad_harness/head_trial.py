"""Controlled pixel-head comparison on original, cached W+E inputs."""
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import encoder, head_models, methods
from .data import GROUPS, MARKED, study_field
from .ledger import canonical, digest_bytes
from .metrics import calibrate
from .smoothing import write_record
from .trial_measure import clean


def split(config, search, fold, arm, features):
    if (config.get('scope') != 'development' or config.get('profile') != 'study'
            or features is not None or arm not in head_models.ARMS or search == fold
            or search not in GROUPS or fold not in GROUPS
            or config['encoder_identity']['recipe'] != encoder.RECIPE
            or config['encoder_identity']['adapter_sha256'] != encoder.sha256(encoder.__file__)):
        raise ValueError('Expected original development W+E split, cache and classifier arm')
    return ([k for k,v in MARKED.items() if v['group'] not in (search, fold)],
            [k for k,v in MARKED.items() if v['group'] == fold])


def sample(config, field, offset):
    image, mask, pitch = study_field(field, Path(config['data_root']))
    ids = methods.sample_indices(mask, 'study', int(field[1:]) + offset)
    native = methods._native(image, pitch, 'W')
    tokens, meta = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    learned = encoder.sample_features(tokens, image.shape, ids)
    rows = np.column_stack((native.reshape(-1, native.shape[-1])[ids], learned))
    return rows, mask.ravel()[ids], ids, mask, meta['sha256']


def _predict(config, field, state, arm):
    image, pitch = clean(config, field)
    tokens, meta = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    with threadpool_limits(limits=1, user_api='blas'):
        return head_models.score(tokens, image, pitch, state, arm), meta['sha256']


def fit(config, search, fold, variant, offset, feature_dirs, directory, progress):
    training, validation = split(config, search, fold, variant, feature_dirs)
    if type(offset) is not int or offset != 0:
        raise ValueError('Expected the first training draw')
    rows, labels, ids, masks, hashes = {}, {}, {}, {}, {}
    for field in training:
        progress('Sampling ' + field)
        rows[field], labels[field], ids[field], masks[field], hashes[field] = sample(config, field, offset)
    coordinates = {f: i.tolist() for f,i in ids.items()}
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'state.npz'
    with threadpool_limits(limits=2):
        state, training_info = head_models.fit(np.concatenate(list(rows.values())),
            np.concatenate(list(labels.values())), variant, offset, progress)
        np.savez_compressed(path, **state)
        state = head_models.load(path)
        maps, errors = {}, {}
        for field in training:
            progress('Checking projection and calibrating ' + field)
            maps[field], key = _predict(config, field, state, variant)
            if key != hashes[field]:
                raise ValueError('Changed training features')
            direct = head_models.direct(rows[field], state, variant)
            projected = maps[field].ravel()[ids[field]]
            if not np.allclose(projected, direct, atol=2e-5, rtol=2e-5):
                raise ValueError('Projection disagrees with direct pixel scores')
            errors[field] = float(np.max(np.abs(direct-projected)))
        threshold = calibrate(maps, masks, {f: MARKED[f]['group'] for f in training})
    if not np.isfinite(threshold):
        raise ValueError('Invalid calibrated threshold')
    result = dict(method='W+E', variant=variant, search=search, fold=fold, seed_offset=offset,
                  train_fields=training, validation_fields=validation, threshold=threshold,
                  coordinate_digest=digest_bytes(canonical(coordinates).encode()),
                  feature_cache_hashes=hashes, projection_max_error=errors,
                  fitted_state_hash=encoder.sha256(path), **training_info)
    write_record(directory/'head.json', result)
    return result


def predict(config, field, fitted_dir, feature_dir, directory):
    record = json.loads((fitted_dir/'head.json').read_text(encoding='utf-8'))
    arm, search, fold = (record[k] for k in ('variant', 'search', 'fold'))
    training, validation = split(config, search, fold, arm, feature_dir)
    state = fitted_dir/'state.npz'
    if (field not in validation or training != record['train_fields'] or record['method'] != 'W+E'
            or validation != record['validation_fields'] or encoder.sha256(state) != record['fitted_state_hash']):
        raise ValueError('Changed classifier or validation split')
    values, key = _predict(config, field, head_models.load(state), arm)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'score.npy'
    np.save(path, values, allow_pickle=False)
    return dict(method='W+E', variant=arm, search=search, fold=fold, field=field,
                threshold=record['threshold'], fitted_state_hash=record['fitted_state_hash'],
                score_hash=encoder.sha256(path), feature_hash=key)
