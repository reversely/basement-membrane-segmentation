"""Phase 5 N. A fixed nonlinear expansion of the sampled native W channels."""
from dataclasses import dataclass
import hashlib
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import encoder, methods, metrics
from .data import GROUPS, MARKED, study_field
from .trial_control import digest, write


SEED = 1905  # Reuse the native projection seed, independent of the training draw.
NATIVE = methods.features_dim('W', 'study')
WIDTH = methods.features_dim('W+E', 'study')
ROWS = 8192  # One field's sampled rows. Bound dense inference to this many at a time.


def projection():
    """The same matrix for every training split, field and confirmation draw."""
    rng = np.random.default_rng(SEED)
    matrix = (rng.normal(size=(NATIVE, encoder.CHANNELS)) / np.sqrt(NATIVE)).astype(np.float32)
    matrix.setflags(write=False)
    return matrix


@dataclass(frozen=True)
class Model:
    native: StandardScaler
    matrix: np.ndarray
    scaler: StandardScaler
    head: LogisticRegression


def _expand(rows, native, matrix):
    # Keep the original W columns for the common head's own standardization.
    z = native.transform(rows)
    extra = z @ matrix
    np.maximum(extra, 0, out=extra)
    return np.column_stack((rows, extra))


def fit(training):
    """Accept only the sampled (W, labels) pairs supplied by the training partition."""
    if not training:
        raise ValueError('Missing native training rows')
    for rows, labels in training:
        if (rows.shape != (ROWS, NATIVE) or rows.dtype != np.float32
                or labels.shape != (ROWS,) or not np.isfinite(rows).all()
                or not (np.all(labels[:ROWS//2] == 1) and np.all(labels[ROWS//2:] == 0))):
            raise ValueError('Expected balanced Phase 4 W rows in painted-first order')
    native = StandardScaler().fit(np.concatenate([x for x, _ in training]))
    matrix = projection()
    samples = [(_expand(x, native, matrix), y) for x, y in training]
    if samples[0][0].shape[1] != WIDTH:
        raise ValueError('N and W+E have different widths')
    fitted = methods.fit(samples, 'N')
    if fitted.head.n_iter_[0] >= fitted.head.max_iter:
        raise ValueError('Capacity-control fit reached the iteration limit')
    return Model(native, matrix, fitted.scaler, fitted.head)


def predict(image, pitch, model):
    """Exact dense logits. Keep the ReLU before the head at every native pixel."""
    if (image.ndim != 2 or image.dtype != np.uint8 or not image.size
            or not np.isfinite(pitch) or pitch <= 0):
        raise ValueError('Expected a clean native image and calibrated pitch')
    rows = methods._native(image, pitch, 'W').reshape(-1, NATIVE)
    scores = np.empty(len(rows), dtype=np.float32)
    for start in range(0, len(rows), ROWS):
        block = slice(start, start + ROWS)
        values = _expand(rows[block], model.native, model.matrix)
        scores[block] = model.head.decision_function(model.scaler.transform(values, copy=False))
    if not np.isfinite(scores).all() or np.ptp(scores) == 0:
        raise ValueError('Invalid capacity-control logits')
    return scores.reshape(image.shape)


def save(path, model):
    """Persist both transformations and the head as numeric arrays only."""
    with Path(path).open('wb') as stream:
        np.savez_compressed(
            stream, seed=SEED, matrix=model.matrix,
            native_mean=model.native.mean_, native_scale=model.native.scale_,
            mean=model.scaler.mean_, scale=model.scaler.scale_,
            coefficients=model.head.coef_, intercept=model.head.intercept_,
            iterations=model.head.n_iter_)
    return encoder.sha256(path)


def load(path, expected_hash):
    if encoder.sha256(path) != expected_hash:
        raise ValueError('Capacity-control state digest mismatch')
    shapes = dict(seed=(), matrix=(NATIVE, encoder.CHANNELS),
                  native_mean=(NATIVE,), native_scale=(NATIVE,),
                  mean=(WIDTH,), scale=(WIDTH,), coefficients=(1, WIDTH),
                  intercept=(1,), iterations=(1,))
    with np.load(path, allow_pickle=False) as archive:
        if sorted(archive.files) != sorted(shapes):
            raise ValueError('Unexpected capacity-control state members')
        arrays = {key: archive[key] for key in shapes}
    for key, shape in shapes.items():
        value = arrays[key]
        kind = 'iu' if key in ('seed', 'iterations') else 'f'
        if value.shape != shape or value.dtype.kind not in kind or not np.isfinite(value).all():
            raise ValueError('Invalid capacity-control parameter ' + key)
    matrix = arrays['matrix']
    if (arrays['seed'].item() != SEED or matrix.dtype != np.float32
            or not np.array_equal(matrix, projection())):
        raise ValueError('Projection differs from the fixed Gaussian matrix')
    matrix.setflags(write=False)

    def restore_scaler(prefix):
        scaler = StandardScaler()
        scaler.mean_, scaler.scale_ = arrays[prefix+'mean'], arrays[prefix+'scale']
        if np.any(scaler.scale_ <= 0):
            raise ValueError('Invalid standardization scale')
        scaler.n_features_in_ = len(scaler.mean_)
        return scaler

    head = LogisticRegression(C=1, solver='lbfgs', max_iter=1000, random_state=0)
    head.coef_, head.intercept_ = arrays['coefficients'], arrays['intercept']
    head.n_features_in_, head.classes_, head.n_iter_ = WIDTH, np.array([0, 1]), arrays['iterations']
    if not 0 < head.n_iter_[0] < head.max_iter:
        raise ValueError('Invalid iteration count')
    return Model(restore_scaler('native_'), matrix, restore_scaler(''), head)


def split(search, fold):
    if search not in GROUPS or fold not in GROUPS or search == fold:
        raise ValueError('Development requires distinct sealed and validation groups')
    training = sorted(f for f, row in MARKED.items() if row['group'] not in (search, fold))
    validation = sorted(f for f, row in MARKED.items() if row['group'] == fold)
    return training, validation


def fit_fold(config, search, fold, offset, directory, progress, *, expected_coordinate_digest=None):
    """Private development fit. Only training images and drawings are opened here."""
    training, validation = split(search, fold)
    if (config.get('scope') != 'development' or config.get('profile') != 'study'
            or type(offset) is not int or offset not in (0, 10000)):
        raise ValueError('Expected a Phase 5 development draw')
    root, directory = Path(config['data_root']), Path(directory)
    samples, coordinates, row_hashes = [], {}, {}
    for field in training:
        progress('Sampling native W rows on ' + field)
        image, mask, pitch = study_field(field, root)
        x, y, ids = methods.sample_rows(image, mask, pitch, 'W', 'study', int(field[1:]) + offset)
        coordinates[field] = ids.tolist()
        row_hashes[field] = hashlib.sha256(x.tobytes()).hexdigest()
        samples.append((x, y))
    identity = digest(coordinates)
    if expected_coordinate_digest is not None and identity != expected_coordinate_digest:
        raise ValueError('N rows differ from the paired parent coordinates')
    write(directory/'coordinates.json', coordinates)
    progress('Fitting the matched capacity head')
    state = directory/'state.npz'
    state_hash = save(state, fit(samples))
    model = load(state, state_hash)
    scores, masks = {}, {}
    for field in training:
        progress('Calibrating N on ' + field)
        image, masks[field], pitch = study_field(field, root)
        scores[field] = predict(image, pitch, model)
    threshold = metrics.calibrate(scores, masks, {f: MARKED[f]['group'] for f in training})
    if not np.isfinite(threshold):
        raise ValueError('No finite training cutoff')
    receipt = dict(method='N', search=search, fold=fold, seed_offset=offset,
                   train_fields=training, validation_fields=validation,
                   coordinate_digest=identity, native_row_hashes=row_hashes,
                   projection_seed=SEED, matrix=model.matrix.tolist(),
                   projection_hash=hashlib.sha256(model.matrix.tobytes()).hexdigest(),
                   iterations=int(model.head.n_iter_[0]), fitted_state_hash=state_hash,
                   threshold=threshold)
    write(directory/'head.json', receipt)
    return receipt
