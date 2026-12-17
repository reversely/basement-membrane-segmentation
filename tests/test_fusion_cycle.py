"""Rebuild development evidence from published studies without scheduling work."""
from statistics import mean

import pytest

from nomad_harness import fusion_cycle as cycle, fusion_design as design
from nomad_harness.cycle import PLANS, WORK
from nomad_harness.data import MARKED
from nomad_harness.trial_control import PUBLIC, digest, read


ROOT = PLANS/'model-investigations'
PARENT = 'encoder-depth-repeat'


def test_real_paired_scores_support_a_question_without_promoting_the_original_gate():
    spec,identity = design.rules(ROOT)
    folder = ROOT/'refinements'/PARENT
    decision = read(folder/'decision.json')
    screening = design.question(ROOT,PARENT)
    assert screening['decision']==digest(decision) and screening['policy']==identity
    assert not decision['eligible'] and screening['eligible']
    assert screening['fits']==spec['max_fits']==16
    assert {r['draw'] for r in screening['draws']}=={0,read(ROOT/'plan.json')['policy']['second_draw']}
    for row in screening['draws']:
        v = read(PUBLIC/row['trial']/'results.json')['results']
        single = read(PUBLIC/row['source_trial']/'results.json')['results']
        groups = read(PUBLIC/row['trial']/'registration.json')['inputs']
        assert len(groups)==4 and 'T28' not in groups
        assert set(row['fields'])=={f for f in MARKED if MARKED[f]['group'] in groups}
        assert set(row['changes'])==set(spec['admit']['native'])
        for policy,key in [('native','changes'),('matched','matched')]:
            def dice(f,arm):
                source = single if arm=='late' else v
                field = source['fields'][f]
                counts = field['matched'][arm] if policy=='matched' else field['metrics'][arm]['whole']
                return 2*counts['intersection']/(counts['painted']+counts['predicted'])
            for arm in row[key]:
                delta = {g:mean(dice(f,'adjacent') for f in x['receipt']['fields'])-
                           mean(dice(f,arm) for f in x['receipt']['fields']) for g,x in groups.items()}
                actual = row[key][arm]
                assert {g:r['dice'] for g,r in actual['regions'].items()}==delta
                assert actual['delta']['dice']==pytest.approx(mean(delta.values()),abs=1e-15)
                if arm in spec['admit'][policy]:
                    assert actual['delta']['dice']>0
        assert row['changes']['middle']['wins']==2
        assert v['gains']['shuffled']<0


def test_prior_search_and_prior_decision_cannot_authorize_new_jobs():
    folder = ROOT/'refinements'/PARENT
    first = read(folder/'jobs.json')
    original = read(folder/'interpretation.json')
    review = read(folder/'followup'/'review.json')
    assert review['interpretation']==digest(original)
    assert review['response_digest']==digest(review['review'])
    assert review['review']['action']=='propose'
    limit = read(ROOT/'refinements.json')['review']['hits_per_search']
    ids = design.search_receipts(folder/'followup',original,review,limit)
    rows = review['review']['screening']
    assert {r['id'] for r in rows}==set(ids) and len(rows)==len(ids)
    assert set(review['review']['sources'])<={r['id'] for r in rows if r['status']=='included'}
    with pytest.raises(ValueError,match='assignment'):
        cycle.verdict(first,{name:read(PUBLIC/name/'results.json') for name in first['order']})


def test_signed_turn_is_bound_to_the_investigation_that_requested_it():
    path = WORK/ROOT.name/'state.json'
    if not path.is_file():
        pytest.skip('Private controller leases unavailable')
    state = read(path)['refinements']
    folder = ROOT/'refinements'/PARENT
    interpretation = read(folder/'interpretation.json')
    review = read(folder/'followup'/'review.json')
    cycle.confirm_turn(state,'interpret-'+PARENT,interpretation)
    cycle.confirm_turn(state,'research-'+PARENT,review)
    with pytest.raises(ValueError,match='lease'):
        cycle.confirm_turn(state,'interpret-'+PARENT,review)


def test_replay_published_control_investigations_when_available():
    paths = list((ROOT/design.LANE).glob('*/review.json'))
    if not paths:
        pytest.skip('No investigator control screening has been published')
    for path in paths:
        folder = path.parent
        parent = folder.name
        q,review = design.authority(ROOT,parent)
        assert q['eligible'] and len(review['searches'])==2
        if review['review']['action']=='defer':
            assert not (folder/'jobs.json').exists()
            continue
        if not (folder/'jobs.json').exists():
            continue
        jobs = read(folder/'jobs.json')
        plans = cycle.registrations(ROOT,parent,jobs)
        assert sum(r['design']['limits']['max_fits'] for r in plans.values())==q['fits']
        values = cycle.released(ROOT,parent,jobs)
        if not (folder/'decision.json').exists():
            continue
        decision = read(folder/'decision.json')
        assert decision==dict(cycle.verdict(jobs,values),completed=decision['completed'])
        assert decision['eligible']==(decision['mask_eligible'] and decision['mechanism'])
        if (folder/'report.json').exists():
            packet = cycle.evidence(q,values,decision)
            report = read(folder/'report.json')
            assert report['decision']==digest(decision) and report['packet']==digest(packet)
            assert report['response_digest']==digest(report['review'])
            assert report['evidence']==cycle.citations(report['review'],packet)
