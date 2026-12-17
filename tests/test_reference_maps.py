"""Use only released TEM scores and real reference projections for map arithmetic."""
from itertools import combinations

import numpy as np
import pytest
from scipy.stats import rankdata

from interplane import reference_maps, reference_projection
from nomad_harness.data import MARKED
from test_frontier_models import _product, _release
from test_reference_projection import material, SHAPE, STRIDE


@pytest.fixture(scope='module')
def released():
    return _release('centerline-joint-t28-0')


@pytest.fixture(scope='module')
def scores(released, material):
    reg, result = released
    field = 'T05'
    held = MARKED[field]['group']
    primary = reg['design']['primary']
    parents = []
    for arm in (primary, primary.replace('-examples-', '-')):
        path, prediction = _product(reg, 'predict', held, arm+'-'+field, 'overlap.npy')
        assert prediction['fitted_state_hash'] == result['fits'][held][arm]['fitted_state_hash']
        parents.append(np.load(path, mmap_mode='r', allow_pickle=False))
    _, banks, groups, tokens = material
    assert set(banks) <= set(reference_maps.exclusion(reg['inputs'], held, field, False))
    nearest, mean = reference_projection.project(tokens, SHAPE, STRIDE, banks, groups)
    nearest.flags.writeable = mean.flags.writeable = False
    return parents[0], parents[1], nearest, mean


def test_six_native_maps_have_exact_empirical_weights_and_independent_storage(scores):
    outputs = reference_maps.maps(*scores)
    assert set(outputs) == {'local', 'mean', 'shift', 'paired', 'rank', 'nearest'}
    for array in outputs.values():
        assert array.shape == SHAPE and array.dtype == np.float32 and np.isfinite(array).all()
        assert not any(np.shares_memory(array, source) for source in scores)
    assert not any(np.shares_memory(a, b) for a, b in combinations(outputs.values(), 2))
    np.testing.assert_array_equal(outputs['nearest'], scores[2])

    def empirical(values, y, x):
        v = values[y, x]
        return (np.count_nonzero(values < v) + .5*np.count_nonzero(values == v))/values.size

    h, w = SHAPE
    for y, x in ((0, 0), (h//2, w//2), (h-1, w-1)):
        m, b, n, g = (empirical(a, y, x) for a in scores)
        shifted = empirical(scores[2], (y+h//2) % h, (x+w//2) % w)
        for key, value in dict(local=(m+n)/2, mean=(m+g)/2, shift=(m+shifted)/2,
                               paired=(m+b)/2, rank=m).items():
            assert outputs[key][y, x] == np.float32(value)


def test_actual_tied_logits_match_average_ranks_before_rounding(scores):
    # Include a strided native region to check C-order placement on a view.
    values = scores[0][::2, ::2]
    ranks = rankdata(values, method='average')
    assert np.any(ranks != np.floor(ranks))
    expected = ((ranks-.5)/values.size).reshape(values.shape)
    actual = reference_maps._midrank(values)
    assert actual.dtype == np.float64
    np.testing.assert_array_equal(actual, expected)
    with pytest.raises(ValueError, match='even dimensions'):
        reference_maps.maps(*(a[:-1] for a in scores))
    with pytest.raises(ValueError, match='equally sized'):
        reference_maps.maps(*scores[:3], scores[3][::2])


def test_every_registered_query_excludes_both_acquisition_groups(released):
    reg, _ = released
    folds = reg['inputs']
    for held, fp in folds.items():
        for field, row in MARKED.items():
            training = field in fp['train']
            expected = tuple(sorted(set(fp['train']) - set(folds[row['group']]['test'])))
            assert reference_maps.exclusion(folds, held, field, training) == expected
            with pytest.raises(ValueError, match='role'):
                reference_maps.exclusion(folds, held, field, not training)
    first, second = sorted(folds)[:2]
    query = folds[first]['test'][0]
    misplaced = dict(folds)
    misplaced[first] = folds[second]
    with pytest.raises(ValueError, match='partition'):
        reference_maps.exclusion(misplaced, first, query, False)
