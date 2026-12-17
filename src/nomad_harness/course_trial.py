"""Matched W+E course-weighting trial, with both registered inference strides."""
import json
from pathlib import Path
from statistics import mean

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import encoder, grid_features, grid_inference, methods, model_state
from .course_weights import paired_weights
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .geometry import chains, thin
from .ledger import canonical, digest_bytes
from .metrics import calibrate


def partition(search, fold):
    if search not in GROUPS or fold not in GROUPS or fold == search:
        raise ValueError('Require distinct development and excluded groups')
    training = [f for f,v in MARKED.items() if v['group'] not in (search, fold)]
    validation = [f for f,v in MARKED.items() if v['group'] == fold]
    return training, validation


def longest_missed(mask, truth, pitch_nm):
    """Phase 4 §4A1 longest missed length, averaged over all chains in one field."""
    if (mask.ndim != 2 or mask.shape != truth.shape or mask.dtype != bool or truth.dtype != bool
            or not np.isfinite(pitch_nm) or pitch_nm <= 0):
        raise ValueError('Expected matched binary masks and a positive pitch')
    maxima = []
    for path in chains(thin(truth)):
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1) * pitch_nm
        weights = (np.r_[0, steps] + np.r_[steps, 0])/2
        absent = ~mask[tuple(path.astype(int).T)]
        run, maximum = 0., 0.
        for missing, weight in zip(absent, weights, strict=True):
            run = run + weight if missing else 0.
            maximum = max(run, maximum)
        maxima.append(float(maximum))
    if not maxima:
        raise ValueError('No measurable reference chains')
    return mean(maxima)


def _train(config, fields, variant, offset, progress):
    samples, labels, weights = [], [], []
    coordinates, summaries, features = {}, {}, {}
    for field in fields:
        progress('Sampling and weighting ' + field)
        image, truth, pitch = study_field(field, Path(config['data_root']))
        seed = int(field[1:]) + offset
        indices = methods.sample_indices(truth, 'study', seed)
        pair = paired_weights(truth, indices, seed)
        summaries[field] = pair.summary
        coordinates[field] = indices.tolist()
        tokens, info = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
        features[field] = info['sha256']
        native = methods._native(image, pitch, 'W')
        samples.append(np.column_stack((native.reshape(-1, native.shape[-1])[indices],
                                        encoder.sample_features(tokens, image.shape, indices))))
        labels.append(truth.ravel()[indices].astype(int))
        weights.append(pair.candidate if variant == 'course' else pair.control)
    if not any(x['changed_rows'] for x in summaries.values()):
        raise ValueError('The two training arms have identical weights')
    x, y, w = np.concatenate(samples), np.concatenate(labels), np.concatenate(weights)
    progress('Fitting W+E with ' + variant + ' weights')
    # Match the original native_benchmark.fit_fold and methods.fit. Applying
    # weights to the feature scaler would introduce a second intervention.
    scaler = StandardScaler().fit(x)
    head = LogisticRegression(C=1, solver='lbfgs', max_iter=1000, random_state=0)
    head.fit(scaler.transform(x), y, sample_weight=w)
    iterations = int(head.n_iter_[0])
    if iterations >= head.max_iter:
        raise ValueError('Course-weighted head did not converge')
    return methods.Fitted('W+E', scaler, head), dict(
        coordinate_digest=digest_bytes(canonical(coordinates).encode()), iterations=iterations,
        weights=summaries, sample_weight_digest=digest_bytes(w.astype('<f8',copy=False).tobytes()),
        feature_cache_hashes=features)


def _both(config, image, pitch, model):
    original, meta = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    stride = grid_features.CORE // 2
    overlap, digest = grid_inference.read_grid(config, Path(config['grid_features']), image, 0, stride)
    native = encoder.predict_from_tokens(original, image, pitch, model)
    score = grid_features.predict(model, image, pitch, overlap, stride=stride)
    for result in (native, score):
        if (result.shape != image.shape or result.dtype != np.float32 or
                not np.isfinite(result).all() or np.ptp(result) == 0):
            raise ValueError('Invalid grid predictions')
    return score, native, dict(native=meta['sha256'], overlap=digest)


def fit(config, search, fold, variant, offset, feature_dirs, directory, progress):
    """Fit one arm and calibrate independently on each grid using only training drawings."""
    if config.get('scope') != 'development' or feature_dirs is not None:
        raise ValueError('Use the development study and registered frozen caches')
    if variant not in ('course', 'permuted') or type(offset) != int or offset < 0:
        raise ValueError('Unknown weight assignment or invalid training draw')
    training, validation = partition(search, fold)
    directory.mkdir(parents=True, exist_ok=True)
    model, receipt = _train(config, training, variant, offset, progress)
    path = directory / 'state.npz'
    model_state.save_fitted(path, model)
    model = model_state.load_fitted(path, 'study')
    scores, native, drawings, caches = {}, {}, {}, {}
    for field in training:
        progress('Calibrating both strides on ' + field)
        image, drawings[field], pitch = study_field(field, Path(config['data_root']))
        scores[field], native[field], caches[field] = _both(config, image, pitch, model)
        if caches[field]['native'] != receipt['feature_cache_hashes'][field]:
            raise ValueError('Training features changed before calibration')
    groups = {f:MARKED[f]['group'] for f in training}
    progress('Choosing the half-stride training threshold')
    threshold = calibrate(scores, drawings, groups)
    del scores
    progress('Choosing the original-stride training threshold')
    native_threshold = calibrate(native, drawings, groups)
    if not np.isfinite([threshold, native_threshold]).all():
        raise ValueError('Invalid training cutoff')
    binding = dict(fitted_state_hash=encoder.sha256(path), method=model.method, variant=variant,
                   search=search, fold=fold, seed_offset=offset, train_fields=training,
                   validation_fields=validation, threshold=threshold, native_threshold=native_threshold)
    (directory/'model.json').write_text(canonical(binding), encoding='utf-8')
    return dict(receipt, **binding, calibration_features=caches)


def predict(config, field, fitted_dir, feature_dir, directory):
    """Predict one clean held-out image. Calibration and validation drawings are never read."""
    if config.get('scope') != 'development' or feature_dir is not None:
        raise ValueError('Use the development study and registered frozen caches')
    binding = json.loads((fitted_dir/'model.json').read_text(encoding='utf-8'))
    training, validation = partition(binding['search'], binding['fold'])
    if (field not in validation or binding['validation_fields'] != validation
            or binding['train_fields'] != training or binding['variant'] not in ('course', 'permuted')):
        raise ValueError('Image outside the fitted validation group')
    path = fitted_dir / 'state.npz'
    if encoder.sha256(path) != binding['fitted_state_hash']:
        raise ValueError('Changed fitted state')
    model = model_state.load_fitted(path, 'study')
    if model.method != 'W+E' or model.method != binding['method']:
        raise ValueError('Unexpected fitted method')
    spec = MARKED[field]['image']
    image = _read_array(Path(config['data_root']), spec, tuple(MANIFEST['shape_yx']))
    score, native, caches = _both(config, image, spec['axis_i_step_nm'], model)
    directory.mkdir(parents=True, exist_ok=True)
    np.save(directory/'score.npy', score, allow_pickle=False)
    np.save(directory/'native.npy', native, allow_pickle=False)
    return dict(field=field, variant=binding['variant'], fitted_state_hash=binding['fitted_state_hash'],
                features=caches, score_sha256=encoder.sha256(directory/'score.npy'),
                native_sha256=encoder.sha256(directory/'native.npy'))
