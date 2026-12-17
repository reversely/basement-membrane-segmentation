"""Training-only local prototypes on the frozen block-6 grid.

Normalize in float64, storing unit descriptors as float32. Compute all cosine
similarities for one view in a single float32 matrix product, clipped to the
cosine range. Equality at that precision is a tie. Each tied maximum shares
the class weight equally. Class means, field and region weighting, bilinear
placement and overlap averaging use float64 before the final float32 cast.

The caller excludes the query region and the held fold before supplying the
source fields. No targets, teacher weights or fitted thresholds enter project.
"""
from collections import Counter
from dataclasses import dataclass, fields
from hashlib import sha256
from numbers import Integral, Real
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import encoder, five_models, grid_features


_START, _STOP = encoder.RECIPE['token_crop']
_SIDE = _STOP - _START
_CLASSES = ('unmarked', 'painted')


@dataclass(frozen=True)
class Bank:
    """Class-major prototypes in row-major core order.

    cores[p] is the native (row, column) origin. indices[offsets[p]:offsets[p+1]]
    retains every original C-order flat location used to form prototype p.
    """

    field: str
    shape: tuple[int, int]
    pitch_nm: float
    labels: np.ndarray
    cores: np.ndarray
    vectors: np.ndarray
    offsets: np.ndarray
    indices: np.ndarray


def _integer(value):
    return isinstance(value, Integral) and not isinstance(value, bool)


def _shape(shape):
    if (not isinstance(shape, (tuple, list)) or len(shape) != 2
            or any(not _integer(n) or n <= 0 for n in shape)):
        raise ValueError('Require two positive native dimensions')
    return tuple(map(int, shape))


def _name(value):
    if not isinstance(value, str) or not value or not all(c.isalnum() or c in '-_' for c in value):
        raise ValueError('Invalid source field or group')
    return value


def _positions(indices, shape):
    if (indices.ndim != 1 or indices.dtype.kind not in 'iu' or not len(indices)
            or indices.min() < 0 or indices.max() >= shape[0]*shape[1]
            or len(np.unique(indices)) != len(indices)):
        raise ValueError('Require unique native flat indices within the source field')
    points = np.column_stack(np.divmod(indices.astype(np.int64, copy=False), shape[1]))
    return points // encoder.CORE * encoder.CORE


def _unit(values):
    work = np.asarray(values, dtype=np.float64)
    norms = np.sqrt(np.einsum('ij,ij->i', work, work))
    if not np.isfinite(norms).all() or np.any(norms <= 0):
        raise ValueError('Require finite nonzero descriptor norms')
    return work/norms[:, None]


def _validate(bank):
    if not isinstance(bank, Bank):
        raise ValueError('Expected a reference bank')
    _name(bank.field)
    shape = _shape(bank.shape)
    if (not isinstance(bank.pitch_nm, Real) or isinstance(bank.pitch_nm, bool)
            or not np.isfinite(bank.pitch_nm) or bank.pitch_nm <= 0):
        raise ValueError('Expected a positive source pitch in nm')
    n = bank.labels.size
    if (bank.labels.shape != (n,) or bank.labels.dtype != np.bool_ or not bank.labels.any() or bank.labels.all()
            or bank.cores.shape != (n, 2) or bank.cores.dtype != np.int64
            or bank.vectors.shape != (n, encoder.CHANNELS) or bank.vectors.dtype != np.float32
            or bank.offsets.shape != (n+1,) or bank.offsets.dtype != np.int64
            or bank.indices.dtype != np.int64 or bank.offsets[0] != 0 or bank.offsets[-1] != len(bank.indices)
            or (bank.offsets[1:] <= bank.offsets[:-1]).any()):
        raise ValueError('Incomplete class or prototype arrays')
    norms = np.linalg.norm(bank.vectors.astype(np.float64), axis=1)
    if not np.isfinite(norms).all() or np.any(np.abs(norms-1) > np.finfo(np.float32).eps):
        raise ValueError('Expected normalized prototype vectors')
    keys = list(zip(bank.labels.tolist(), map(tuple, bank.cores.tolist())))
    positions = _positions(bank.indices, shape)
    if (keys != sorted(set(keys))
            or not np.array_equal(positions, np.repeat(bank.cores, np.diff(bank.offsets), axis=0))):
        raise ValueError('Overlapping, unordered or misplaced prototypes')
    for array in (bank.labels, bank.cores, bank.vectors, bank.offsets, bank.indices):
        array.flags.writeable = False
    return bank


