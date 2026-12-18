"""Exercise every paired evidence admission rule against its authenticated releases."""
from statistics import mean

import pytest

from interplane import (alignment_design, boundary, budget_study, denominator_study, dependence_study,
                        evidence_cycle, evidence_design as design, evidence_records,
                        field_design, interruption_design, orientation_design, route_design, selector_design)
from nomad_harness.cycle_records import PROGRAMS, checked_result, ordered_programs
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, source


PLANS = [p for p,plan in ordered_programs() if plan['policy'].get('kind')==design.KIND]
OPERATORS = {**design.OPERATORS,interruption_design.BRANCH:interruption_design.OPERATOR,
             alignment_design.BRANCH:alignment_design.OPERATOR,
             budget_study.BRANCH:budget_study.OPERATOR,
             dependence_study.BRANCH:dependence_study.OPERATOR,
             field_design.BRANCH:field_design.OPERATOR,
             denominator_study.BRANCH:denominator_study.OPERATOR,
             orientation_design.BRANCH:orientation_design.OPERATOR,
             route_design.BRANCH:route_design.OPERATOR,
             selector_design.BRANCH:selector_design.OPERATOR}


def controller(folder):
    return evidence_cycle.definition(read(folder/'plan.json'))


def test_predecessor_and_measured_trigger_order():
    order = [p.name for p,_ in ordered_programs()]
    assert {controller(p).specification(p)[1] for p in PLANS}==set(OPERATORS)
    for p in PLANS:
        plan,branch,spec = controller(p).specification(p)
        assert spec['operator']==OPERATORS[branch]
        predecessor = plan['policy']['predecessor']
        assert evidence_cycle.ready(PROGRAMS/predecessor,plan)
        assert order.index(predecessor)<order.index(p.name)
        for name in plan['seeds']:
            path = PUBLIC/name/'design.json'
            if path.exists():
                assert order.index(read(path)['cycle'])<order.index(p.name)
            else:
                # A later stage can await a not-yet-authorized member of a signed two-stage plan.
                supplier = spec['projections']
                stages = read(PROGRAMS/supplier/'plan.json')['policy']['experiments']
                assert name in {v['trial'] for v in stages.values()}
                assert order.index(supplier)<order.index(p.name)
                assert not (p/branch/'screening.json').exists()
        needed = len(GROUPS) if branch==interruption_design.BRANCH else 0
        assert spec['limits']['max_fits']==needed==plan['limits'].get('additional_fits',0)


