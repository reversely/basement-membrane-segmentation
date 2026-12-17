"""Rank unmarked training examples by a committed W+E head from the identical fold."""
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import encoder, methods, model_state
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .ledger import canonical, digest_bytes
from .metrics import calibrate


def _digest(values):
    return digest_bytes(np.ascontiguousarray(values, dtype='<f8').tobytes())


def paired_weights(scores, painted, seed):
    """Expected row weights for a uniform pair retaining the higher unmarked logit."""
    scores, painted = np.asarray(scores), np.asarray(painted)
    if (scores.ndim != 1 or scores.shape != painted.shape or painted.dtype != bool
            or not np.isfinite(scores).all() or not painted.any() or painted.all()):
        raise ValueError('Expected finite training scores and rows from both classes')
    unmarked = scores[~painted]
    ranks = rankdata(unmarked, method='average')
    count = len(ranks)
    # A row wins against every lower row and splits probability with ties.
    weights = (2*ranks-1)/count
    child, = np.random.SeedSequence(seed).spawn(1)
    shuffled = np.random.Generator(np.random.PCG64(child)).permutation(weights)
    arms = {key:np.ones(len(painted), dtype=np.float64) for key in ('permuted', 'hard')}
    arms['hard'][~painted] = weights
    arms['permuted'][~painted] = shuffled
    summary = dict(seed=int(seed), spawn_key=list(child.spawn_key), generator='PCG64',
                   painted_rows=int(painted.sum()), unmarked_rows=count,
                   distinct_scores=len(np.unique(unmarked)), minimum=float(weights.min()),
                   maximum=float(weights.max()), unmarked_mass=float(weights.sum()),
                   control_mass=float(shuffled.sum()), effective_rows=float(count**2 / (weights @ weights)),
                   changed_rows=int(np.count_nonzero(weights != shuffled)), logits_digest=_digest(unmarked),
                   hard_digest=_digest(weights), permuted_digest=_digest(shuffled),
                   mean_logit=float(unmarked.mean()),
                   weighted_mean_logit=float(np.average(unmarked, weights=weights)),
                   permuted_mean_logit=float(np.average(unmarked, weights=shuffled)))
    return arms, summary


def _partition(search, fold):
    if search not in GROUPS or fold not in GROUPS or search == fold:
        raise ValueError('Expected distinct development and excluded groups')
    return ([k for k,m in MARKED.items() if m['group'] not in (search, fold)],
            [k for k,m in MARKED.items() if m['group'] == fold])


def _parent(config, fold):
    path = Path(config['parent_heads'][fold])
    if path.suffix != '.npz' or encoder.sha256(path) != path.stem:
        raise ValueError('Unverified training head')
    parent = model_state.load_fitted(path, 'study')
    if parent.method != 'W+E':
        raise ValueError('Expected original W+E training head')
    return parent, path.stem


def _score(config, image, pitch, fitted):
    tokens, info = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    scores = encoder.predict_from_tokens(tokens, image, pitch, fitted)
    if (scores.shape != image.shape or scores.dtype != np.float32
            or not np.isfinite(scores).all() or np.ptp(scores) == 0):
        raise ValueError('Invalid original-grid score')
    return scores, info['sha256']


