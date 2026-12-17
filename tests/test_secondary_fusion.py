"""Read-only numerical checks on the two published T28-excluded draws."""
import numpy as np
import pytest

from nomad_harness import encoder, methods, secondary_fusion as paired
from nomad_harness.data import ROOT
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256


@pytest.fixture(scope='module',params=['fusion-encoder-depth','fusion-encoder-depth-repeat'])
def draw(request):
    name = request.param
    plan = read(PUBLIC/name/'design.json')
    if not (PUBLIC/name/'results.json').exists():
        pytest.skip('Awaiting the original fusion release')
    if (not (ROOT/'.nomad'/plan['study']/'config.json').is_file()
            or not all((PRIVATE/k/'ledger.sqlite').is_file()
                       for k in (name,plan['source_trial'],'encoder-depth'))):
        pytest.skip('The original private study and committed feature jobs are required')
    return paired.Adjacent(paired.inspect(name))


def test_every_reused_map_has_its_actual_receipt_and_fold(draw):
    src = draw.src
    published = paired.refinement_cycle.released(src.jobs)
    assert published[draw.d['proposal']]==src.release
    # The original paired authorization cannot authorize secondary fits.
    with pytest.raises(ValueError,match='unauthorized'):
        paired.registration(draw.d['proposal'],draw.d,src)
    assert len(draw.folds)==4 and len(draw.jobs)==8 and 'T28' not in draw.folds
    for g,f in draw.jobs:
        records = draw.origins[g,f]
        assert set(records)==set(paired.REUSED)
        for arm,record in records.items():
            depth = arm=='late'
            plan = src.depth if depth else src.fusion
            folder = draw.archive['predict',g,'late-'+f][0] if depth else draw.parents[g,f][0]
            receipt = folder.parent/'receipt.json'
            assert record['trial']==plan['design']['proposal']
            assert record['method']==('late-'+f if depth else f)
            assert record['product']==('score.npy' if depth else arm+'.npy')
            assert record['fold']==g and record['registration']==digest(plan)
            assert record['receipt_digest']==digest(read(receipt))
            assert record['receipt_sha256']==sha256(receipt)
            assert record['sha256']==read(receipt)['products'][record['product']]
            assert record['fitted_state_hash']==draw.model(g,arm)[1]['fitted_state_hash']
        with pytest.raises(ValueError,match='Nontraining'):
            draw.samples(g,f)
    g,f = draw.jobs[0]
    frozen,_ = draw.model(g,'late')
    original = draw.archive['predict',g,'late-'+f][0]/'score.npy'
    np.testing.assert_array_equal(draw.scores(g,f,'late',frozen),np.load(original,allow_pickle=False))


def test_6_and_9_controls_share_the_real_training_draw_and_native_projection(draw):
    g = next(iter(draw.folds))
    f = draw.training[g][0]
    coord = {field:draw.samples(g,field)[-1].tolist() for field in draw.training[g]}
    assert digest(coord)==draw.original['fits'][g]['percentiles']['coordinates']
    image,mask,pitch,ids = draw.samples(g,f)
    native = methods._native(image,pitch,'W')
    tokens = draw.grids(f,image,('middle','late'))
    a,b = [encoder.sample_features(tokens[k],image.shape,ids) for k in ('middle','late')]
    gate = np.load(draw.weights_by_field[g,f][0]/'adjacent.npy',allow_pickle=False)
    rng = np.random.Generator(np.random.PCG64(int(f[1:])))
    shuffled = rng.permutation(gate.ravel())[ids,None]
    model,_ = draw.model(g,'adjacent')
    for arm,weight in [('uniform',.5),('shuffled',shuffled)]:
        rows,labels,positions = draw.training_rows(g,f,arm)
        np.testing.assert_array_equal(positions,ids)
        np.testing.assert_array_equal(labels,mask.ravel()[ids])
        np.testing.assert_array_equal(rows[:,:-encoder.CHANNELS],native.reshape(-1,native.shape[-1])[ids])
        expected = ((1.-weight)*a+weight*b).astype(np.float32)
        np.testing.assert_array_equal(rows[:,-encoder.CHANNELS:],expected)
        direct = model.head.decision_function(model.scaler.transform(rows))
        values = draw.scores(g,f,arm,model)
        np.testing.assert_allclose(values.ravel()[ids],direct,rtol=2e-5,atol=2e-5)
    with pytest.raises(ValueError,match='Only the two'):
        draw.weights(g,f,'adjacent')
