import json
from pathlib import Path

from nomad_harness.losses import decide, summarize


def observation(rank, displaced, recovered=0, recall=-.01):
    return dict(dice=.01,precision=.05,recall=recall,
                areas={'0.02':{'low':dict(rank=rank,displaced=displaced,recovered=recovered)}})


def test_recall_mechanism_uses_field_fractions_and_excludes_empty_strata():
    fields = {'left':observation(1,0),'right':observation(0,10),'empty':observation(0,0)}
    assert decide(fields)['actions']==['B','D']
    assert decide({'one':observation(9,1)})['actions']==['B']
    assert decide({'one':observation(1,8)})['actions']==['D']


def test_threshold_sensitivity_and_absent_recall_loss_do_not_release_fits():
    assert decide({'one':observation(0,0,recovered=3)})['actions']==[]
    assert decide({'one':observation(9,1,recall=0)})['actions']==[]


def test_archived_evidence_reconstructs_recurring_regions_independent_of_order():
    path=Path(__file__).resolve().parents[1]/'artifacts/reports/inner01/losses-evidence.json'
    reports=json.loads(path.read_text())
    for report in reports.values():
        rebuilt=summarize(dict(reversed(list(report['fields'].items()))))
        assert rebuilt==report['evidence']
        for pair, findings in rebuilt.items():
            for family, folds in findings['recurring'].items():
                assert report['search'] not in folds
                assert len(set(folds))>=2
                assert all(family in findings['regions'][fold]['actions'] for fold in folds)
