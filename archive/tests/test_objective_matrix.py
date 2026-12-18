"""Cross-check the proposed factorial against genuine prior joint and training releases."""
import pytest
from threadpoolctl import threadpool_limits

from nomad_harness import (objective_design as policy, objective_fitting as fitting,
                           objective_measure, objective_trial)
from nomad_harness.cycle import PLANS
from nomad_harness.data import GROUPS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


def questions():
    for report in PLANS.glob('*/transfers/*/report.json'):
        folder = report.parents[2]
        if (folder/'objective-matrix.json').is_file():
            for sites in policy.rules(folder)[0]['sites']:
                if sites=='foreground' and not list((folder/'specificity').glob('*/report.json')):
                    continue
                yield folder,report.parent.name,sites


@pytest.mark.parametrize('root,parent,sites',questions())
def test_complete_admission_and_one_fit_per_subset(root,parent,sites,registered_tensor_runtime):
    q = policy.screen(root,parent,sites)
    if not q['eligible']:
        assert not q['plan']
        assert not (PUBLIC/policy.study_name(parent,sites)/'registration.json').exists()
        return
    p = q['plan']
    eligible = {k.removeprefix('overlap-'):v for k,v in q['cases'].items() if v['supported']}
    assert set(eligible)=={p['parents'][a] for a in p['admitted']}
    assert p['champion']==max(eligible,key=lambda k:eligible[k]['scores']['dice'])
    assert p['primary']==sites+'-'+p['champion']
    assert p['fits']==len(p['arms'])*len(GROUPS)
    for a,controls in p['controls'].items():
        assert set(controls)>={'head',sites,'archive','linear',p['parents'][a],p['champion']}
        for f in set(p['parents'][a].split('-'))-{'head'}:
            drop = policy.cell(set(p['parents'][a].split('-'))-{f})
            old = policy.crossed(sites,drop)
            assert old in controls and (old==sites or old in p['arms'])
    name = policy.study_name(parent,sites)
    folder = root/'objective-matrix'/name
    if (folder/'job.json').exists():
        reg = read(PUBLIC/name/'registration.json')
        assert policy.design(root,parent,sites)==reg['design']
        assert digest(reg)==read(folder/'job.json')['registration']
        with registered_tensor_runtime(reg):
            assert objective_trial.setup(name)[0]==reg


def test_cached_drawings_reconstruct_every_real_control_before_fitting(tmp_path):
    eligible = [policy.screen(*k) for k in questions()]
    q = next((q for q in eligible if q['eligible'] and (PRIVATE/q['base']/'ledger.sqlite').is_file()),None)
    if not q:
        pytest.skip('Need the verified source ledger and original drawings')
    with threadpool_limits(limits=2,user_api='blas'):
        data = fitting.Training(q)
        for g,f in data.model.jobs:
            required = set().union(*q['plan']['controls'].values())-set(q['plan']['parents'])
            for arm in required:
                (path,pred),row,label = objective_measure.previous(data,g,f,arm)
                for grid in objective_measure.GRIDS:
                    assert (path/(grid+'.npy')).exists() and (path/(grid+'.proposals.json')).exists()
                    k = objective_measure.key(label,grid)
                    assert pred['thresholds'][grid]==row['thresholds'][k]
                    assert {'whole','seam','interior'}<=row['metrics'][k].keys()
                    assert k in row['extra']
        g = next(iter(sorted(GROUPS)))
        fp = data.folds[g]
        with pytest.raises(ValueError,match='Validation'):
            data.prepare(g,fp['test'][0],tmp_path)
        data.support = {}
        for f in fp['train']:
            folder = tmp_path/f
            folder.mkdir()
            data.support[g,f] = folder,data.prepare(g,f,folder)
        for parent in q['plan']['parents'].values():
            batch,_,_,fit,_ = data.rows(g,parent)
            assert fit['variant']==parent and len(batch['x'])==len(batch['y'])
            assert batch['lengths'].sum()==len(batch['sites'])
            assert batch['sites'].shape[1]==batch['x'].shape[1]
            assert set(fit['train_fields']).isdisjoint(fp['test'])
