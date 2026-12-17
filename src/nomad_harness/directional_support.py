"""Phase 5 D. Replace W's outer square by a tensor-oriented physical ellipse."""
import math

import numpy as np

from . import encoder, grid_features, methods
from .proposals import tensor_components


LONG_NM, SHORT_NM = 500, 100
VARIANTS = ('along', 'transverse')
# Keep the active row endpoints and their prefix sums small during dense scoring.
_BATCH_CENTRES = 1 << 14


def _shape(image, pitch, variant, indices):
    """Describe E for offsets d satisfying d.T inv(E) d <= 1, in pixels.

    E = b² I + (a²-b²) P. The projector P onto the smaller tensor eigenvector
    is invariant to sign, so no angular bins or orientation convention enter
    pooling. Rotating by a right angle changes P to I-P.
    """
    rr, rc, cc = (v.ravel() for v in tensor_components(image, pitch))
    if indices is not None:
        rr, rc, cc = rr[indices], rc[indices], cc[indices]
    delta = rr - cc
    gap = np.hypot(delta, 2 * rc)
    tied = gap == 0
    a, b = LONG_NM / pitch, SHORT_NM / pitch
    sign = 1 if variant == 'along' else -1
    factor = np.divide(sign * (a*a - b*b), gap, out=np.zeros_like(gap), where=~tied)
    # Use rows or columns as scanlines, whichever needs fewer steps.
    swap = sign * delta < 0
    span_squared = (a*a + b*b - np.abs(factor * delta)) / 2
    span_squared[tied] = a*b
    return swap, span_squared, -factor * rc


def _prefix(image, radius, bits):
    """Two integer sums per lookup. Low bits hold sum(I), high bits sum(I²)."""
    # NumPy symmetric is the half-sample reflection used by ndimage reflect.
    z = np.pad(image, radius, mode='symmetric').astype(np.int64)
    prefix = np.empty((len(z), z.shape[1]+1), dtype=np.int64)
    prefix[:, 0] = 0
    z += (z*z) << bits
    np.cumsum(z, axis=1, out=prefix[:, 1:])
    return prefix


def _pool(prefix, centres, span_squared, cross, ab, bits):
    """Integrate the exact integer-lattice ellipse, including edge pixels."""
    spans = np.floor(np.sqrt(span_squared)).astype(np.intp)
    # Sort within this strip so each new scanline only visits active centres.
    order = np.argsort(-spans, kind='stable')
    height = span_squared[order]
    slope = cross[order] / height
    scale = ab / height
    stride = prefix.shape[1]
    sums = prefix.ravel()
    origin = centres[order]
    half = np.floor(ab / np.sqrt(height)).astype(np.intp)
    total = sums[origin + half + 1] - sums[origin - half]
    count = 2 * half + 1
    active = np.cumsum(np.bincount(spans)[::-1])[::-1]
    for dy, n in enumerate(active[1:], start=1):
        # Solve the quadratic for the two x bounds at +dy. The interval at
        # -dy is the reflection of this interval through the ellipse centre.
        mid = dy * slope[:n]
        width = scale[:n] * np.sqrt(np.maximum(height[:n] - dy*dy, 0))
        lo = np.ceil(mid - width).astype(np.intp) + dy * stride
        hi = np.floor(mid + width).astype(np.intp) + dy * stride
        offset = origin[:n]
        total[:n] += sums[offset + hi + 1] - sums[offset + lo]
        total[:n] += sums[offset - lo + 1] - sums[offset - hi]
        count[:n] += 2 * (hi - lo + 1)
    first, second = total & ((1 << bits) - 1), total >> bits
    # The variance numerator is an exact non-negative integer on uint8 inputs.
    result = np.empty((len(order), 2), dtype=np.float32)
    result[order, 0] = first / (count * 255)
    result[order, 1] = np.sqrt(second * count - first * first) / (count * 255)
    return result


