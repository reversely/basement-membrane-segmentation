"""Training-only gray-level reference and two matched frozen-encoder input maps."""
import hashlib
import json
import math

import numpy as np

from .data import GROUPS, MANIFEST, MARKED


LEVELS = np.arange(np.iinfo(np.uint8).max + 1, dtype=np.float64)
VARIANTS = ('affine', 'histogram')


def _digest(record):
    packed = json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(packed.encode('utf-8')).hexdigest()


def _histogram(image):
    if (not isinstance(image, np.ndarray) or image.dtype != np.uint8
            or image.shape != tuple(MANIFEST['shape_yx'])):
        raise ValueError('Expected a native uint8 grayscale field')
    counts = np.bincount(image.ravel(), minlength=len(LEVELS)).astype(np.int64, copy=False)
    if np.count_nonzero(counts) < 2:
        raise ValueError('Cannot align a constant field')
    return counts


def _moments(counts):
    total = int(counts.sum())
    mean = float(np.dot(counts, LEVELS) / total)
    std = math.sqrt(float(np.dot(counts, (LEVELS - mean) ** 2) / total))
    return mean, std


def _partition(search, fold):
    if search not in GROUPS or fold not in GROUPS or search == fold:
        raise ValueError('Expected separate sealed and validation regions')
    return {g: sorted(f for f, row in MARKED.items() if row['group'] == g)
            for g in GROUPS if g not in (search, fold)}


def build_reference(training: dict[str, np.ndarray], *, search: str, fold: str):
    """Average fields within regions, then regions equally. Accept clean training pixels only."""
    groups = _partition(search, fold)
    fields = sorted(f for group in groups.values() for f in group)
    if sorted(training) != fields:
        raise ValueError('Expected exactly the development training fields')
    # All images have the same size. Integer weights keep the CDF exact on tied levels.
    common = math.lcm(*(len(group) for group in groups.values()))
    counts = np.zeros(len(LEVELS), dtype=np.int64)
    inputs = {}
    for group in groups.values():
        for field in group:
            image = training[field]
            histogram = _histogram(image)
            digest = hashlib.sha256(np.ascontiguousarray(image)).hexdigest()
            if digest != MARKED[field]['image']['sha256_uint8_c_order']:
                raise ValueError('Expected the audited clean image for ' + field)
            inputs[field] = digest
            counts += histogram * (common // len(group))
    mean, std = _moments(counts)
    record = dict(search=search, fold=fold, fields=fields, image_digests=inputs,
                  counts=counts.tolist(), mean=mean, std=std)
    return dict(record, digest=_digest(record))


def _target(reference):
    record = dict(reference)
    if record.pop('digest', None) != _digest(record):
        raise ValueError('Changed intensity reference')
    groups = _partition(record['search'], record['fold'])
    fields = sorted(f for group in groups.values() for f in group)
    expected = {f: MARKED[f]['image']['sha256_uint8_c_order'] for f in fields}
    common = math.lcm(*(len(group) for group in groups.values()))
    mass = common * len(groups) * math.prod(MANIFEST['shape_yx'])
    counts = np.asarray(record['counts'])
    if (record['fields'] != fields or record['image_digests'] != expected
            or counts.shape != LEVELS.shape or counts.dtype.kind not in 'iu'
            or np.any(counts < 0) or np.any(counts > mass)
            or int(counts.sum()) != mass or np.count_nonzero(counts) < 2
            or _moments(counts) != (record['mean'], record['std'])):
        raise ValueError('Invalid training reference')
    return counts.astype(np.int64, copy=False)


def _distance(counts, target):
    """Wasserstein distance on the 8-bit gray axis, in gray levels."""
    return float(np.abs(counts.cumsum()/counts.sum() - target.cumsum()/target.sum()).sum())


def transform(image: np.ndarray, reference: dict, variant: str):
    """Return a new image and JSON-safe diagnostics. The native and measurement pixels stay intact."""
    target = _target(reference)
    source = _histogram(image)
    mean, std = _moments(source)
    if variant == 'affine':
        values = (LEVELS - mean) * (reference['std'] / std) + reference['mean']
    elif variant == 'histogram':
        # Map the midpoint of each input mass to the lowest target level at its quantile.
        # Cross-products avoid quantile drift at exact CDF boundaries.
        denominator = 2 * image.size
        if int(target.sum()) * denominator > np.iinfo(np.int64).max:
            raise ValueError('Reference exceeds exact CDF arithmetic range')
        numerator = 2 * source.cumsum() - source
        values = np.searchsorted(target.cumsum() * denominator, numerator * target.sum(), side='left')
    else:
        raise ValueError('Use affine or histogram for encoder alignment')
    lut = np.rint(np.clip(values, LEVELS[0], LEVELS[-1])).astype(np.uint8)
    occupied = source > 0
    multiplicity = np.bincount(lut[occupied], minlength=len(LEVELS))
    output = np.zeros_like(source)
    np.add.at(output, lut, source)
    out_mean, out_std = _moments(output)
    if not out_std:
        raise ValueError('Intensity mapping destroyed all variation')
    diagnostics = dict(
        variant=variant, reference_digest=reference['digest'], lut=lut.tolist(),
        pixels=image.size, source_levels=int(occupied.sum()), output_levels=int(np.count_nonzero(output)),
        merged_levels=int(occupied.sum() - np.count_nonzero(output)),
        collided_pixels=int(source[multiplicity[lut] > 1].sum()),
        clipped_low=int(source[values < LEVELS[0]].sum()),
        clipped_high=int(source[values > LEVELS[-1]].sum()),
        source_mean=mean, source_std=std, output_mean=out_mean, output_std=out_std,
        source_distance=_distance(source, target), output_distance=_distance(output, target))
    return lut[image], diagnostics
