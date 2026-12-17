import json
import pytest

from nomad_harness.confirmation import validated_arm, winner
from nomad_harness.data import ROOT


def test_development_winner_from_committed_evidence():
    plans = json.loads((ROOT/'artifacts/reports/inner01/confirmation-evidence.json').read_text())
    entries = [p for name,p in plans.items() if name.endswith('.plan.json')]
    assert len(entries) == 5
    for plan in entries:
        assert winner(plan['means'])==plan['method']
    assert winner({'W':.4,'E':.4})=='W'
    assert winner({'W':.3,'E':.4,'L':.4})=='E'
    with pytest.raises(ValueError):
        winner({'W':.4,'E':float('nan')})


def test_incomplete_comparison_is_not_a_negative_result():
    with pytest.raises(ValueError,match='Incomplete'):
        validated_arm([], 'T01','W')