def fit(config, search, fold, variant, offset, feature_dirs, directory, progress):
    if config.get('scope') != 'development' or feature_dirs is not None:
        raise ValueError('Use a development study and the original feature cache')
    if variant not in ('permuted', 'hard') or offset != 0:
        raise ValueError('Expected an example-weighting arm on the original draw')
    training, validation = _partition(search, fold)
    parent, parent_hash = _parent(config, fold)
    coordinates, features, summaries = {}, {}, {}
    rows, labels, weights = [], [], []
    root = Path(config['data_root'])
    for field in training:
        progress('Ranking unmarked rows in ' + field)
        image, mask, pitch = study_field(field, root)
        seed = int(field[1:]) + offset
        indices = methods.sample_indices(mask, 'study', seed)
        coordinates[field] = indices.tolist()
        tokens, info = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
        features[field] = info['sha256']
        native = methods._native(image, pitch, 'W')
        x = np.column_stack((native.reshape(-1, native.shape[-1])[indices],
                             encoder.sample_features(tokens, image.shape, indices)))
        painted = mask.ravel()[indices]
        logits = parent.head.decision_function(parent.scaler.transform(x))
        pair, summaries[field] = paired_weights(logits, painted, seed)
        rows.append(x)
        labels.append(painted.astype(int))
        weights.append(pair[variant])
    if not any(r['changed_rows'] for r in summaries.values()):
        raise ValueError('No distinguishable weighting control')
    x, y, w = np.concatenate(rows), np.concatenate(labels), np.concatenate(weights)
    scaler = StandardScaler().fit(x)
    if not (np.array_equal(scaler.mean_, parent.scaler.mean_) and
            np.array_equal(scaler.scale_, parent.scaler.scale_)):
        raise ValueError('Unweighted scaler differs from the supplied training head')
    progress('Fitting W+E with ' + variant + ' weights on unmarked rows')
    head = LogisticRegression(C=1, solver='lbfgs', max_iter=1000, random_state=0)
    head.fit(scaler.transform(x), y, sample_weight=w)
    iterations = int(head.n_iter_[0])
    if iterations >= head.max_iter:
        raise ValueError('Weighted logistic head did not converge')
    directory.mkdir(parents=True, exist_ok=True)
    state = directory/'state.npz'
    model_state.save_fitted(state, methods.Fitted('W+E', scaler, head))
    model = model_state.load_fitted(state, 'study')
    scores, masks = {}, {}
    for field in training:
        progress('Calibrating original grid on ' + field)
        image, masks[field], pitch = study_field(field, root)
        scores[field], sha = _score(config, image, pitch, model)
        if sha != features[field]:
            raise ValueError('Training cache changed during calibration')
    threshold = calibrate(scores, masks, {k:MARKED[k]['group'] for k in training})
    if not np.isfinite(threshold):
        raise ValueError('Nonfinite training threshold')
    binding = dict(method='W+E', variant=variant, search=search, fold=fold, seed_offset=offset,
                   train_fields=training, validation_fields=validation, threshold=threshold,
                   fitted_state_hash=encoder.sha256(state), parent_state_hash=parent_hash)
    (directory/'model.json').write_text(canonical(binding), encoding='utf-8')
    return dict(binding, coordinate_digest=digest_bytes(canonical(coordinates).encode()),
                feature_cache_hashes=features, iterations=iterations, weights=summaries,
                sample_weight_digest=_digest(w))


def predict(config, field, fitted_dir, feature_dir, directory):
    """The saved weighted head needs only the clean validation image at inference."""
    if config.get('scope') != 'development' or feature_dir is not None:
        raise ValueError('Use a development study and the original feature cache')
    binding = json.loads((fitted_dir/'model.json').read_text(encoding='utf-8'))
    training, validation = _partition(binding['search'], binding['fold'])
    if (field not in validation or binding['validation_fields'] != validation
            or binding['train_fields'] != training or binding['variant'] not in ('permuted', 'hard')):
        raise ValueError('Image outside the fitted validation group')
    state = fitted_dir/'state.npz'
    if encoder.sha256(state) != binding['fitted_state_hash']:
        raise ValueError('Changed fitted state')
    model = model_state.load_fitted(state, 'study')
    if model.method != 'W+E' or model.method != binding['method']:
        raise ValueError('Unexpected fitted method')
    spec = MARKED[field]['image']
    image = _read_array(Path(config['data_root']), spec, tuple(MANIFEST['shape_yx']))
    scores, features = _score(config, image, spec['axis_i_step_nm'], model)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'score.npy'
    np.save(path, scores, allow_pickle=False)
    return dict(field=field, variant=binding['variant'], fitted_state_hash=binding['fitted_state_hash'],
                feature_cache_hash=features, score_hash=encoder.sha256(path))
