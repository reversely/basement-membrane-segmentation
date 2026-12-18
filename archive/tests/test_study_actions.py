"""Apply the real planning graph to all folds of an archived private benchmark."""
import json
from argparse import Namespace

import pytest

from nomad_harness import study_actions, study_meter, study_policy
from nomad_harness.cli import profile_config
from nomad_harness.study_roles import seal,verify
from test_study_worklist_plan import SEARCH, benchmark


def test_private_proposals_replay_and_release_one_timed_operation(benchmark):
    original,_,evidence,_ = benchmark
    config = study_meter.prepare(profile_config(Namespace(profile='study',data_root=original['data_root'])))
    ledger = study_meter.HOME/study_meter.identity(config)/'timing.json'
    if not ledger.exists():
        pytest.skip('The matching protected role timing ledger is required')
    sample = json.loads(ledger.read_text(encoding='utf-8'))
    key,allocation = study_meter.allocation(config)
    assert key == sample['receipt']
    state = study_actions.initial(SEARCH,'inner01',seal(dict(search=SEARCH,**evidence)))
    proposal,plans,tasks = study_actions.choose(config,state,allocation,sample)
    verify(proposal)
    decision = proposal['decision']
    rejected = {k:v for k,v in decision['actions'].items() if v['state'] in ('invalid','missing_probe_bound')}
    assert not rejected
    assert decision['state']=='reserve'
    study_policy.replay(decision,allocation,proposal['briefs'])
    request = study_actions.admit(proposal,plans)
    assert request['phase']=='adaptive' and request['search']==SEARCH
    assert request['jobs']==[] and request['authorization']['evaluator']=='clock'
    grant, = request['authorization']['batch'].values()
    assert grant['timing'] and grant['fold'] != SEARCH
    assert grant['operation']==next(iter(decision['reservation']['tasks'].values()))['operation']
    assert len({b['family'] for b in proposal['briefs']})>1
    for task in tasks.values():
        verify(task)
    print(SEARCH, 'eligible',decision['ranked'],'first operation', grant)
