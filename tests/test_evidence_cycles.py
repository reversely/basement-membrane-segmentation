"""Exercise the two admission rules on the authenticated releases, including CI."""
from statistics import mean

import pytest

from interplane import boundary, evidence_cycle, evidence_design as design, evidence_records
from nomad_harness.cycle_records import PROGRAMS, checked_result, ordered_programs
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, source


PLANS = [p for p,plan in ordered_programs() if plan['policy'].get('kind')==design.KIND]


def test_predecessor_and_measured_trigger_order():
    order = [p.name for p,_ in ordered_programs()]
    assert {design.specification(p)[1] for p in PLANS} >= set(design.OPERATORS)
    for p in PLANS:
        plan,branch,spec = design.specification(p)
        predecessor = plan['policy']['predecessor']
        assert evidence_cycle.ready(PROGRAMS/predecessor,plan)
        assert order.index(predecessor)<order.index(p.name)
        for name in plan['seeds']:
            trial = read(PUBLIC/name/'design.json')
            assert order.index(trial['cycle'])<order.index(p.name)
        assert spec['limits']['max_fits']==0


@pytest.mark.parametrize('folder',PLANS,ids=lambda p:p.name)
def test_reconstruct_condition_from_published_counts(folder):
    plan,branch,spec = design.specification(folder)
    q = design.question(folder)
    assert q['eligible'] and q['branch']==branch and q['name']==spec['trial']
    assert q['protocol']==source(folder/'protocol.md')
    assert all(evidence_records.statement(q))
    seed = plan['seeds'][0]
    r = read(PUBLIC/seed/'results.json')['results']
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
    _,branch,spec = design.specification(folder)
    path = folder/branch/'registration.json'
    if not path.is_file():
        pytest.skip('No admitted measurement yet in '+folder.name)
    d = design.authorized(folder)
    reg = read(PUBLIC/d['proposal']/'registration.json')
    assert reg['design']==d and digest(reg)==read(path)['registration']
    assert d['primary']==spec['primary'] and d['primary'] not in d['controls']
    assert source(PUBLIC/d['proposal']/'protocol.md')==reg['protocol']
    release = checked_result(d['proposal'],digest(reg))
    if release is None:
        pytest.skip('Awaiting the independent measurement for '+folder.name)
    r = release['results']
    packet = evidence_cycle.measurement(branch,r)
    t = dict(id=d['proposal'],effects=[])
    if branch=='references':
        lines = evidence_records.measured_reference(t,reg,r)
        assert len(t['effects'])==len(d['controls'])==len(packet['effect'])
        assert set(r['queries'])==set(MARKED)
    else:
        lines = evidence_records.measured_boundary(t,reg,r)
        assert packet['total']==reg['inputs']['count'] and r['seal']==digest(r['predictions'])
    assert lines and t['observations']['rows']
    assert (t['status']=='Supported')==(r['prediction_met'] is True)
    report = folder/branch/'interpretation.json'
    if report.is_file():
        assert read(report)['packet']==digest(packet)
