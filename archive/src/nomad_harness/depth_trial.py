"""Controlled W+E comparison of single-block ViT representations."""
from pathlib import Path

import numpy as np

from . import depth_features, encoder, methods, trial_measure
from .data import GROUPS, MARKED, study_field
from .metrics import calibrate
from .model_state import load_fitted, save_fitted
from .trial_control import digest, read, write


PARENT = 'W+E'


def split(search, fold, variant):
    if search not in GROUPS or fold not in GROUPS or fold == search or variant not in depth_features.BLOCKS:
        raise ValueError('Invalid depth comparison fold or arm')
    training = sorted(f for f, v in MARKED.items() if v['group'] not in (search, fold))
    held = sorted(f for f, v in MARKED.items() if v['group'] == fold)
    return training, held


def features(config, search, field, directory, progress):
    if search not in GROUPS or field not in MARKED or MARKED[field]['group'] == search:
        raise ValueError('Field is outside the development search')
    image, _ = trial_measure.clean(config, field)
    return depth_features.extract(config, image, search, field, directory, progress)


def _score(tokens, image, pitch, model):
    values = encoder.predict_from_tokens(tokens, image, pitch, model)
    if (values.shape != image.shape or values.dtype != np.float32
            or not np.isfinite(values).all() or np.ptp(values) == 0):
        raise ValueError('Invalid frozen representation score')
    return values


def fit(config, search, fold, variant, offset, feature_dirs, directory, progress):
    training, validation = split(search, fold, variant)
    if set(feature_dirs) != set(training) or offset != 0:
        raise ValueError('Expected first-draw features from exactly the training fields')
    tokens, masks, coordinates, hashes, samples = {}, {}, {}, {}, []
    for field in training:
        progress(f'Block {depth_features.BLOCKS[variant]} · sampling {field}')
        image, mask, pitch = study_field(field, Path(config['data_root']))
        masks[field] = mask
        ids = methods.sample_indices(mask, 'study', int(field[1:])+offset)
        coordinates[field] = ids.tolist()
        tokens[field], hashes[field] = depth_features.open_tokens(
            config, image, search, field, variant, feature_dirs[field])
        native = methods._native(image, pitch, 'W')
        learned = encoder.sample_features(tokens[field], image.shape, ids)
        rows = np.column_stack((native.reshape(-1, native.shape[-1])[ids], learned))
        if rows.shape != (8192, methods.features_dim(PARENT, 'study')):
            raise ValueError('Changed sample count or representation width')
        samples.append((rows, mask.ravel()[ids].astype(int)))
        del native, learned, rows
    progress('Fitting the matched W+E head')
    fitted = methods.fit(samples, PARENT)
    del samples
    iterations = int(fitted.head.n_iter_[0])
    if iterations >= fitted.head.max_iter:
        raise ValueError('Depth comparison failed to converge')
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'state.npz'
    save_fitted(path, fitted)
    model = load_fitted(path, 'study')
    scores = {}
    for field in training:
        progress('Calibrating on '+field)
        image, pitch = trial_measure.clean(config, field)
        scores[field] = _score(tokens[field], image, pitch, model)
    threshold = calibrate(scores, masks, {f: MARKED[f]['group'] for f in training})
    if not np.isfinite(threshold):
        raise ValueError('No finite training cutoff')
    result = dict(method=PARENT, search=search, fold=fold, variant=variant, seed_offset=offset,
                  block=depth_features.BLOCKS[variant], train_fields=training, validation_fields=validation,
                  coordinate_digest=digest(coordinates), feature_cache_hashes=hashes, iterations=iterations,
                  threshold=threshold, fitted_state_hash=encoder.sha256(path))
    write(directory/'head.json', result)
    return result


def predict(config, field, fitted_dir, feature_dir, directory):
    result = read(fitted_dir/'head.json')
    search, fold, variant = (result[k] for k in ('search','fold','variant'))
    train, held = split(search, fold, variant)
    path = fitted_dir/'state.npz'
    if (field not in held or train != result['train_fields'] or held != result['validation_fields']
            or result['method'] != PARENT or result['seed_offset'] != 0
            or result['block'] != depth_features.BLOCKS[variant]
            or encoder.sha256(path) != result['fitted_state_hash']):
        raise ValueError('Mismatched depth prediction inputs')
    model = load_fitted(path, 'study')
    if model.method != PARENT:
        raise ValueError('Expected the joint W+E head')
    image, pitch = trial_measure.clean(config, field)
    tokens, identity = depth_features.open_tokens(config, image, search, field, variant, feature_dir)
    score = _score(tokens, image, pitch, model)
    directory.mkdir(parents=True, exist_ok=True)
    output = directory/'score.npy'
    np.save(output, score, allow_pickle=False)
    return dict(field=field, search=search, fold=fold, variant=variant, method=PARENT,
                block=result['block'], threshold=result['threshold'], feature_hash=identity,
                fitted_state_hash=result['fitted_state_hash'], score_hash=encoder.sha256(output))
