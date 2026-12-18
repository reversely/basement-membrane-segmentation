"""Transfer frozen TEM readouts to a clean native plane, without labels or recalibration."""
from math import isfinite
from numbers import Integral, Real

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import encoder as vit
from nomad_harness import five_models, grid_features, head_models, methods


BLOCKS = (6, 12)
GRIDS = ('original', 'overlap')
_W_RADIUS_NM = 500  # Largest square half-width in methods._native(..., 'W').


def _pitch_nm(pitch):
    pair = np.asarray(pitch)
    if (pair.shape not in ((), (2,)) or pair.dtype.kind not in 'iuf'
            or not np.isfinite(pair).all() or np.any(pair <= 0)):
        raise ValueError('Expected a positive lateral pitch in nm or an (x, y) pair')
    if pair.ndim and pair[0] != pair[1]:
        raise ValueError('Anisotropic pixels are unsupported by the frozen W readout')
    return float(pair.flat[0])


def _heads(states, cutoffs):
    """Cache each head's exact first affine projection, including its training scaler."""
    if set(states) != set(BLOCKS) or set(cutoffs) != set(BLOCKS):
        raise ValueError('Require both registered depths')
    folds = tuple(sorted(states[BLOCKS[0]]))
    if len(folds) != 5 or any(not isinstance(k, str) or not k for k in folds):
        raise ValueError('Expected five named frozen folds')
    heads = {}
    for block in BLOCKS:
        if set(states[block]) != set(folds) or set(cutoffs[block]) != set(folds):
            raise ValueError('Mismatched frozen folds')
        heads[block] = []
        for fold in folds:
            state, thresholds = states[block][fold], cutoffs[block][fold]
            if (set(thresholds) != set(GRIDS)
                    or any(not isinstance(t, Real) or isinstance(t, bool) or not isfinite(t)
                           for t in thresholds.values())):
                raise ValueError('Require finite training cutoffs on both grids')
            if (set(state) != set(head_models.SHAPES)
                    or any(a.shape != head_models.SHAPES[k] or a.dtype.kind != 'f'
                           or not np.isfinite(a).all() for k, a in state.items())
                    or np.any(state['scale'] <= 0)):
                raise ValueError('Invalid frozen head')
            weight = state['first'] / state['scale'][:, None]
            bias = state['bias'] - state['mean'] @ weight
            heads[block].append((weight, bias, state))
    return folds, heads


def _outputs(folds, image, allocate):
    allocated = []

    def array(block, grid, name, shape, dtype):
        dtype = np.dtype(dtype)
        a = np.empty(shape, dtype) if allocate is None else allocate(block, grid, name, shape, dtype)
        if (not isinstance(a, np.ndarray) or a.shape != shape or a.dtype != dtype or not a.flags.writeable
                or np.shares_memory(image, a) or any(np.shares_memory(a, other) for other in allocated)):
            raise ValueError('Expected distinct writable arrays of the requested shape and dtype')
        allocated.append(a)
        return a

    shape = image.shape
    stack = (len(folds), *shape)
    return {block: {grid: dict(folds=folds,
                              scores=array(block, grid, 'scores', stack, np.float32),
                              decisions=array(block, grid, 'decisions', stack, np.bool_),
                              fraction=array(block, grid, 'fraction', shape, np.float32),
                              mask=array(block, grid, 'mask', shape, np.bool_))
                    for grid in GRIDS} for block in BLOCKS}


def _tokens(encoder, padded, positions):
    """Use the same reflected 448 px views, normalization and final LayerNorm at both depths."""
    import torch

    planes = np.stack([padded[y:y+vit.TILE, x:x+vit.TILE] for y, x in positions])
    pixels = torch.from_numpy(planes).float()[:, None] / 255
    mean = pixels.new_tensor((.485, .456, .406)).reshape(1, 3, 1, 1)
    std = pixels.new_tensor((.229, .224, .225)).reshape(1, 3, 1, 1)
    rgb = (pixels.expand(-1, 3, -1, -1) - mean) / std
    outputs = encoder.get_intermediate_layers(rgb, n=[k-1 for k in BLOCKS], norm=True)
    start, stop = vit.RECIPE['token_crop']
    width = vit.TILE // encoder.patch_size
    tokens = {}
    for block, data in zip(BLOCKS, outputs, strict=True):
        if (data.shape != (len(positions), width**2, vit.CHANNELS) or data.dtype != torch.float32
                or not torch.isfinite(data).all()):
            raise ValueError('Invalid intermediate patch tensor')
        grid = data.reshape(len(positions), width, width, vit.CHANNELS).permute(0, 3, 1, 2)
        tokens[block] = grid[:, :, start:stop, start:stop].contiguous().numpy()
    return tokens


def _native_band(image, pitch, y, height):
    # Include the full W support on both sides. Only genuine image edges reflect.
    halo = round(_W_RADIUS_NM / pitch)
    first = max(0, y-halo)
    band = image[first:y+height+halo]
    return methods._native(band, pitch, 'W')[y-first:y-first+height]