def make_bank(field, shape, pitch_nm, indices, labels, features):
    """Each sampled pixel votes once in the mean of its class in its original core."""
    shape = _shape(shape)
    indices, labels, features = map(np.asarray, (indices, labels, features))
    cores = _positions(indices, shape)
    if (labels.shape != indices.shape or labels.dtype.kind not in 'biu'
            or not np.isin(labels, (0, 1)).all() or not labels.any() or labels.all()):
        raise ValueError('Require painted and unmarked sampled rows')
    if features.shape != (len(indices), encoder.CHANNELS) or features.dtype not in (np.float32, np.float64):
        raise ValueError('Require the 384 block-6 feature channels only')
    # Canonical order also makes means independent of the incoming row order.
    order = np.lexsort((indices, cores[:, 1], cores[:, 0], labels))
    indices = indices[order].astype(np.int64, copy=False)
    cores, labels = cores[order], labels[order].astype(bool, copy=False)
    boundary = (labels[1:] != labels[:-1]) | (cores[1:] != cores[:-1]).any(axis=1)
    offsets = np.r_[0, np.flatnonzero(boundary)+1, len(indices)].astype(np.int64)
    first = offsets[:-1]
    means = np.add.reduceat(_unit(features[order]), first, axis=0) / np.diff(offsets)[:, None]
    vectors = _unit(means).astype(np.float32)
    return _validate(Bank(field, shape, pitch_nm, labels[first], cores[first], vectors, offsets, indices))


def _arrays(bank):
    return dict(field=np.asarray(bank.field), shape=np.asarray(bank.shape, dtype=np.int64),
                pitch_nm=np.asarray(bank.pitch_nm, dtype=np.float64), labels=bank.labels, cores=bank.cores,
                vectors=bank.vectors, offsets=bank.offsets, indices=bank.indices)


def _identity(bank):
    h = sha256()
    for name, array in _arrays(bank).items():
        h.update(repr((name, array.dtype.str, array.shape)).encode('ascii'))
        h.update(array.tobytes())
    return h.hexdigest()


def save_bank(bank, path):
    """Persist only plain NumPy types. The caller owns the file and its receipt."""
    with Path(path).open('xb') as handle:
        np.savez(handle, **_arrays(_validate(bank)))


def load_bank(path):
    with np.load(path, allow_pickle=False) as saved:
        if sorted(saved.files) != sorted(f.name for f in fields(Bank)):
            raise ValueError('Unexpected bank schema')
        if (saved['field'].shape or saved['field'].dtype.kind != 'U'
                or saved['shape'].shape != (2,) or saved['shape'].dtype != np.int64
                or saved['pitch_nm'].shape or saved['pitch_nm'].dtype != np.float64):
            raise ValueError('Invalid source metadata')
        return _validate(Bank(saved['field'].item(), tuple(saved['shape'].tolist()), saved['pitch_nm'].item(),
                              saved['labels'], saved['cores'], saved['vectors'], saved['offsets'], saved['indices']))


