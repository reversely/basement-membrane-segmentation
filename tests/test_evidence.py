import numpy as np
import pytest

from nomad_harness.evidence import area_cutoff, selection_weights, reference, evaluate, profile_evidence


def test_equal_area_exact_ties_and_constant():
    for score in (np.ones((40, 40)), np.arange(1600).reshape(40, 40)//7):
        for q in (.01, .02, .04):
            cutoff, tie = area_cutoff(score, q)
            assert selection_weights(score, cutoff, tie).sum() == pytest.approx(q*score.size, abs=1e-5)


def test_constant_routes_recovery_and_strict_inclusive_profiles():
    image = np.tile(np.arange(120, dtype=np.uint8)[:, None], (1, 120))
    truth = np.zeros_like(image, dtype=bool)
    truth[50:53, 10:110] = True
    ref = reference(image, truth, 10)
    result = evaluate(np.ones(image.shape), truth, ref, 2.)
    assert result['areas']['0.02']['R'] == pytest.approx(.02)
    assert result['routes']['500:0']['P'] == .5
    assert result['areas']['0.02']['profiles']['summary']['all']['reach'] == 0
    assert result['profile_inclusive']['summary']['all']['reach'] == 1
    assert result['binary_continuity']['empty_mask']
    assert result['binary_continuity']['distance_median_nm'] is None


def test_placement_change_preserves_search_reach_and_bias_identity():
    image = np.tile(np.arange(120, dtype=np.uint8)[:, None], (1, 120))
    truth = np.zeros_like(image, dtype=bool)
    truth[50:53, 10:110] = True
    ref = reference(image, truth, 10)
    y, _ = np.indices(image.shape)
    search = -(y-51.)**2
    original = profile_evidence(search, search, ref, -110)
    shifted = profile_evidence(search, -(y-55.)**2, ref, -110)
    assert [r['reached'] for r in original['records']] == [r['reached'] for r in shifted['records']]
    assert shifted['summary']['all']['median_displacement_nm'] > original['summary']['all']['median_displacement_nm']
    for summary in shifted['summary'].values():
        if summary['reached']:
            assert summary['selection_bias'] + summary['placement_bias'] == pytest.approx(summary['total_bias'])
