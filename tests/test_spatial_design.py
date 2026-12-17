"""Validate numerical admission, immutable pilot reuse and public decisions as they are released."""
from pathlib import Path

import pytest

from interplane import (evidence_records, spatial_assessment as assessment, spatial_cycle, spatial_design as design,
                        spatial_fit, spatial_projection, spatial_records, spatial_trial)
from nomad_harness.cycle import validate_plan
from nomad_harness.cycle_records import PROGRAMS,checked_result,ordered_programs
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, source


ROOT = PROGRAMS/'spatial-readout'


def test_residual_cost_requires_a_recurring_gap_and_a_larger_equal_grid_gain():
    plan,specs = design.specification(ROOT)
    validate_plan(ROOT.name,plan)
    assert spatial_cycle.ready(PROGRAMS/plan['policy']['predecessor'],plan)
    order = [p.name for p,_ in ordered_programs()]
    for seed in plan['seeds']:
        assert order.index(read(PUBLIC/seed/'design.json')['cycle'])<order.index(ROOT.name)
    q = design.question(ROOT,design.PILOT)
    assert q['eligible'] and all(evidence_records.statement(q))
    assert all(v['omission_nm']>0 and v['delta']['dice']>0 for v in q['depth']['against_middle'].values())
    assert q['depth']['losses']==['T01','T28']
    assert all(delta==0 for views in q['omission_delta_nm'].values() for delta in views.values())
    parent = read(PUBLIC/q['source_trial']/'registration.json')
    assert q['fold']==min(GROUPS,key=lambda g:(-len(parent['inputs'][g]['train']),g))
    assert q['sizes'][q['fold']]==max(q['sizes'].values())
    assert all(q['spacing'][f]==spatial_projection.spacing(f) for f in MARKED)
    assert sum(v['limits']['max_fits'] for v in specs.values())==plan['limits']['additional_fits']==10
    assert [specs[k]['limits']['max_fits'] for k in (design.PILOT,design.MAIN)]==[2,8]
    sources = spatial_trial.sources(parent)
    assert all(sources[k]==v for k,v in spatial_fit.sources().items())
    for module in (spatial_trial,spatial_projection,spatial_fit,assessment):
        assert sources[Path(module.__file__).name]==source(module.__file__)


@pytest.mark.parametrize('branch',design.OPERATORS)
def test_admission_and_reuse_bind_the_exact_signed_training_comparison(branch):
    root = ROOT/branch
    if not (root/'registration.json').is_file():
        pytest.skip('Waiting for the signed '+branch+' decision')
    d = design.authorized(ROOT,branch)
    path = PUBLIC/d['proposal']
    reg = read(path/'registration.json')
    record = read(root/'registration.json')
    assert d==reg['design']==read(path/'design.json')
    assert digest(reg)==record['registration'] and reg['protocol']==source(path/'protocol.md')
    assert reg['sources']==spatial_trial.sources(read(PUBLIC/d['source_trial']/'registration.json'))
    if not (path/'results.json').is_file():
        return
    release = checked_result(record['name'],digest(reg))
    r = release['results']
    assert 0<release['cost']['jobs']['committed']<=release['cost']['attempts']
    t = dict(id=d['proposal'],effects=[])
    if branch==design.PILOT:
        assert spatial_records.cost(t,reg,r)
        q = design.question(ROOT,design.MAIN)
        assert q['eligible']==r['forecast']['eligible']
        assert not any(k in r for k in ('predictions','evaluations','fields'))
        assert set(r['training'])=={d['fold']}
        assert r['measurement']['fits']==2 and r['measurement']['cutoffs']==12
        assert r['forecast']['held_planes']==len(MARKED)*len(assessment.ARMS)*len(d['grids'])
    else:
        assert spatial_records.scored(t,reg,r)
        assert r['barrier']==digest(r['predictions'])
        assert len(t['effects'])==len(assessment.REFERENCES)*len(d['grids'])
        assert r['prediction_met']==all(r['checks'].values())
        assert len(r['training'])==len(GROUPS)
        assert all(len(row['fits'])==2 for row in r['training'].values())
    assert t['observations']['rows']
