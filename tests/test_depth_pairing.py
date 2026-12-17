"""Derive the funding gate from actual public TEM scores, never from a candidate label."""
from statistics import mean

import pytest

from interplane import paired_design, paired_heads, paired_pilot
from nomad_harness import frontier_trial
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, source


FOLDER = PUBLIC.parent/'cycles'/'depth-pairing'


def test_measured_advantage_and_independent_budget():
    plan,spec,pilot = paired_design.specification(FOLDER)
    assert pilot['limits']['max_fits']==0
    q = paired_design.trigger(FOLDER)
    root = PUBLIC/q['source_trial']
    reg = read(root/'registration.json')
    r = checked_result(q['source_trial'],digest(reg))['results']
    d = reg['design']
    def score(f,grid,k):
        counts = r['fields'][f]['metrics'][grid+'-'+k]['whole']
        return 2*counts['intersection']/(counts['painted']+counts['predicted'])
    common = set(GROUPS)
    for grid in GRIDS:
        changes = q['grids'][grid]
        assert set(changes['delta'])=={d['baseline'],d['alternate'],*d['arms']}-{'late'}
        for arm,value in changes['delta'].items():
            by_arm = {k:{g:mean(score(f,grid,k) for f in fold['test']) for g,fold in reg['inputs'].items()}
                      for k in ('late',arm)}
            assert value==mean(by_arm['late'].values())-mean(by_arm[arm].values()) and value>0
            if arm in q['controls']:
                common.intersection_update(g for g in GROUPS if by_arm['late'][g]>by_arm[arm][g])
    assert q['eligible'] and q['common']==sorted(common) and len(common)>=spec['recurrence']
    assert plan['limits']['additional_fits']==len(q['paired']['heads'])*len(GROUPS)*len(q['schedules'])
    assert len({s for p in q['schedules'].values() for s in p.values()} | {reg['recipe']['seed']})==11
    assert q['steps']==sum(next(iter(fits.values()))['iterations'] for fits in r['fits'].values())*4*spec['pairs']
    assert q['protocol']==source(FOLDER/'protocol.md')
    if (FOLDER/'trigger.json').is_file():
        assert q==read(FOLDER/'trigger.json')['trigger']


def test_no_entry_without_signed_admission_and_independent_schedule_proof(registered_tensor_runtime):
    _,spec,pilot = paired_design.specification(FOLDER)
    if not (FOLDER/'pairing'/'assignment.json').exists():
        with pytest.raises((FileNotFoundError,ValueError)):
            paired_design.design(FOLDER,False)
    if not (FOLDER/'pilot'/'registration.json').exists():
        pytest.skip('No registered paired training rehearsal yet')
    reg = read(PUBLIC/pilot['trial']/'registration.json')
    assert paired_design.design(FOLDER,True)==reg['design']
    pre = checked_result(pilot['trial'],digest(reg))
    if not pre:
        assert not (FOLDER/'pairing'/'registration.json').is_file()
        return
    screen = paired_design.screening(FOLDER,paired_design.trigger(FOLDER))
    costs = screen['forecast']
    assert costs['training_cutoffs']==len(GROUPS)*len(reg['schedules'])*10*len(GRIDS)
    assert costs['held_planes']==sum(len(x['test']) for x in reg['inputs'].values())*10*len(GRIDS)*spec['pairs']
    assert costs['eligible']==all(costs['request'][k]<=v for k,v in costs['caps'].items())
    if (FOLDER/'pairing'/'registration.json').is_file():
        assert screen['eligible']
        fresh = read(PUBLIC/spec['trial']/'registration.json')
        assert fresh['design']==paired_design.design(FOLDER,False)
        assert fresh['schedules']==reg['schedules']
        assert fresh['expected']=={g:r['expected'] for g,r in pre['results']['verification']['folds'].items()}
    pytest.importorskip('torch')
    proof = pre['results']['verification']
    assert proof['receipt']==digest({k:v for k,v in proof.items() if k!='receipt'})
    assert proof['schedules']==reg['schedules'] and set(proof['folds'])==set(GROUPS)
    # The row order is portable. Linear initialization uses native floating point
    # kernels, so the signed parent runtime must be checked before a byte replay.
    orders = {}
    for g,row in proof['folds'].items():
        size = row['rows']
        assert row['fold']==g and all(h['rows']==size for h in row['heads'].values())
        assert set(row['expected'])==set(reg['schedules'])
        starts = set()
        for pair,seeds in reg['schedules'].items():
            assert set(row['expected'][pair])==set(seeds)
            for tag,seed in seeds.items():
                receipt = row['expected'][pair][tag]
                if (seed,size) not in orders:
                    orders[seed,size] = paired_heads.schedule(seed,size)
                for k in ('seed','iterations','permutations'):
                    assert receipt[k]==orders[seed,size][k], (g,pair,tag,k)
                starts.add(receipt['initialization'])
        assert len(starts)==2*len(reg['schedules'])
    panel = read(PUBLIC/reg['design']['source_trial']/'registration.json')
    parent = read(PUBLIC/panel['design']['source_trial']/'registration.json')
    assert digest(panel)==reg['parent'] and digest(parent)==panel['parent']
    with registered_tensor_runtime(parent):
        assert frontier_trial.setup(panel['design']['proposal'])[0]==panel
        assert set(paired_pilot.expected(proof,reg['schedules']))==set(GROUPS)
