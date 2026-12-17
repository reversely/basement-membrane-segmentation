import json
from pathlib import Path

from nomad_harness.review_policy import first_stage, review_action


def test_real_loss_and_gain_preserve_suppression_and_different_denominators():
    root = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01'
    intervention = json.loads((root/'grid-interventions.json').read_text())['T28/overlap/results.json']
    records = intervention['fields']['T40']
    changes = {k:r['assessment']['comparisons']['W+E']['review'] for k,r in records.items()}
    assert first_stage(changes.values())['counts']['suppression']==dict(gained=1,lost=1)
    assert first_stage(changes.values())['first'] is None
    loss = first_stage([changes['T46']])
    assert loss['targets']==2 and review_action(loss['first'])=='V'
    assert first_stage([changes['T44']])['targets']==4
