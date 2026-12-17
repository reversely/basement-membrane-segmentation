import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness.operator_build import physical_brief, builtin
from nomad_harness.research import AgentSession, ResearchStore, digest
from nomad_harness.role_dispatch import checkpoint, finish, lease
from nomad_harness.role_numeric import array, training_fields


def eligible_job(tmp_path):
    archive = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01/losses-evidence.json'
    evidence = json.loads(archive.read_text())['T01/results.json']['evidence']['W vs L']
    names = {group:'split-'+str(i) for i,group in enumerate(evidence['regions'])}
    released = {names[f]:evidence['regions'][f]['rank_fraction'] for f in evidence['recurring']['B']}
    store = ResearchStore(tmp_path/'research.sqlite')
    reservation = dict(fits=8,cpu_seconds=3600,wall_seconds=3600,storage_bytes=10**9,agent_tokens=0)
    store.add_search('scope',reservation)
    store.publish_evidence('initial','scope',dict(rank_loss=released))
    brief = physical_brief(names.values(),'initial')
    store.add_brief('control','scope',brief,reservation)
    revision = builtin(AgentSession(store,'scope'),'scope',reservation)
    store.accept(revision,dict(passed=True,revision=revision))
    return store,brief


def test_control_is_distinct_from_parent_and_candidate_and_signed(tmp_path):
    store,brief = eligible_job(tmp_path)
    local = store.fit_source('control/B-local/split-0')
    other = store.fit_source('control/B-global/split-0')
    assert len({digest(other),digest(local),brief['parent_hash']})==3
    assert local['support.py']==other['support.py']==brief['parent_files']['support.py']
    brief['contract']['control']['operator'] = brief['contract']['operator']
    store.db.execute('UPDATE briefs SET payload=?',(json.dumps(brief),))
    with pytest.raises(ValueError,match='revision'):
        store.fit_source('control/B-global/split-0')
    store.close()


def test_worker_cannot_commit_before_all_outputs_or_after_new_lease(tmp_path):
    store,_ = eligible_job(tmp_path)
    job = 'control/B-local/split-0'
    token = lease(store,'scope',job,2)
    record = dict(cpu_seconds=0,seconds=0)
    checkpoint(store,'scope',job,token,'fit',record)
    with pytest.raises(ValueError,match='Incomplete'):
        finish(store,'scope',job,token,['fit','prediction'],2)
    next_token = lease(store,'scope',job,2)
    with pytest.raises(PermissionError):
        checkpoint(store,'scope',job,token,'prediction',record)
    checkpoint(store,'scope',job,next_token,'prediction',record)
    finish(store,'scope',job,next_token,['fit','prediction'],2)
    with pytest.raises(PermissionError):
        finish(store,'scope',job,next_token,['fit','prediction'],2)
    assert [r[0] for r in store.db.execute('SELECT outcome FROM fit_attempts ORDER BY attempt')]==[
        'interrupted','committed']
    store.close()


def test_numeric_schema_rejects_trailing_bytes_and_mismatched_members(tmp_path):
    archive = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01/inner-receipts.json'
    receipt = next(iter(json.loads(archive.read_text()).values()))
    target = tmp_path/'threshold.npy'
    np.save(target,receipt['threshold'],allow_pickle=False)
    assert array(target,(),np.float64).item()==receipt['threshold']
    with pytest.raises(ValueError):
        array(target,(1,),np.float64)
    with target.open('ab') as output:
        output.write(b'extra')
    with pytest.raises(ValueError):
        array(target,(),np.float64)
    with pytest.raises(ValueError):
        training_fields('T01','T01')


def test_decision_on_accepted_methods_requires_all_four_regions():
    from nomad_harness.operator_probe import decision
    path = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01'
    original = json.loads((path/'assessment-evidence.json').read_text())['T01/B-local/results.json']
    edit = json.loads((path/'contrast-evidence.json').read_text())['T01/W/results.json']
    arms = edit['plan']['methods']
    paired = {fold:{f:{m:item['methods'][m] for m in arms} for f,item in rows.items()}
              for fold,rows in edit['fields'].items()}
    observed = dict(records={fold:arms for fold in paired},fields=original['fields'],
                    summary=dict(effects=original['summary']))
    result = decision(paired,observed)
    expected = edit['evidence']['B-local vs B-global']['mean']
    for k in ('F_retention','R_retention'):
        assert result['mean'][k]==expected[k]
    assert not result['subsequent']['W']['D/decision']['refit']
    del paired['T24']
    with pytest.raises(ValueError,match='Unmatched'):
        decision(paired,observed)