@pytest.mark.parametrize('folder',PLANS,ids=lambda p:p.name)
def test_reconstruct_condition_from_published_counts(folder):
    owner = controller(folder)
    plan,branch,spec = owner.specification(folder)
    q = owner.question(folder)
    assert q['eligible'] and q['branch']==branch and q['name']==spec['trial']
    assert q['protocol']==source(folder/'protocol.md')
    assert all(evidence_records.statement(q))
    seed = plan['seeds'][0]
    r = read(PUBLIC/seed/'results.json')['results']
    if branch==budget_study.BRANCH:
        assert q['barrier']==digest(r['predictions']) and q['authority']==spec['source_decision']
        assert not r['prediction_met']
        assert all(v['delta']['dice']>0>=v['shared']['dice'] for v in q['facts'].values())
        assert all(set(v['budgets'])==set(MARKED) for v in q['facts'].values())
        return
    if branch==dependence_study.BRANCH:
        assert q['counts']==r['counts']['receipt'] and r['prediction_met']
        assert q['review']==spec['source_review']
        assert all(q['fields'][f][b]==row['unequal'] for f,items in r['counts']['fields'].items()
                   for b,row in items.items())
        return
    if branch==denominator_study.BRANCH:
        assert q['barrier']==digest(r['predictions']) and q['authority']==spec['source_decision']
        assert set(q['support'])==set(MARKED)
        assert all(set(v['regions'])==set(GROUPS) for v in q['grids'].values())
        return
    if branch==field_design.BRANCH:
        assert q['outcome']==digest(r) and q['sources']==plan['seeds'][1:]
        assert q['opposing_pitch'] and all(q['checks'].values())
        for f,row in q['fields'].items():
            for grid in ('original','overlap'):
                old = r['fields'][f]['metrics'][grid+'-late']['whole']
                assert row[grid]['ratio']==old['predicted']/old['painted']
        if all((PUBLIC/t/'results.json').exists() for t in q['sources']):
            cache,bank = field_design.bank(q)
            assert sum(len(x['projections']) for x in bank.values())==len(MARKED)*(len(GROUPS)-1)
            assert set(cache['sources'])==set(q['sources'])
        return
    if branch==alignment_design.BRANCH:
        assert q['outcome']==digest(r) and q['review']==spec['source_review']
        assert q['prior']['late']['hits']<q['prior']['final']['hits']<q['ceiling']
        assert min(q['regional_gain'].values())>0
        assert set(q['offsets'])==set(r['predictions']) and min(q['offsets'].values())>0
        return
    if branch==route_design.BRANCH:
        assert q['outcome']==digest(r) and not r['prediction_met']
        assert q['failed']==r['summary']['failed'] and q['review']==spec['source_review']
        assert min(delta for grid in q['omission_delta_nm'].values() for delta in grid.values())>=0
        return
    if branch==orientation_design.BRANCH:
        assert q['source_trial']==seed and q['outcome']==digest(r)
        assert set(q['by_region'])==set(GROUPS) and len(q['joint_gains'])>len(GROUPS)//2
        assert q['losses']==sorted(set.intersection(
            *[{g for g,v in d['regions'].items() if v['recall']<0} for d in q['against_middle'].values()]))
        assert all(v['omission_nm']>0 and v['delta']['dice']>0 for v in q['against_middle'].values())
        return
    if branch==selector_design.BRANCH:
        assert q['source_trial']==seed and q['outcome']==digest(r)
        assert set(q['prior']['regions'])==set(GROUPS)
        assert q['baseline']['slots']==4*len(MARKED)
        assert q['baseline']['hits']==5 and min(q['baseline']['regions'].values())==0
        assert q['archive']['lock']==read(selector_design.selector_sources.RELEASE)['lock']
        assert min(q['prior']['delta'].values())>0
        return
    if branch==interruption_design.BRANCH:
        assert q['outcome']==digest(r) and q['source_trial']==seed
        assert q['inventory']==plan['seeds'][1]
        proof = checked_result(q['inventory'],q['registration'])
        assert proof['result_digest']==q['result']
        assert q['counts']==proof['results']['distinct_bounded_spans']
        assert q['prior']['source']=='verified' and q['prior']['action']=='investigate'
        for grid in q['counts'][q['target']]['evaluation']:
            assert proof['results']['coverage'][q['target']]['evaluation'][q['target']][grid]['distinct_bounded_spans']>0
            assert all(v[role][grid]>0 for role in ('training','evaluation') for v in q['counts'].values())
        return
    assert q['origin'][seed]['result']==digest(r)
    if branch=='references':
        m,b = ('overlap-'+q[k] for k in ('baseline','alternate'))
        assert set(r['fields'])==set(MARKED)
        targets = []
        for g in GROUPS:
            scores = [row['metrics'] for f,row in r['fields'].items() if MARKED[f]['group']==g]
            def difference(key):
                return mean(x[m]['whole'][key]-x[b]['whole'][key] for x in scores)
            if difference('precision')>0 and difference('recall')<0 and difference('P')<0:
                targets.append(g)
        assert set(q['targets'])==set(targets) and len(targets)>=spec['recurrence']
        _,follow = design.parent(plan['seeds'][1])
        paired = follow['comparisons']['overlap-late']['estimate']
        assert q['alternative']==paired['parent']
        assert q['alternative']['dice']>paired['candidate']['dice']
    else:
        assert q['original_lock']==read(boundary.RELEASE)['lock']
        for name,x in q['draws'].items():
            v = r['draws'][name]['matched']['shuffled']
            assert v['estimate']['delta']['dice']==x['dice']>0 and v['error']['delta']==x['error']>0
        assert q['losses']
        for x in q['losses'].values():
            assert x['image']['error']>x['gradient']['error']
            assert x['image']['intersection']>x['gradient']['intersection']


