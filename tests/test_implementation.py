"""Replay genuine scored proposals, submitted code, and training jobs without importing agent code."""
from copy import deepcopy
import json

import pytest

from nomad_harness import fixed_coding, implementation_design as policy, loss_trial, role_dispatch
from nomad_harness.cycle import PLANS, WORK
from nomad_harness.research import AgentSession, revision_digest
from nomad_harness.research_map import research
from nomad_harness.trial_control import PUBLIC, digest, read


def identities(name):
    return sorted(PLANS.glob('*/implementations/*/'+name+'.json'))


def test_deployed_objectives_report_both_omission_denominators():
    from statistics import mean
    from nomad_harness.data import GROUPS, MARKED
    data = research()
    for area in data['areas']:
        for t in area['threads']:
            d = t.get('registration',{}).get('design',{})
            if d.get('operator')!='fixed-loss' or 'outcome' not in t:
                continue
            r = t['outcome']['results']
            difference = {f:v['extra'][r['candidate']]-v['extra'][r['control']] for f,v in r['fields'].items()}
            assert t['omissions']['field_mean']==mean(difference.values())
            assert t['omissions']['region_mean']==mean(
                mean(v for f,v in difference.items() if MARKED[f]['group']==g) for g in GROUPS)


def test_real_scoped_checkpoints_reproduce_reference_layout_and_bytes():
    import hashlib
    import io
    import numpy as np
    from nomad_harness import head_models, loss_transport, matrix_trial
    from nomad_harness.trial_control import PRIVATE
    checked = 0
    for path in identities('transport'):
        recovery = read(path)
        trial = recovery['prior']['name']
        d = read(PUBLIC/trial/'design.json')
        if d['factor']!='head' or not (PRIVATE/trial/'ledger.sqlite').is_file():
            continue
        old = matrix_trial.committed(d['source_trial'],{'fit'})
        proof,fits = loss_transport.inspect(trial,read(PUBLIC/trial/'registration.json'))
        assert len(proof['failed'])==d['limits']['max_attempts']
        assert proof==read(PUBLIC/recovery['name']/'transport.json')
        for (g,a),(directory,r) in fits.items():
            target,ref = old['fit',g,r['variant']]
            template = head_models.load(target/'state.npz')
            wire = head_models.load(directory/'state.npz')
            decoded = loss_transport.decode(wire,template)
            assert all(x.tobytes()==wire[k].tobytes() and x.strides==template[k].strides
                       for k,x in decoded.items())
            data = io.BytesIO()
            np.savez_compressed(data,**decoded)
            assert (hashlib.sha256(data.getvalue()).hexdigest()==ref['fitted_state_hash'])==(a==d['control'])
            checked += 1
    if not checked:
        pytest.skip('Requires the original isolated neural fits and blocked control')


@pytest.mark.parametrize('path',identities('screening'),ids=lambda p:p.parent.name)
def test_operator_eligibility_needs_a_retained_specific_proposal(path):
    folder = path.parent
    root = folder.parent.parent
    q = read(path)['question']
    assert q==policy.question(root,folder.name)
    assert q['eligible']==bool(q['available'])
    if not q['eligible']:
        assert not (folder/'submission.json').exists()
        assert not (PUBLIC/('loss-'+folder.name)/'registration.json').exists()
        return
    item = read(folder/'assignment.json')
    v = item['decision']
    policy.validate_choice(q,v)
    with pytest.raises(ValueError,match='Missing source'):
        policy.validate_choice(q,dict(v,citations=[]))
    if v['operator']!='defer':
        with pytest.raises(ValueError,match='matching objective'):
            policy.validate_choice(q,dict(v,equivalence='different'))


@pytest.mark.parametrize('path',identities('validation'),ids=lambda p:p.parent.name)
def test_submitted_revision_and_gradient_checks_are_bound(path, registered_tensor_runtime):
    folder = path.parent
    root = folder.parent.parent
    assignment,submission = (read(folder/(k+'.json')) for k in ('assignment','submission'))
    validation = read(path)
    design = policy.design(root,assignment,validation)
    brief,budget,obs = fixed_coding.brief(root,assignment)
    key = fixed_coding.scope(assignment)
    assert submission['revision']==revision_digest(key+'-objective',brief,submission['patch'],submission['tests'])
    assert len(brief['splits'])*len(brief['arms'])==budget['fits']==design['limits']['max_fits']
    assert validation['processes']['tests']['passed']>=1
    assert submission['evidence']==[digest(obs)]
    for role in ('penalty','unchanged'):
        checks = validation['processes'][role]['checks']
        assert len(checks)==6 and any(not sum(c['lengths']) for c in checks)
        assert all(c['absolute_error']<1e-10 and c['gradient_error']<1e-10 for c in checks)
    with pytest.raises(ValueError,match='independent validation'):
        policy.design(root,assignment,dict(validation,passed=False))
    changed = deepcopy(assignment)
    changed['question']['trigger'] = ''
    with pytest.raises(ValueError,match='Changed authorization'):
        policy.design(root,changed,validation)
    if (folder/'job.json').exists():
        name = design['proposal']
        registration = read(PUBLIC/name/'registration.json')
        assert registration['design']==design
        with registered_tensor_runtime(registration):
            assert registration==loss_trial.setup(name)[0]
        topics = {t['id']:t for a in research()['areas'] for t in a['threads']}
        assert set(topics[name]['related'])>={folder.name,design['diagnostic']}
        assert topics[name]['entries']
        if not (PUBLIC/name/'results.json').exists():
            assert 'outcome' not in topics[name]


@pytest.mark.parametrize('path',identities('validation'),ids=lambda p:p.parent.name)
def test_real_scoped_store_matches_every_job_and_control(path):
    folder = path.parent
    root = folder.parent.parent
    item = read(folder/'assignment.json')
    scope = fixed_coding.scope(item)
    location = WORK/root.name/'implementation'/scope/'research.sqlite'
    if not location.exists():
        pytest.skip('Requires the private research database from this implementation')
    submission = read(folder/'submission.json')
    with fixed_coding.store_for(root,item) as (store,key):
        evidence = store.db.execute('SELECT * FROM evidence WHERE search=?',(key,)).fetchone()
        assert evidence['visibility']=='fixed'
        assert AgentSession(store,key).inspect(evidence['id'])['evidence']==json.loads(evidence['payload'])
        with pytest.raises(PermissionError):
            AgentSession(store,item['question']['parent']).inspect(evidence['id'])
        jobs = store.db.execute('SELECT * FROM fit_jobs').fetchall()
        assert len(jobs)==item['question']['fits']
        for j in jobs:
            patch = store.fit_source(j['id'])
            assert patch==(submission['patch'] if j['arm']=='penalty' else {'penalty.py':fixed_coding.PARENT})
            if j['state']=='committed':
                order = role_dispatch.read_parts(store,j['id'])['model']
                assert order['source']==digest(patch) and order['revision']==submission['revision']
