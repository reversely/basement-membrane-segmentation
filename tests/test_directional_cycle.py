"""Exercise the real signed follow-up and independently reconstruct every published decision."""
from statistics import mean

from nomad_harness import directional_cycle as owner, directional_design as design, replication_cycle
from nomad_harness.cycle import PLANS
from nomad_harness.cycle_runner import active_trials
from nomad_harness.desk import command_history
from nomad_harness.research_map import research
from nomad_harness.trial_control import PUBLIC, digest, read, source


ROOT = PLANS/'profile-localization'


def test_source_chain_qualifies_only_the_registered_two_draws():
    plan = design.rules(ROOT)
    q = design.screen(ROOT)
    assert q['eligible'] and q['proposal']['action']=='propose'
    assert not q['controls']['eligible']
    assert len(q['controls']['outcomes']) == len(q['draws']) == 2
    assert [v['trial'] for v in q['draws']] == plan['seeds']
    assert [r['draw'] for r in q['draws']] == [0,10000]
    assert q['guard']==['T44','T46'] and q['search']=='T28'
    assert plan['comparison']['max_fits']==0
    assert plan['policy']['target']==.5


def test_the_controller_discovers_every_eligible_question_and_counts_both_kinds_of_work():
    parent = PLANS/design.rules(ROOT)['policy']['predecessor']
    for program,folder in ((owner,ROOT),(replication_cycle,PLANS/'paired-draws')):
        plan = read(folder/'plan.json')
        assert program.ready(parent,plan)
    active = active_trials(include_studies=True)
    history = command_history(progress=False)
    assert active <= ({k['trial_id'] for k in history if k.get('trial_id')}
                      | {'study/'+k['study_id'] for k in history if k.get('study_id')})


def test_journal_includes_decisions_as_they_arrive():
    catalog = research()
    plan = design.rules(ROOT)
    row, = [p for p in catalog['cycles'] if p['id']==ROOT.name]
    assert row['plan']==plan
    name = plan['policy']['trial']
    if not (ROOT/'screening.json').is_file():
        assert 'localization' not in row
        return
    topics = {t['id']:t for a in catalog['areas'] for t in a['threads']}
    t = topics[name]
    assert t['area'] == row['localization']['screening']['question']['area']
    assert all(name in topics[k]['related'] for k in t['related'])
    assert all(r['trial']!=name for r in catalog['fixed_results'])
    if not (ROOT/'registrations.json').is_file():
        return
    folder = PUBLIC/name
    reg = read(folder/'registration.json')
    d = design.design(ROOT)
    assert reg['design']==d and t['registration']['identity']==digest(reg)
    assert reg['protocol']==source(folder/'protocol.md')
    if not (folder/'results.json').is_file():
        assert 'outcome' not in t
        return
    r = t['outcome']['results']
    owner.check_result(d,r)
    if not r['available']:
        assert r['prediction_met'] is None and not r['eligible']
        return
    supported, consistent = True, True
    for trial,draw in r['draws'].items():
        for k,c in draw['matched'].items():
            changes = [row[trial]['matched'][d['primary']]['metrics']['Err']-
                       row[trial]['matched'][k]['metrics']['Err'] for row in r['fields'].values()]
            assert c['error']['delta']==mean(changes)
            supported &= mean(changes)<0
        anchor = draw['matched'][d['reference']]
        supported &= anchor['estimate']['candidate']['dice']>=anchor['estimate']['parent']['dice']
        consistent &= all(anchor['changes'][f]['Err']<=0 for f in d['guard'])
    assert r['prediction_met']==supported and r['consistent']==consistent
    assert r['eligible']==(supported and consistent)