@pytest.mark.parametrize('folder',PLANS,ids=lambda p:p.name)
def test_registered_decision_and_independent_release(folder):
    owner = controller(folder)
    _,branch,spec = owner.specification(folder)
    path = folder/branch/'registration.json'
    if not path.is_file():
        pytest.skip('No admitted measurement yet in '+folder.name)
    d = owner.authorized(folder)
    reg = read(PUBLIC/d['proposal']/'registration.json')
    assert reg['design']==d and digest(reg)==read(path)['registration']
    assert d['primary']==spec['primary'] and d['primary'] not in d['controls']
    assert source(PUBLIC/d['proposal']/'protocol.md')==reg['protocol']
    release = checked_result(d['proposal'],digest(reg))
    if release is None:
        if (folder/branch/'pre-reveal-stop.json').is_file():
            from interplane import pre_reveal
            report = pre_reveal.replacement(folder/branch)
            assert report['incident']['registration']==digest(reg)
            assert (PUBLIC/report['trial']/'registration.json').is_file()
            return
        pytest.skip('Awaiting the independent measurement for '+folder.name)
    r = release['results']
    packet = evidence_cycle.measurement(branch,r)
    t = dict(id=d['proposal'],effects=[])
    if branch=='references':
        lines = evidence_records.measured_reference(t,reg,r)
        assert len(t['effects'])==len(d['controls'])==len(packet['effect'])
        assert set(r['queries'])==set(MARKED)
    elif branch==selector_design.BRANCH:
        lines = evidence_records.measured_selection(t,reg,r)
        assert not t['effects'] and r['seal']==digest(r['predictions'])
        assert set(packet['fields'])==set(r['samples'])==set(MARKED)
        assert set(packet['scores'])==set(d['arms'])
        assert packet['scores']['w']['hits']==d['baseline']['hits']
    elif branch==interruption_design.BRANCH:
        lines = evidence_records.measured_interruptions(t,reg,r)
        assert len(t['effects'])==len(d['controls'])*len(d['grids'])
        assert set(packet['fits'])==set(GROUPS)
        assert set(packet['selected_per_arm'])==set(MARKED)
        assert r['barrier']==digest(r['predictions'])
    elif branch==orientation_design.BRANCH:
        lines = evidence_records.measured_orientation(t,reg,r)
        assert set(r['fields'])==set(r['features'])==set(MARKED)
        assert len(t['effects'])==len(d['controls'])*len(d['grids'])
        assert r['barrier']==digest(r['predictions'])
        assert packet['prediction_met']==all(r['checks'].values())
        assert all(set(row['controls'])==set(d['controls']) for row in packet['grids'].values())
    elif branch==alignment_design.BRANCH:
        lines = evidence_records.measured_alignment(t,reg,r)
        assert not t['effects'] and set(r['evaluations'])==set(MARKED)
        assert all(packet['checks'].values())==r['prediction_met']
        assert packet['pooled']['slots']==4*len(MARKED)
        assert packet['pooled']['final_hits']==read(PUBLIC/d['source_trial']/'results.json')['results']['summary']['scores']['final']['hits']
    elif branch==field_design.BRANCH:
        lines = evidence_records.measured_centering(t,reg,r)
        assert len(t['effects'])==(len(d['controls'])+1)*len(d['grids'])
        assert packet['prediction_met']==all(r['checks'].values())
        assert r['barrier']==digest(r['predictions'])
        assert set(packet['grids']['overlap']['sentinels'])=={'T38','T46'}
    elif branch==denominator_study.BRANCH:
        lines = evidence_records.measured_denominators(t,reg,r)
        assert len(t['observations']['rows'])==len(GROUPS)*len(d['grids'])
        assert packet['eligible']==r['prediction_met'] and not t['effects']
    elif branch==budget_study.BRANCH:
        lines = evidence_records.measured_allocation(t,reg,r)
        assert packet['prediction_met']==all(packet['checks'].values())==r['prediction_met']
        assert len(t['observations']['rows'])==len(d['controls'])*len(d['grids'])*len(d['settings']['budgets'])
        assert not t['effects']
    elif branch==dependence_study.BRANCH:
        lines = evidence_records.measured_dependence(t,reg,r)
        assert packet['eligible']==r['prediction_met'] and not t['effects']
        assert len(t['observations']['rows'])==len(GROUPS)*len(d['grids'])
    elif branch==route_design.BRANCH:
        lines = evidence_records.measured_opportunity(t,reg,r)
        assert not t['effects'] and packet['eligible']==r['prediction_met']
        assert all(len(x)==len(d['grids']) for x in r['evaluations'].values())
    else:
        lines = evidence_records.measured_boundary(t,reg,r)
        assert packet['total']==reg['inputs']['count'] and r['seal']==digest(r['predictions'])
    assert lines and t['observations']['rows']
    assert (t['status']=='Supported')==(r['prediction_met'] is True)
    report = folder/branch/'interpretation.json'
    if report.is_file():
        assert read(report)['packet']==digest(packet)