def moments(image, pitch, variant, indices=None):
    """Return normalized mean and population std at native or flat sampled positions."""
    if (variant not in VARIANTS or image.ndim != 2 or image.dtype != np.uint8
            or not image.size or not math.isfinite(pitch) or pitch <= 0):
        raise ValueError('Expected a native uint8 field, positive pitch and registered D variant')
    if indices is not None:
        indices = np.asarray(indices)
        if (indices.ndim != 1 or indices.dtype.kind not in 'iu' or np.any(indices < 0)
                or np.any(indices >= image.size)):
            raise ValueError('Invalid native training positions')
        indices = indices.astype(np.intp, copy=False)
    radius = math.floor(LONG_NM / pitch)
    # Neither one padded row nor the entire bounding square can carry across
    # the two integer fields. Check both, including the variance numerator.
    bound = max((2 * radius + 1)**2, max(image.shape) + 2 * radius)
    bits = (bound * 255).bit_length()
    if bound * ((255**2 << bits) + 255) > np.iinfo(np.int64).max:
        raise ValueError('Pixel pitch or field width exceeds the exact accumulator range')
    ab = (LONG_NM / pitch) * (SHORT_NM / pitch)
    swap, span_squared, cross = _shape(image, pitch, variant, indices)
    result = np.empty((len(swap), 2), dtype=np.float32)
    for transpose in (False, True):
        selected = np.flatnonzero(swap == transpose)
        if not len(selected):
            continue
        field = image.T if transpose else image
        prefix = _prefix(field, radius, bits)
        pos = selected if indices is None else indices[selected]
        y, x = np.divmod(pos, image.shape[1])
        if transpose:
            y, x = x, y
        centres = (y + radius) * prefix.shape[1] + x + radius
        # Contiguous row strips bound working memory for transposed fields too.
        if transpose or indices is not None:
            order = np.argsort(centres, kind='stable')
            centres, selected = centres[order], selected[order]
        for start in range(0, len(selected), _BATCH_CENTRES):
            block = slice(start, start + _BATCH_CENTRES)
            ids = selected[block]
            result[ids] = _pool(prefix, centres[block], span_squared[ids], cross[ids], ab, bits)
        del prefix
    if not np.isfinite(result).all():
        raise ValueError('Invalid directional moments')
    return result.reshape(*image.shape, 2) if indices is None else result


def native(image, pitch, variant, indices=None):
    """Retain the first seven W columns byte for byte and replace the last two."""
    outer = moments(image, pitch, variant, indices)
    base = methods._native(image, pitch, 'W-no500')
    if indices is not None:
        base = base.reshape(-1, base.shape[-1])[np.asarray(indices)]
    return np.concatenate((base, outer), axis=-1)


def sample_features(image, pitch, variant, indices, *, tokens=None):
    """Sample either arm at the exact positions supplied by the training role."""
    if indices is None:
        raise ValueError('Explicit training positions required')
    x = native(image, pitch, variant, indices)
    if tokens is None:
        return x
    return np.column_stack((x, encoder.sample_features(tokens, image.shape, indices)))


def predict(image, pitch, variant, fitted, *, tokens=None, stride=encoder.CORE):
    """Signed native logits for a W or W+E head trained with the same variant."""
    method = 'W' if tokens is None else 'W+E'
    if fitted.method != method or (tokens is None and stride != encoder.CORE):
        raise ValueError('The registered parent and grid must match the supplied features')
    x = native(image, pitch, variant)
    if tokens is None:
        rows = x.reshape(-1, x.shape[-1])
        scores = np.empty(len(rows), dtype=np.float32)
        for start in range(0, len(rows), _BATCH_CENTRES):
            block = slice(start, start + _BATCH_CENTRES)
            scores[block] = fitted.head.decision_function(fitted.scaler.transform(rows[block]))
        scores = scores.reshape(image.shape)
    else:
        coeff = fitted.head.coef_[0] / fitted.scaler.scale_
        scores = grid_features.project(tokens, image.shape, coeff[x.shape[-1]:], stride=stride)
        scores += np.einsum('c,yxc->yx', coeff[:x.shape[-1]], x, optimize=False).astype(np.float32)
        scores += np.float32(fitted.head.intercept_[0] - np.dot(coeff, fitted.scaler.mean_))
    if not np.isfinite(scores).all():
        raise ValueError('Nonfinite directional predictions')
    return scores
