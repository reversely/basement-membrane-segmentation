"""Single-use fit, training-only calibration, or one anonymous inference.

This file is packaged with the numeric kernels. No study paths, reference
metadata, ledger access or comparison logic are inputs to the executable.
"""
import json
from pathlib import Path
import sys
import time

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_info, threadpool_limits

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = 'policy'

from . import capacity_control as capacity
from . import controls, directional_support, encoder, grid_features, methods, metrics, pitch_control, smoothing
from .study_recipe import BASES, BRIGHTNESS, DIRECTION, Procedure


def write(name, value):
    np.save(name+'.npy', np.asarray(value, order='C'), allow_pickle=False)


def read_state(root, procedure):
    values = {}
    for key, (shape, kind) in procedure.schema().items():
        value = np.load(root/(key+'.npy'), allow_pickle=False)
        if value.shape != shape or value.dtype != kind or not np.isfinite(value).all():
            raise ValueError('Unexpected stored state for '+key)
        values[key] = value

    def scaler(prefix):
        transform = StandardScaler()
        transform.mean_ = values[prefix+'mean']
        transform.scale_ = values[prefix+'scale']
        transform.n_features_in_ = len(transform.mean_)
        if np.any(transform.scale_ <= 0):
            raise ValueError('Nonpositive training standard deviation')
        return transform

    model = LogisticRegression()
    model.coef_, model.intercept_ = values['coefficients'], values['intercept']
    model.classes_, model.n_iter_ = np.array([0, 1]), values['iterations']
    model.n_features_in_ = procedure.width
    if procedure.method == 'N':
        if not np.array_equal(values['matrix'], capacity.projection()):
            raise ValueError('Changed projection')
        return capacity.Model(scaler('native_'), values['matrix'], scaler(''), model)
    return methods.Fitted(procedure.method, scaler(''), model)


def save_state(procedure, fitted):
    values = dict(mean=fitted.scaler.mean_, scale=fitted.scaler.scale_, coefficients=fitted.head.coef_,
                  intercept=fitted.head.intercept_, iterations=fitted.head.n_iter_)
    if procedure.method == 'N':
        values.update(native_mean=fitted.native.mean_, native_scale=fitted.native.scale_, matrix=fitted.matrix)
    if not 0 < int(values['iterations'][0]) < fitted.head.max_iter:
        raise ValueError('Training failed the convergence rule')
    for key, (shape, kind) in procedure.schema().items():
        value = values[key]
        if value.shape != shape or not np.isfinite(value).all() or not np.array_equal(value, value.astype(kind)):
            raise ValueError('Invalid model output for '+key)
        write(key, value.astype(kind, copy=False))


def planes(plane, procedure, training):
    with np.load(plane, allow_pickle=False) as archive:
        expected = {'image', 'pitch'}
        if training:
            expected.update(('mask', 'coordinates', 'group'))
        if set(archive.files) != expected:
            raise ValueError('Unexpected input volume')
        image, pitch = archive['image'], archive['pitch'].item()
        if image.ndim != 2 or image.dtype != np.uint8 or pitch <= 0 or not np.isfinite(pitch):
            raise ValueError('Invalid clean image')
        payload = {k: archive[k] for k in expected - {'image', 'pitch'}}
    values, step = pitch_control.resample(image, pitch, procedure.pitch)
    grids = {}
    for i, key in enumerate(procedure.grids):
        tokens = np.load(plane.with_suffix(f'.tokens-{i}.npy'), mmap_mode='r', allow_pickle=False)
        positions = grid_features.origins(values.shape, *key)
        if (tokens.shape[:2] != (len(positions), encoder.CHANNELS) or tokens.dtype != np.float32
                or tokens.ndim != 4 or not np.isfinite(tokens).all()):
            raise ValueError('Unusable encoder input')
        grids[key] = tokens
    return values, step, image.shape, grids, payload


def native(procedure, image, pitch, revision):
    if revision is not None:
        if procedure.branch not in BRIGHTNESS:
            raise ValueError('Feature patch outside the authorized branch')
        values = revision.features(image, pitch)
    elif procedure.branch in DIRECTION:
        values = directional_support.native(image, pitch, procedure.branch)
    else:
        values = methods._native(image, pitch, 'W' if procedure.method == 'N' else procedure.branch)
    channels = procedure.width - (encoder.CHANNELS if procedure.encoded or procedure.method == 'N' else 0)
    if (not isinstance(values, np.ndarray) or values.shape != (*image.shape, channels)
            or values.dtype != np.float32 or not np.isfinite(values).all()):
        raise ValueError('Invalid native channels')
    return values


def samples(procedure, plane, revision):
    image, pitch, shape, grids, payload = planes(plane, procedure, True)
    mask, indices = payload['mask'], payload['coordinates']
    if mask.shape != shape or mask.dtype != bool or indices.shape != (capacity.ROWS,):
        raise ValueError('Invalid sampling inputs')
    labels = mask.ravel()[indices].astype(int)
    tokens = next(iter(grids.values()), None)
    if procedure.pitch == 'fixed':
        view = pitch_control.Grid(image, pitch, shape, procedure.method, tokens, {})
        values = pitch_control.sample_features(view, indices)
    elif procedure.branch in DIRECTION:
        values = directional_support.sample_features(image, pitch, procedure.branch, indices, tokens=tokens)
    else:
        values = []
        if procedure.branch:
            block = native(procedure, image, pitch, revision)
            values.append(block.reshape(-1, block.shape[-1])[indices])
        if tokens is not None:
            values.append(encoder.sample_features(tokens, shape, indices))
        values = np.column_stack(values)
    return values, labels


