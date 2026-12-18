"""Replay only a genuine published, fully scored route preference panel."""
import pytest

from interplane import evidence_design, preference_assessment
from nomad_harness.trial_control import PUBLIC


def test_released_preference_replays_common_support_and_both_grid_decisions():
    trial = 'curved-route-preference'
    if not (PUBLIC/trial/'results.json').is_file():
        pytest.skip('Route preference has no published result')
    _, result = evidence_design.parent(trial)
    if not result['evaluations'] and not result['forecast']['eligible']:
        pytest.skip('Training reservation did not pass')
    replay = preference_assessment.summarize(result['evaluations'], result['specific'])
    assert replay == {k: result[k] for k in replay}
    assert preference_assessment.evidence(result) == preference_assessment.evidence(replay['summary'])
    for panel in replay['summary']['grids'].values():
        totals = panel['totals']
        assert totals['common'] + totals['abstained'] == totals['unequal']
        assert totals['common'] == sum(r['totals']['common'] for r in panel['regions'].values())
        if panel['preference'] is not None:
            assert len(panel['preference']['repetitions']) == 100
            for arm in ('native', 'contrast', 'shuffled'):
                rates = [r['preference'][arm] for r in panel['regions'].values()]
                assert panel['preference'][arm] == pytest.approx(sum(rates)/len(rates))
