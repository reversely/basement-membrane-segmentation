"""Use only public counts before the signed equal-area experiment is released."""
import pytest

from interplane import axis_budget, evidence_design
from nomad_harness.trial_control import PUBLIC


def test_locked_acquired_areas_are_nondegenerate_on_both_grids():
    _, parent = evidence_design.parent('five-axis-exchange')
    for row in parent['fields'].values():
        for grid in axis_budget.GRIDS:
            n = row['metrics'][grid+'-acquired']['whole']['predicted']
            sizes = axis_budget.budgets(n)
            assert sizes == {b: round(n*float(b)) for b in axis_budget.BUDGETS}


def test_released_ranking_replays_and_preserves_acquired_observations():
    name = 'five-axis-budget'
    if not (PUBLIC/name/'results.json').exists():
        pytest.skip('Requires the released matched-area comparison')
    _, parent = evidence_design.parent('five-axis-exchange')
    _, result = evidence_design.parent(name)
    replay = axis_budget.summarize(result['evaluations'])
    assert replay == {k: result[k] for k in replay}
    for field, rows in result['evaluations'].items():
        old = parent['fields'][field]
        for grid, row in rows.items():
            label = grid+'-acquired'
            acquired = row['budgets']['1.0']['arms']['acquired']
            assert acquired['omission_nm'] == old['extra'][label]
            assert all(old['metrics'][label]['whole'][k] == v for k, v in acquired['whole'].items())
