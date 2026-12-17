"""Exercise the registered mappings on real clean fields without reading a drawing."""
import json
import os
from pathlib import Path

import numpy as np
import pytest

from nomad_harness.data import GROUPS, MANIFEST, MARKED, ROOT, _read_array
from nomad_harness.intensity_reference import build_reference, transform


@pytest.fixture(scope='module')
def clean():
    root = Path(os.environ.get('NOMAD_DATA_ROOT', ROOT/'.nomad'/'inputs'/'nomad'))
    if not root.is_dir():
        pytest.skip('Requires the audited NOMAD clean field export')
    return {f: _read_array(root, row['image'], tuple(MANIFEST['shape_yx']))
            for f, row in MARKED.items() if row['group'] != 'T40'}


@pytest.mark.parametrize('fold', [group for group in GROUPS if group != 'T40'])
def test_training_only_weighting_and_intensity_maps(clean, fold):
    training = {f: v for f, v in clean.items() if MARKED[f]['group'] != fold}
    ref = build_reference(training, search='T40', fold=fold)
    assert ref == build_reference(dict(reversed(training.items())), search='T40', fold=fold)
    ref = json.loads(json.dumps(ref, allow_nan=False))
    grouped = {}
    for field, pixels in training.items():
        grouped.setdefault(MARKED[field]['group'], []).append(np.bincount(pixels.ravel(), minlength=256)/pixels.size)
    expected = np.mean([np.mean(rows, axis=0) for rows in grouped.values()], axis=0)
    target = np.asarray(ref['counts'])
    np.testing.assert_allclose(target/target.sum(), expected, atol=1e-15, rtol=0)
    for field in sorted(set(clean)-set(training)):
        pixels = clean[field]
        original = pixels.copy()
        occupied, counts = np.unique(pixels, return_counts=True)
        for variant in ('affine', 'histogram'):
            changed, details = transform(pixels, ref, variant)
            assert details == json.loads(json.dumps(details, allow_nan=False))
            assert details['reference_digest'] == ref['digest']
            assert not np.shares_memory(changed, pixels)
            assert changed.dtype == pixels.dtype and changed.shape == pixels.shape
            np.testing.assert_array_equal(pixels, original)
            lut = np.asarray(details['lut'])
            assert (np.diff(lut) >= 0).all()
            np.testing.assert_array_equal(changed, lut[pixels])
            assert len(occupied)-len(np.unique(changed)) == details['merged_levels']
            if variant == 'affine':
                values = (occupied - pixels.mean()) / pixels.std() * ref['std'] + ref['mean']
                np.testing.assert_array_equal(lut[occupied], np.rint(values.clip(0, 255)))
                assert details['clipped_low'] == int(counts[values < 0].sum())
                assert details['clipped_high'] == int(counts[values > 255].sum())
            else:
                # Check both sides of each empirical quantile, including exact ties.
                cdf = np.r_[0, target.cumsum()] * (2*pixels.size)
                mid = (2*counts.cumsum()-counts) * target.sum()
                mapped = lut[occupied]
                assert (cdf[mapped] < mid).all() and (mid <= cdf[mapped+1]).all()
                assert details['clipped_low'] == details['clipped_high'] == 0


def test_rejects_unmatched_fields_and_changed_reference(clean):
    fold = 'T24'
    training = {f: v for f, v in clean.items() if MARKED[f]['group'] != fold}
    with pytest.raises(ValueError, match='training fields'):
        build_reference(clean, search='T40', fold=fold)
    with pytest.raises(ValueError, match='training fields'):
        build_reference(dict(list(training.items())[1:]), search='T40', fold=fold)
    with pytest.raises(ValueError, match='audited clean image'):
        build_reference(dict(training, T11=training['T17']), search='T40', fold=fold)
    ref = build_reference(training, search='T40', fold=fold)
    with pytest.raises(ValueError, match='affine or histogram'):
        transform(clean['T26'], ref, 'local')
    ref['fields'] = sorted(clean)
    with pytest.raises(ValueError, match='Changed intensity reference'):
        transform(clean['T26'], ref, 'affine')