def _layout(shape, stride, banks, groups):
    shape = _shape(shape)
    if not _integer(stride) or stride not in (encoder.CORE, encoder.CORE//2):
        raise ValueError('Expected an original or half-core stride')
    if not banks or set(banks) != set(groups):
        raise ValueError('Require a group for exactly each supplied source field')
    names = sorted(_name(k) for k in banks)
    counts = Counter(_name(groups[f]) for f in names)
    sources = []
    for f in names:
        bank = _validate(banks[f])
        if bank.field != f:
            raise ValueError('Source identity differs from its bank')
        sources.append((bank, groups[f], 1.0 / (len(counts)*counts[groups[f]])))
    return shape, grid_features.origins(shape, 0, stride), sources


def _metadata(shape, stride, sources):
    return dict(shape=np.asarray(shape, dtype=np.int64), stride=np.int64(stride),
                fields=np.array([b.field for b, _, _ in sources]), groups=np.array([g for _, g, _ in sources]),
                banks=np.array([_identity(b) for b, _, _ in sources]))


def _view(query, vectors, sources, records, view):
    unit = _unit(query.reshape(encoder.CHANNELS, -1).T).astype(np.float32)
    similarities = unit @ vectors.T
    np.clip(similarities, -1, 1, out=similarities)
    margins = np.zeros((len(unit), 2), dtype=np.float64)
    scores, counts, selected = [], [], []
    position = 0
    for bank, _, weight in sources:
        split = int(np.searchsorted(bank.labels, True))
        for start, stop, sign in ((0, split, -1), (split, len(bank.labels), 1)):
            values = similarities[:, position+start:position+stop]
            maxima = values.max(axis=1)
            margins[:, 0] += sign*weight*maxima.astype(np.float64)
            margins[:, 1] += sign*weight*values.mean(axis=1, dtype=np.float64)
            if records is not None:
                matched = values == maxima[:, None]
                scores.append(maxima)
                counts.append(matched.sum(axis=1, dtype=np.int32))
                selected.append((np.nonzero(matched)[1]+start).astype(np.int32))
        position += len(bank.labels)
    if records is not None:
        # Indexed by field, class and token. The sparse list retains every tie.
        records[f'scores_{view}'] = np.concatenate(scores)
        records[f'offsets_{view}'] = np.r_[np.int64(0), np.cumsum(np.concatenate(counts), dtype=np.int64)]
        records[f'winners_{view}'] = np.concatenate(selected)
    return margins.reshape(_SIDE, _SIDE, 2)


def _expand(margins, height, width):
    # five_models.expand rounds each view to float32. Retain float64 here so
    # signed contributions can be added directly across overlapping views.
    ix, dx = five_models.interpolation(width)
    iy, dy = five_models.interpolation(height)
    horizontal = margins[:, ix]*(1-dx)[None, :, None] + margins[:, ix+1]*dx[None, :, None]
    return horizontal[iy]*(1-dy)[:, None, None] + horizontal[iy+1]*dy[:, None, None]


def project(tokens, shape, stride, banks, groups, trace=None):
    """Return nearest and mean signed reference maps, each [height, width] float32.

    tokens follows the registered row-major order [views, 384, 18, 18]. Only
    one view's similarity matrix exists at a time. A trace directory receives
    nearest.npz with per-view records for sparse, pixel-level inspection.
    """
    shape, views, sources = _layout(shape, stride, banks, groups)
    if (not isinstance(tokens, np.ndarray) or tokens.dtype != np.float32
            or tokens.shape != (len(views), encoder.CHANNELS, _SIDE, _SIDE)):
        raise ValueError('Expected the complete dense token grid')
    records = _metadata(shape, stride, sources) if trace is not None else None
    if records is not None:
        trace = Path(trace)
        trace.mkdir(parents=True, exist_ok=True)
        path = trace/'nearest.npz'
        if path.exists():
            raise FileExistsError(path)
    vectors = np.concatenate([b.vectors for b, _, _ in sources])
    total = np.zeros((*shape, 2), dtype=np.float64)
    count = np.zeros(shape, dtype=np.uint8)
    with threadpool_limits(limits=1, user_api='blas'):
        for i, (y, x) in enumerate(views):
            margins = _view(tokens[i], vectors, sources, records, i)
            area = np.s_[y:y+encoder.CORE, x:x+encoder.CORE]
            total[area] += _expand(margins, *count[area].shape)
            count[area] += 1
    if not count.all() or not np.isfinite(total).all():
        raise ValueError('Incomplete or nonfinite reference maps')
    total /= count[..., None]
    if records is not None:
        with path.open('xb') as handle:
            np.savez(handle, **records)
    return total[..., 0].astype(np.float32), total[..., 1].astype(np.float32)


def _footprint(row, col):
    indices, fraction = five_models.interpolation(encoder.CORE)
    for j, wy in enumerate((1-fraction[row], fraction[row])):
        for i, wx in enumerate((1-fraction[col], fraction[col])):
            if wy*wx:
                yield int(indices[row]+j), int(indices[col]+i), float(wy*wx)


def _winners(saved, view, n):
    scores, offsets, winners = (saved[f'{key}_{view}'] for key in ('scores', 'offsets', 'winners'))
    size = n*len(_CLASSES)*_SIDE**2
    if (scores.dtype != np.float32 or scores.shape != (size,) or not np.isfinite(scores).all()
            or np.any(np.abs(scores) > 1) or winners.ndim != 1 or winners.dtype != np.int32
            or offsets.shape != (size+1,) or offsets.dtype != np.int64 or offsets[0] != 0
            or offsets[-1] != len(winners) or (offsets[1:] <= offsets[:-1]).any()):
        raise ValueError('Incomplete winner trace')
    return scores, offsets, winners


def trace_pixel(trace, banks, groups, shape, stride, y, x):
    """One signed contribution per view, token, field, class and tied prototype.

    Each view is identified by its native origin. Token coordinates index the
    cropped 18-by-18 grid. Source coordinates are (row, column) in native
    pixels. Pitch, token spacing and the clipped core extent are in nm.
    """
    shape, views, sources = _layout(shape, stride, banks, groups)
    if not (_integer(y) and _integer(x) and 0 <= y < shape[0] and 0 <= x < shape[1]):
        raise ValueError('Query pixel outside the native field')
    covering = [(i, top, left) for i, (top, left) in enumerate(views)
                if 0 <= y-top < encoder.CORE and 0 <= x-left < encoder.CORE]
    result = []
    with np.load(Path(trace)/'nearest.npz', allow_pickle=False) as saved:
        metadata = _metadata(shape, stride, sources)
        if any(k not in saved or not np.array_equal(saved[k], v) for k, v in metadata.items()):
            raise ValueError('Trace does not match the requested banks, groups or grid')
        for i, top, left in covering:
            scores, offsets, winners = _winners(saved, i, len(sources))
            for ty, tx, spatial in _footprint(y-top, x-left):
                for j, (bank, group, mass) in enumerate(sources):
                    for label, name in enumerate(_CLASSES):
                        slot = ((j*len(_CLASSES)+label)*_SIDE+ty)*_SIDE+tx
                        ids = winners[offsets[slot]:offsets[slot+1]]
                        if (ids[0] < 0 or ids[-1] >= len(bank.labels) or (ids[1:] <= ids[:-1]).any()
                                or (bank.labels[ids] != label).any()):
                            raise ValueError('Invalid prototype identifiers for traced class')
                        weight = (1 if label else -1)*mass*spatial/(len(covering)*len(ids))
                        similarity = float(scores[slot])
                        for p in ids.tolist():
                            locations = bank.indices[bank.offsets[p]:bank.offsets[p+1]]
                            coords = np.column_stack(np.divmod(locations, bank.shape[1]))
                            core = bank.cores[p].tolist()
                            pitch = float(bank.pitch_nm)
                            extent = [min(encoder.CORE, size-start)*pitch for size, start in zip(bank.shape, core)]
                            result.append(dict(field=bank.field, group=group, pitch_nm=pitch, core=core,
                                extent_nm=extent, token_pitch_nm=grid_features.TOKEN*pitch,
                                prototype=p, ties=len(ids), indices=locations.tolist(), coordinates=coords.tolist(),
                                view=[top, left], token=[ty, tx], similarity=similarity, weight=weight,
                                contribution=weight*similarity, **{'class': name}))
    return result
