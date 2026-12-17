"""Readout arithmetic on released states, rows and token grids. No optimizer or new score study."""
from contextlib import closing
import json
import sqlite3

import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from nomad_harness import encoder, five_models, frontier_models as models, grid_features, head_models, trial_measure
from nomad_harness.data import MARKED, ROOT
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256


def _release(name):
    if not (PUBLIC/name/'results.json').is_file() or not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires the released '+name+' products')
    reg,record = (read(PUBLIC/name/(key+'.json')) for key in ('registration','results'))
    assert record['registration']==digest(reg) and record['result_digest']==digest(record['results'])
    return reg,record['results']


def _product(reg,phase,group,method,filename):
    """Verify just this job in the completed local ledger, without replaying the full crossing."""
    design = reg['design']
    root = PRIVATE/design['proposal']
    key = '/'.join((phase,design['search'],group,method,str(design['seed_offset'])))
    with closing(sqlite3.connect((root/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        assert db.execute('SELECT state,manifest_hash FROM study').fetchone()==('complete',digest(reg))
        attempt,identity,payload = db.execute(
            "SELECT attempt,artifact_hash,receipt FROM jobs WHERE key=? AND state='committed'",(key,)).fetchone()
    folder = root/'work'/key/str(attempt)
    path = folder/'artifacts'/filename
    if not path.is_file():
        pytest.skip('Missing released product '+filename)
    row = read(folder/'receipt.json')
    assert sha256(folder/'receipt.json')==identity and row==json.loads(payload)
    assert row['key']==key and row['attempt']==attempt and row['registration']==digest(reg)
    assert sha256(path)==row['products'][filename]
    return path,row['result']


@pytest.fixture(scope='module')
def released():
    reg,results = _release('centerline-joint-t28-0')
    design = reg['design']
    group = sorted(reg['inputs'])[0]
    field = reg['inputs'][group]['train'][0]
    primary = design['primary']
    original = primary.replace('-depth-','-')
    states = []
    for arm in (primary,original):
        path,fit = _product(reg,'fit',group,arm,'state.npz')
        published = results['fits'][group][arm]
        assert fit=={k:v for k,v in published.items() if k!='calibration'}
        assert field in fit['train_fields'] and sha256(path)==fit['fitted_state_hash']
        states.append(head_models.load(path))
    joint,_ = _release(design['source_trial'])
    assert digest(joint)==reg['parent']
    rows,hashes = _product(joint,'prepare',group,field,'rows.npz')
    sites,support = _product(reg,'support',group,field,'sites.npz')
    assert all(hashes[k]==support['features'][k] for k in ('depth','original'))
    with np.load(rows,allow_pickle=False) as a,np.load(sites,allow_pickle=False) as b:
        yield design,field,states,dict(a),dict(b),hashes


def _state(states,routing):
    # Use real frozen coefficients unchanged. The split arithmetic check needs the
    # other depth's own training scaler and makes no claim of a fitted split head.
    middle,original = states
    if routing in ('split','reversed'):
        return dict(middle,mean_other=original['mean'],scale_other=original['scale'])
    return original if routing=='original' else middle


def _raw(rows,routing):
    if routing=='early':
        return (rows['depth']+rows['original'])/2,None
    if routing in ('split','reversed'):
        return rows['depth'],rows['original']
    return rows['original' if routing=='original' else 'depth'],None


def _standardized(raw,state):
    x = raw.copy()
    x -= state['mean']
    x /= state['scale']
    return x


def test_worker_routes_classification_and_centerline_through_the_same_units(released):
    torch = pytest.importorskip('torch')
    from nomad_harness import frontier_worker as worker

    _,_,states,rows,sites,_ = released
    middle,original = states
    # Meta construction allocates no random test weights. Every parameter comes
    # from the registered model. Only forward values and derivatives are read.
    with torch.device('meta'):
        net = torch.nn.Sequential(torch.nn.Linear(head_models.DIM,head_models.WIDTH),torch.nn.Tanh(),
                                  torch.nn.Linear(head_models.WIDTH,1))
    net.load_state_dict({'0.weight':torch.from_numpy(middle['first'].T),'0.bias':torch.from_numpy(middle['bias']),
                         '2.weight':torch.from_numpy(middle['last'][None,:]),
                         '2.bias':torch.from_numpy(middle['intercept'])},assign=True)
    data = dict(x=_standardized(rows['depth'],middle),sites=_standardized(sites['depth'],middle),
                y=rows['labels'].astype(np.float32),lengths=np.array([len(sites['depth'])],dtype=np.int64),
                mass=(rows['course']*rows['examples']).astype(np.float32))
    pair = dict(data,x_other=_standardized(rows['original'],original),
                sites_other=_standardized(sites['original'],original))
    half = head_models.WIDTH//2
    with threadpool_limits(limits=2):
        for routing in ('split','reversed','single'):
            x,_,_,z,_,other,other_z = worker.partition(data if routing=='single' else pair,routing)
            model = _state(states,routing)
            for primary,secondary,raw in ((x,other,rows),(z,other_z,sites)):
                actual = worker.forward(net,routing,primary,secondary)
                if routing=='single':
                    expected = net(primary).flatten()
                else:
                    a,b = (primary,secondary) if routing=='split' else (secondary,primary)
                    # Independent reference computes both full layers and then selects activations.
                    left = net[1](net[0](a))[:,:half]
                    right = net[1](net[0](b))[:,half:]
                    expected = net[2](torch.cat((left,right),dim=1)).flatten()
                torch.testing.assert_close(actual,expected,atol=2e-5,rtol=2e-5)
                direct = models.logits(model,routing,*_raw(raw,routing))
                np.testing.assert_allclose(actual.detach().numpy(),direct,atol=2e-5,rtol=2e-5)
                da,db = [torch.autograd.grad(v.mean(),net[0].weight)[0] for v in (actual,expected)]
                torch.testing.assert_close(da,db,atol=2e-5,rtol=2e-5)
    with pytest.raises(ValueError,match='routing'):
        worker.partition(data,'split')
    with pytest.raises(ValueError,match='routing'):
        worker.partition(pair,'single')


@pytest.fixture(scope='module')
def grids(released):
    design,field,_,_,_,hashes = released
    root = ROOT/'.nomad'/design['study']
    if not (root/'overlap/results.json').is_file():
        pytest.skip('Requires the registered input fields and overlap cache')
    joint = read(PUBLIC/design['source_trial']/'design.json')
    layer = joint['sources']['depth']
    extracted,_ = _release(layer['trial'])
    assert digest(extracted)==layer['registration']
    group = MARKED[field]['group']
    path,entry = _product(extracted,'feature',group,field,layer['arm']+'.npy')
    assert sha256(path)==hashes['depth']
    dense = np.load(path,mmap_mode='r',allow_pickle=False)
    depth = dense[entry['indices']],dense
    config,plan = read(root/'config.json'),read(root/'overlap/results.json')
    config.update(stride=plan['plan']['stride'],matched_features=plan['outputs'][group]['features'],
                  grid_sources=[root/'overlap/features',ROOT/'.nomad'/joint['grid_study']/'grid/features'])
    image,pitch = trial_measure.clean(config,field)
    original,dense,tokens = five_models.features(config,field,image)
    assert hashes['original']==tokens['original']
    return image,pitch,(original,dense),depth,config['stride']


@pytest.mark.parametrize('routing',models.ROUTINGS)
def test_both_grids_equal_direct_real_pixel_readouts(released,grids,routing):
    _,_,states,rows,_,_ = released
    image,pitch,source,depth,stride = grids
    state = _state(states,routing)
    with threadpool_limits(limits=1,user_api='blas'):
        predicted = models.both(image,pitch,source,depth,state,routing,stride)
        assert set(predicted)=={'original','overlap'}
        assert all(x.dtype==np.float32 and x.shape==image.shape for x in predicted.values())
        expected = models.logits(state,routing,*_raw(rows,routing))
        np.testing.assert_allclose(predicted['original'].ravel()[rows['indices']],expected,atol=2e-5,rtol=2e-5)
        # Include actual training coordinates and both ends of the native image,
        # independently expanding individual token rows for each covering view.
        ids = np.unique(np.r_[0,rows['indices'][::encoder.CORE],image.size-1])
        y,x = np.unravel_index(ids,image.shape)
        native = rows['depth'][::encoder.CORE,:head_models.NATIVE]
        from nomad_harness.methods import _native
        local = _native(image,pitch,'W')[y,x]
        np.testing.assert_array_equal(local[np.searchsorted(ids,rows['indices'][::encoder.CORE])],native)
        views = [[] for _ in ids]
        for i,(top,left) in enumerate(grid_features.origins(image.shape,0,stride)):
            dy,dx = y-top,x-left
            selected = np.flatnonzero((dy>=0)&(dx>=0)&(dy<encoder.CORE)&(dx<encoder.CORE))
            if not len(selected):
                continue
            raw = {k:np.column_stack((local[selected],encoder.interpolate_points(pair[1][i],dy[selected],dx[selected])))
                   for k,pair in (('original',source),('depth',depth))}
            for index,value in zip(selected,models.logits(state,routing,*_raw(raw,routing)),strict=True):
                views[index].append(float(value))
        assert max(map(len,views))>1 and min(map(len,views))==1
        np.testing.assert_allclose(predicted['overlap'][y,x],[np.mean(v) for v in views],atol=2e-5,rtol=2e-5)


def test_incomplete_or_misaligned_real_inputs_are_rejected(released,grids):
    _,_,states,rows,_,_ = released
    image,pitch,source,depth,stride = grids
    state = _state(states,'split')
    with pytest.raises(ValueError,match='scalers'):
        models.logits(states[0],'split',rows['depth'],rows['original'])
    with pytest.raises(ValueError,match='W rows'):
        models.logits(state,'split',rows['depth'],rows['original'][::-1])
    with pytest.raises(ValueError,match='grids'):
        models.both(image,pitch,source,(depth[0],depth[1][1:]),state,'split',stride)