def _view(features, tokens, head):
    """Apply the complete nonlinear head inside one view, as in five_models.both."""
    weight, bias, state = head
    h, w = features.shape[:2]
    projected = tokens.transpose(1, 2, 0) @ weight[head_models.NATIVE:]
    hidden = features.reshape(-1, head_models.NATIVE) @ weight[:head_models.NATIVE]
    hidden += five_models.expand(projected, h, w).reshape(-1, head_models.WIDTH)
    hidden += bias
    return head_models._logits(hidden, state, 'tanh').reshape(h, w)


def _flush(results, cutoffs, totals, count, y, length):
    """Commit rows once no later origin can affect them, then retain just the shared strip."""
    if not count[:length].all():
        raise ValueError('Incomplete overlap coverage')
    rows = slice(y, y+length)
    for block, sums in totals.items():
        overlap = results[block]['overlap']['scores']
        np.divide(sums[:, :length], count[:length], out=overlap[:, rows])
        for grid, product in results[block].items():
            scores = product['scores'][:, rows]
            if not np.isfinite(scores).all():
                raise ValueError('Nonfinite native logits')
            decisions = product['decisions'][:, rows]
            folds = product['folds']
            for i, fold in enumerate(folds):
                np.greater_equal(scores[i], cutoffs[block][fold][grid], out=decisions[i])
            votes = decisions.sum(axis=0, dtype=np.uint8)
            np.divide(votes, len(folds), out=product['fraction'][rows])
            np.greater(votes, len(folds)//2, out=product['mask'][rows])
        sums[:, :-length] = sums[:, length:]
        sums[:, -length:] = 0
    count[:-length] = count[length:]
    count[-length:] = 0


def predict(image, encoder, states, *, pitch, cutoffs, stride, batch, progress=None, allocate=None):
    """Predict both grids for each block, preserving all five calibrated decisions.

    Supply a verified frozen CPU encoder, states[block][fold] and training
    cutoffs[block][fold][grid]. Pitch is in nm. Stride is the registered
    half-core stride in pixels. Batch controls simultaneous encoder views.
    progress(done, total) receives completed view counts.

    The result is indexed by integer block (6, 12), then by grid ('original',
    'overlap'). Each entry includes the sorted folds tuple, float32 scores and
    bool decisions of shape (5, height, width), plus a float32 vote fraction
    and bool majority mask at native resolution. The fraction is uncalibrated.
    allocate(block, grid, name, shape, dtype) may supply writable memory maps.
    Their persistence and lifetime belong to the caller.
    """
    import torch

    if not isinstance(image, np.ndarray) or image.ndim != 2 or image.dtype != np.uint8 or not image.size:
        raise ValueError('Expected a nonempty native uint8 image')
    if (not isinstance(stride, Integral) or stride != vit.CORE//2
            or not isinstance(batch, Integral) or isinstance(batch, bool) or batch < 1):
        raise ValueError('Expected half-core stride and positive integer batch size')
    pitch = _pitch_nm(pitch)
    if (encoder.training or len(encoder.blocks) != BLOCKS[-1]
            or encoder.patch_size != vit.TILE//32
            or any(p.requires_grad or p.device.type != 'cpu' or p.dtype != torch.float32
                   for p in encoder.parameters())):
        raise ValueError('Expected the frozen CPU ViT-S/14 in evaluation mode')
    folds, heads = _heads(states, cutoffs)
    positions = grid_features.origins(image.shape, 0, stride)
    original = set(vit.tile_origins(image.shape))
    if not original.issubset(positions):
        raise ValueError('Original views missing from overlap geometry')
    results = _outputs(folds, image, allocate)
    height, width = image.shape
    count = np.zeros((min(height, vit.CORE), width), dtype=np.uint8)
    totals = {b: np.zeros((len(folds), *count.shape), dtype=np.float64) for b in BLOCKS}
    padded = np.pad(image, ((vit.HALO, vit.HALO+vit.CORE),)*2, mode='reflect')
    start = None
    with torch.inference_mode(), threadpool_limits(limits=1, user_api='blas'):
        for index in range(0, len(positions), batch):
            views = positions[index:index+batch]
            tokens = _tokens(encoder, padded, views)
            for j, (y, x) in enumerate(views):
                if start != y:
                    if start is not None:
                        _flush(results, cutoffs, totals, count, start, y-start)
                    start = y
                    native = _native_band(image, pitch, y, vit.CORE)
                features = native[:, x:x+vit.CORE]
                h, w = features.shape[:2]
                columns = slice(x, x+w)
                for block in BLOCKS:
                    for i, head in enumerate(heads[block]):
                        values = _view(features, tokens[block][j], head)
                        totals[block][i, :h, columns] += values
                        if (y, x) in original:
                            results[block]['original']['scores'][i, y:y+h, columns] = values
                count[:h, columns] += 1
            if progress:
                progress(index+len(views), len(positions))
        _flush(results, cutoffs, totals, count, start, height-start)
    return results