def project(procedure, model, image, pitch, grids, revision):
    if procedure.method == 'N':
        return capacity.predict(image, pitch, model)
    if procedure.method in BASES and procedure.grid == 'native':
        if procedure.encoded:
            return encoder.predict_from_tokens(next(iter(grids.values())), image, pitch, model)
        return methods.predict(image, pitch, model, 'study')
    if not procedure.encoded:
        if procedure.branch in DIRECTION:
            return directional_support.predict(image, pitch, procedure.branch,
                                               methods.Fitted('W', model.scaler, model.head))
        if revision is None:
            return methods.predict(image, pitch, model, 'study')
        x = native(procedure, image, pitch, revision).reshape(-1, procedure.width)
        scores = np.empty(len(x), dtype=np.float32)
        for start in range(0, len(x), 262144):
            part = x[start:start+262144]
            scores[start:start+len(part)] = model.head.decision_function(model.scaler.transform(part))
        return scores.reshape(image.shape)
    coeff = model.head.coef_[0] / model.scaler.scale_
    bias = np.float32(model.head.intercept_[0] - np.dot(coeff, model.scaler.mean_))
    local = None
    if procedure.branch:
        block = native(procedure, image, pitch, revision)
        local = np.einsum('c,yxc->yx', coeff[:-encoder.CHANNELS], block, optimize=False).astype(np.float32)
    scores = []
    for (offset, stride), tokens in grids.items():
        values = grid_features.project(tokens, image.shape, coeff[-encoder.CHANNELS:], offset, stride)
        if local is not None:
            values += local
        values += bias
        scores.append(values)
    return scores[0] if len(scores) == 1 else np.mean(scores, axis=0, dtype=np.float64).astype(np.float32)


def predict(procedure, model, plane, revision, training, *, displace=False):
    image, pitch, shape, grids, payload = planes(plane, procedure, training)
    start = time.perf_counter()
    score = project(procedure, model, image, pitch, grids, revision)
    if score.shape != shape:
        score = pitch_control.sampling.centers(score, shape)
    if procedure.smooth_nm:
        score = smoothing.smooth(score, pitch, procedure.smooth_nm)
    elapsed = time.perf_counter() - start
    if score.shape != shape or score.dtype != np.float32 or not np.isfinite(score).all() or np.ptp(score) == 0:
        raise ValueError('Invalid native score map')
    if displace:
        if training or procedure != Procedure('W+E'):
            raise ValueError('Wrong source for alignment control')
        write('displaced', controls.displaced_encoder(image, pitch, model, next(iter(grids.values())), score))
    return score, payload, elapsed


def train(root, procedure, revision, calibrate_only):
    training = sorted(root.glob('plane-*.npz'))
    if not training or (not calibrate_only and procedure != procedure.head):
        raise ValueError('A fit requires its original head and complete training inputs')
    if not calibrate_only:
        parts = [samples(procedure, plane, revision) for plane in training]
        model = capacity.fit(parts) if procedure.method == 'N' else methods.fit(parts, procedure.method)
        save_state(procedure, model)
        del parts, model
    model = read_state(root if calibrate_only else Path.cwd(), procedure)
    scores, labels, groups = {}, {}, {}
    for plane in training:
        score, payload, _ = predict(procedure, model, plane, revision, True)
        scores[plane.stem] = score
        labels[plane.stem] = payload['mask']
        groups[plane.stem] = payload['group'].item()
        write(plane.stem, score)
    write('threshold', np.float64(metrics.calibrate(scores, labels, groups)))


def profile(root, procedure, revision):
    """Exercise the registered transformation on one clean field without fitting a head."""
    started = time.perf_counter()
    plane = root/'input.npz'
    if procedure != procedure.head:
        model = read_state(root,procedure.head)
        predict(procedure,model,plane,revision,False)
    else:
        image,pitch,_,grids,_ = planes(plane,procedure,False)
        if procedure.branch:
            values = native(procedure,image,pitch,revision)
            if procedure.method == 'N':
                reference = read_state(root,Procedure('W'))
                rows, matrix = values.reshape(-1,capacity.NATIVE),capacity.projection()
                for i in range(0,len(rows),capacity.ROWS):
                    channels = capacity._expand(rows[i:i+capacity.ROWS],reference.scaler,matrix)
                    if channels.shape[1] != procedure.width or not np.isfinite(channels).all():
                        raise ValueError('Changed expansion channels')
        elif not grids:
            raise ValueError('Missing profiled representation')
    write('seconds',np.float64(time.perf_counter()-started))


def execute(root, request):
    procedure = Procedure(**request['procedure'])
    revision = None
    if request['revision']:
        import candidate as revision
    role = request['role']
    if role == 'profile':
        profile(root,procedure,revision)
    elif role in ('fit', 'calibrate'):
        train(root, procedure, revision, role == 'calibrate')
    elif role == 'infer':
        model = read_state(root, procedure)
        score, _, elapsed = predict(procedure, model, root/'input.npz', revision, False,
                                    displace=request['alignment'])
        threshold = np.load(root/'threshold.npy', allow_pickle=False).item()
        write('score', score)
        write('mask', score >= threshold)
        write('prediction_seconds', np.float64(elapsed))
    else:
        raise ValueError('Invalid worker role')


def main():
    root = Path(sys.argv[1])
    request = json.loads((root/'request.json').read_text(encoding='utf-8'))
    threads = request['blas_threads']
    with threadpool_limits(threads, user_api='blas'):
        observed = {x['num_threads'] for x in threadpool_info() if x['user_api'] == 'blas'}
        if observed != {threads}:
            raise ValueError('Cannot establish the registered BLAS concurrency')
        execute(root, request)


if __name__ == '__main__':
    main()
