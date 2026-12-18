"""Use only published assessments, registered folds, and the corresponding native drawings."""
from statistics import mean

import numpy as np
import pytest

from nomad_harness import site_measure, specificity_design as policy, specificity_trial as study
from nomad_harness.cycle import PLANS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


def sources():
    for path in PLANS.glob('*/implementations/*/report.json'):
        root = path.parents[2]
        if (root/'specificity.json').is_file():
            yield root,path.parent.name


@pytest.mark.parametrize('root,parent',sources())
def test_support_needs_every_registered_control_and_mechanism(root,parent,registered_tensor_runtime):
    q = policy.question(root,parent)
    result = read(PUBLIC/q['source']/'results.json')['results']
    assert q['flags']['dice']==result['prediction_met']==(min(q['changes'].values())>0)
    assert q['flags']['mechanism']==(q['prior']['mechanism']=='supported')
    assert q['flags']['shorter']==(mean(q['omissions']['regions'].values())<0)
    assert q['eligible']==(all(q['flags'].values()) and read(PUBLIC/q['source']/'design.json')['factor']=='head')
    folder = root/'specificity'/parent
    if (folder/'screening.json').exists():
        assert read(folder/'screening.json')['question']==q
    if not q['eligible']:
        assert not (folder/'job.json').exists()
    if (folder/'review.json').exists():
        assert policy.authority(root,parent)[0]==q
    if (folder/'job.json').exists():
        job = read(folder/'job.json')
        reg = read(PUBLIC/job['name']/'registration.json')
        assert reg['design']==policy.design(root,parent)
        assert reg['design']['limits']['max_fits']==len(GROUPS)
        assert digest(reg)==job['registration']
        with registered_tensor_runtime(reg):
            study.run(job['name'],'register')


def test_sampling_every_original_drawing_is_reproducible_and_training_only(tmp_path):
    tested = 0
    for root,parent in sources():
        q = policy.question(root,parent)
        if not q['eligible'] or not (PRIVATE/parent/'ledger.sqlite').exists():
            continue
        inputs = study.Inputs(parent)
        previous = read(PUBLIC/q['source']/'results.json')['results']['fits']
        for f,r in MARKED.items():
            with pytest.raises(ValueError,match='Only training'):
                inputs.training_field(r['group'],f)
            g = next(g for g in GROUPS if f in inputs.folds[g]['train'])
            row = inputs.sample(g,f,tmp_path)
            _,mask,_ = inputs.training_field(g,f)
            idx,again = study.support(f,mask,inputs.design['seed_offset'])
            assert again==row and np.array_equal(idx,np.load(tmp_path/'positions.npy',allow_pickle=False))
            assert np.all(mask.ravel()[idx]) and len(np.unique(idx))==row['count']
            assert 0<=row['shared']<len(idx)<row['population']
            for fold,v in previous.items():
                if f in inputs.folds[fold]['train']:
                    assert v['penalty']['training'][f]==dict(count=len(idx),digest=row['centerline'])
            tested += 1
    if not tested:
        pytest.skip('Requires local released training material')


def test_released_effect_direction_and_region_denominator():
    checked = 0
    for path in PLANS.glob('*/specificity/*/job.json'):
        job,_ = site_measure.actual(path.parents[2],path.parent.name)
        folder = PUBLIC/job['name']
        if not (folder/'results.json').exists():
            continue
        v = read(folder/'results.json')['results']
        changes = v['omissions']['overlap']
        assert changes==study.omissions(v['fields'],'overlap')
        for field,row in v['fields'].items():
            assert changes['fields'][field]==row['extra'][v['control']]-row['extra'][v['candidate']]
        assert (changes['region_mean']<0)==v['centerline_specific']
        for group,z in changes['without'].items():
            assert z==mean(x for g,x in changes['regions'].items() if g!=group)
        assert len(v['fits'])==len(GROUPS)
        checked += 1
    if not checked:
        pytest.skip('No published count-matched comparison')
