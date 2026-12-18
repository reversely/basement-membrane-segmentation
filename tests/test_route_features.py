"""Protocol checks plus numerical replay only after the signed preference release."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pytest

from interplane import evidence_design, route_features as features
from nomad_harness import data, evidence, proposals
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


def test_lower_empirical_ties_and_seed_contract_on_public_metadata():
    pitches = np.array([v['image']['axis_i_step_nm'] for v in data.MARKED.values()])
    codes,cuts = features._quartiles(pitches)
    assert len(cuts)==3
    assert codes.tolist()==[4*int((pitches<v).sum())//len(pitches) for v in pitches]
    registration = digest(read(PUBLIC/'curved-route-opportunity'/'registration.json'))
    assert features.REPS==100
    for field in data.MARKED:
        for rep in range(features.REPS):
            text = '|'.join([registration,field,str(rep)]).encode()
            assert features._seed(registration,field,rep)==int(sha256(text).hexdigest()[:32],16)
        with pytest.raises(ValueError):
            features._seed(registration,field,features.REPS)


@pytest.fixture(scope='module')
def released():
    name = 'curved-route-preference'
    if not (PUBLIC/name/'results.json').is_file():
        pytest.skip('Requires published route preference')
    reg,_ = evidence_design.parent(name)
    parent,_ = evidence_design.parent('curved-route-opportunity')
    config = PRIVATE.parent/parent['design']['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the acquisition configuration')
    root = Path(read(config)['data_root'])
    field = sorted(data.MARKED)[0]
    if not all((root/data.MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires the original acquired field and drawing')
    image,truth,pitch = data.study_field(field,root)
    return features.prepare(image,pitch),image,truth,pitch,digest(reg),field


def test_released_native_features_and_permutation_revisits(released):
    p,image,truth,pitch,registration,field = released
    ref = evidence.reference(image,truth,pitch)
    points = ref['centres']
    t = np.column_stack((ref['normals'][:,1],-ref['normals'][:,0]))
    observed = features.sample(p,points,t)
    assert len(points) and observed.valid.all()
    np.testing.assert_allclose(observed.contrast,ref['contrast100'],atol=1e-10)
    rr,rc,cc = [plane[tuple(points.T)] for plane in proposals.tensor_components(image,pitch)]
    values,basis = np.linalg.eigh(np.stack((rr,rc,rc,cc),axis=1).reshape(-1,2,2))
    low,high = values.T
    q = np.divide(high-low,high+low,out=np.zeros_like(high),where=high>4*low)
    expected = q*(2*(t*basis[:,:,0]).sum(axis=1)**2-1)
    np.testing.assert_allclose(observed.alignment,expected,atol=1e-12)
    repeated = features.sample(p,points[::-1],-t[::-1])
    a,meta = observed.permuted(registration,field,0)
    b,again = repeated.permuted(registration,field,0)
    assert meta==again and np.array_equal(a,b[::-1])
    assert np.all(np.abs(a)<=q+1e-12)
    assert meta['changed']<=meta['moved']<=meta['active']==p.strata['active']
    rng = np.random.Generator(np.random.PCG64(features._seed(registration,field,0)))
    donors = np.arange(image.size,dtype='<i4')
    for ids in p.cells:
        assert np.all(np.diff(ids)>0)
        donors[ids] = rng.permutation(ids)
    assert sha256(donors).hexdigest()==meta['hash']
    assert np.count_nonzero(p.confidence)==sum(map(len,p.cells))


def test_released_training_pairs_and_station_weights(released):
    p,image,truth,pitch,registration,field = released
    x,w,meta = features.training(*released)
    json.dumps(meta,allow_nan=False)
    assert x.shape==(len(w),2+features.REPS)
    assert len(w)+sum(meta['excluded'].values())==2*meta['stations']
    assert len(meta['permutations'])==features.REPS
    ref = evidence.reference(image,truth,pitch)
    pairs,weights = [],[]
    for point,normal in zip(ref['centres'],ref['normals'],strict=True):
        flanks = np.rint(point+np.array([-1,1])[:,None]*normal*features.RADIUS_NM/pitch).astype(int)
        allowed = flanks[~truth[tuple(flanks.T)]]
        for side in allowed:
            pairs.append((point,side,normal))
            weights.append(1/len(allowed))
    assert len(pairs)==len(x)
    if pairs:
        centres,sides,normals = map(np.array,zip(*pairs))
        expected = (evidence.contrast(ref['smooth'],centres,normals,pitch)
                    -evidence.contrast(ref['smooth'],sides,normals,pitch))
        np.testing.assert_allclose(w,np.asarray(weights)/sum(weights))
        np.testing.assert_allclose(x[:,0],expected,atol=1e-10)
        assert np.isfinite(x).all() and np.isclose(w.sum(),1)
