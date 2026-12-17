"""Check what was registered independently of any local images or model installation."""
from nomad_harness import diagnose, discontinuity
from nomad_harness.data import GROUPS, MANIFEST, MARKED, ROOT
from nomad_harness.diagnose import EXPERIMENTS, identity, read
from nomad_harness.encoder import RECIPE
from nomad_harness.valency import AREAS, digest


def test_discontinuity_registration_uses_existing_complete_folds():
    path = EXPERIMENTS/'moving-seam'
    plan = read(path/'registration.json')
    design = read(path/'design.json')
    proposal, = [p for p in read(AREAS/design['area']/'findings.json')['proposals']
                 if p['id']==design['proposal']]
    assert plan['design']==design and plan['proposal']==digest(proposal)
    assert plan['protocol']==identity(path/'protocol.md')
    assert plan['operator']==identity(discontinuity.__file__)
    assert plan['controller']==identity(diagnose.__file__)
    reports = ROOT/'artifacts'/'reports'/design['study']
    record = read(reports/'grid-interventions.json')[design['comparison']]
    assert digest(record)==plan['comparison']
    inputs = plan['inputs']
    group = inputs['search']
    assert set(record['fields'])==set(GROUPS)-{group}
    assert set(inputs['fields'])=={f for f,row in MARKED.items() if row['group']!=group}
    for f,spec in inputs['fields'].items():
        fold = MARKED[f]['group']
        assert spec['group']==fold
        assert spec['clean']==MARKED[f]['image']['sha256_uint8_c_order']
        assert spec['head']==record['plan']['parent_heads'][fold]
        assert spec['parent']==record['fields'][fold][f]['parents'][inputs['parent']]['artifact']
        assert spec['overlap']==record['calibration'][fold]['fields'][f]['artifact']
    grid = inputs['grid']
    assert grid==discontinuity.geometry(RECIPE,record['plan']['stride'],MANIFEST['shape_yx'])
    for axis,n in enumerate(grid['shape']):
        assert grid['periods'][axis]*grid['core']+max(grid['phases'])<n
        assert (grid['periods'][axis]+1)*grid['core']<=n<(grid['periods'][axis]+2)*grid['core']


def test_published_jumps_reconstruct_the_four_region_measurement():
    path = EXPERIMENTS/'moving-seam'
    plan,record = read(path/'registration.json'),read(path/'results.json')
    design = plan['design']
    comparison = read(ROOT/'artifacts'/'reports'/design['study']/'grid-interventions.json')[design['comparison']]
    result = record['results']
    assert digest(plan)==record['registration'] and digest(result)==record['result_digest']
    assert result==discontinuity.summarize(plan['inputs'],result['profiles'],comparison)
    assert {r['decision'] for r in result['fields'].values()}=={'partly redistributed'}
    assert result['changes']['old']['pattern']=='recurring decrease'
    assert result['changes']['added']['pattern']=='recurring increase'
    assert result['changes']['total']['pattern']=='recurring decrease'
    assert result['pairs_per_phase']=={'y':16384,'x':16384}
    assert set(r['field'] for r in record['field_costs'])==set(result['fields'])