def test_failed_fit_review_stays_charged_and_does_not_grant_admission():
    from nomad_harness.cycle import WORK
    from nomad_harness.fusion_cycle import confirm_turn
    folder = PROGRAMS/'route-dependence'
    trial = read(folder/'plan.json')['policy']['experiments'][dependence_study.BRANCH]['trial']
    local = WORK/folder.name
    task = 'admit-'+trial
    if not (local/'turns'/task/'2'/'response.json').exists():
        pytest.skip('Requires the two signed local review packets')
    state = read(local/'state.json')
    leases = state['attempts'][task]
    assert [x['status'] for x in leases]==['rejected','accepted']
    review = read(folder/dependence_study.BRANCH/'assignment.json')
    confirm_turn(state,task,review)
    requests = []
    for lease in leases:
        root = local/'turns'/task/str(lease['attempt'])
        q,answer = read(root/'request.json'),read(root/'response.json')
        requests.append(q)
        assert digest(q)==answer['request']==lease['request']
        assert digest(answer['response'])==answer['response_digest']
        assert answer['usage']==lease['usage']
        if lease['status']=='rejected':
            with pytest.raises(ValueError):
                design.validate(answer['response'])
        else:
            assert review['review']==answer['response']
    first,second = requests
    assert first['schema']==second['schema']
    assert second['instructions'].startswith(first['instructions']+'\n')
    assert second['instructions'].endswith(evidence_cycle.ADMISSION_RULE)
    assert state['used']['turns']==sum(map(len,state['attempts'].values()))


def test_only_unsent_valency_reservation_can_be_resumed():
    from nomad_harness.cycle import WORK
    from nomad_harness import valency
    folder = PROGRAMS/'axis-budget'
    name = read(folder/'plan.json')['policy']['experiments'][budget_study.BRANCH]['trial']
    follow = folder/budget_study.BRANCH/'followup'
    if not (WORK/folder.name/'state.json').exists() or not (follow/'review.json').exists():
        pytest.skip('Requires the attached Valency reservation ledger')
    state = read(WORK/folder.name/'state.json')
    events = state['events']
    idx, = [i for i,e in enumerate(events) if e['event']=='Valency dispatch']
    first,second = read(follow/'queries.json')
    assert valency.unsent_reservation(events[:idx],name,first)==events[idx]['reservation']
    assert valency.unsent_reservation(events[:idx],name,second) is None
    assert state['used']['searches']==2
    for q in (first,second):
        assert valency.unsent_reservation(events,name,q) is None
        assert [e['request'] for e in events if e.get('request')==valency.digest(q)]==[valency.digest(q)]
        assert read(follow/(q['id']+'.json'))['query']==q
