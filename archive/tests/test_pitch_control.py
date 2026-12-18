"""Exercise S only on audited images, published observations and archived weights."""
from pathlib import Path

import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from nomad_harness import encoder, methods, metrics, model_state, pitch_control as pitch, sampling
from nomad_harness.data import GROUPS, ROOT, study_field
from nomad_harness.trial_control import read


REPORT = ROOT/'artifacts/reports/inner01'
LOCAL = ROOT/'.nomad/inner01'
PROBES = read(REPORT/'sampling-evidence.json')
MECHANISMS = read(REPORT/'mechanisms-evidence.json')
NATIVE = read(REPORT/'inner-receipts.json')


def local():
    path = LOCAL/'config.json'
    if not path.is_file():
        pytest.skip('Requires the local inner01 data, token caches and archived models')
    return read(path)


def test_all_physical_probes_require_distinct_regional_recurrence():
    assert {p['search'] for p in PROBES.values()} == set(GROUPS)
    for filename,probe in PROBES.items():
        for pair in probe['questions']:
            record = pitch.eligibility(probe,pair,mechanism=MECHANISMS[filename],native=NATIVE)
            triggered = {g for g,v in record['regions'].items()
                         if v['coarse'] < v['identity'] <= v['round_trip']}
            assert triggered == set(record['triggered'])
            assert record['eligible_for_refit'] == (len(triggered) >= 2)
            assert not record['eligible_for_refit']
            other = next(k for k in MECHANISMS if k != filename)
            with pytest.raises(ValueError,match='mismatched'):
                pitch.eligibility(probe,pair,mechanism=MECHANISMS[other],native=NATIVE)
            with pytest.raises(ValueError,match='Incomplete'):
                pitch.paired(probe['search'],pair,NATIVE,{})


def test_native_coordinates_and_split_integrity():
    for search in GROUPS:
        with pytest.raises(ValueError, match='distinct'):
            pitch.split(search,search)
        for fold in set(GROUPS)-{search}:
            train,valid = pitch.split(search,fold)
            for method in ('W','L','W+E','E'):
                fit = NATIVE[f'inner/{search}/{fold}/{method}/0']
                assert (train,valid) == (fit['train_fields'],fit['validation_fields'])


def test_fixed_pitch_extent_and_pixel_centres():
    root = Path(local()['data_root'])
    for field in ('T05','T11','T17'):
        image,_,step = study_field(field,root)
        crop = image[:256,:256]
        native,exact = pitch.resample(crop,step,'native')
        assert np.array_equal(native,crop) and exact == step
        working,realized = pitch.resample(crop,step,'fixed')
        assert working.shape == (round(len(crop)*step/pitch.TARGET_NM),)*2
        assert np.isclose(realized*len(working),step*len(crop))
        reference = (sampling.area_image(crop,step,pitch.TARGET_NM)[0] if len(working) < len(crop)
                     else sampling.centers(crop,working.shape))
        np.testing.assert_array_equal(working,reference)


def test_physical_interpolation_reproduces_native_and_coarse_logit_measurements():
    config = local()
    field = 'T17'
    image,mask,step = study_field(field,Path(config['data_root']))
    ids = methods.sample_indices(mask,'study',int(field[1:]))
    evidence = PROBES['T28.json']['fields']['T01'][field]
    with threadpool_limits(limits=2,user_api='blas'):
        for arm,mode,cache in [('native','identity',config['encoder_cache']),
                               ('fixed','coarse',LOCAL/'sampling/cache')]:
            for name in ('L','W','E','W+E'):
                ref = NATIVE['inner/T28/T01/'+name+'/0']
                path = LOCAL/'objects'/(ref['fitted_state_hash']+'.npz')
                assert encoder.sha256(path) == ref['fitted_state_hash']
                fitted = model_state.load_fitted(path,'study')
                view = pitch.grid(image,step,name,arm,cache=cache,identity=config['encoder_identity'])
                rows = pitch.sample_features(view,ids)
                direct = fitted.head.decision_function(fitted.scaler.transform(rows))
                score = pitch.scores(view,fitted)
                assert score.shape == image.shape
                np.testing.assert_allclose(score.ravel()[ids],direct,atol=2e-5,rtol=2e-5)
                measured = metrics.binary_metrics(score>=ref['threshold'],mask)
                if arm == 'native':
                    assert measured == ref['fields'][field]
                if 'E' in name:
                    assert view.receipt['tokens'] == evidence[mode]['tokens']
                    assert measured == evidence[mode][name]
    with pytest.raises(ValueError,match='cache'):
        pitch.grid(image,step,'E','fixed')


def test_one_training_drawing_refit_replays_at_the_original_physical_positions(tmp_path):
    config = local()
    name = 'W+E'
    parent = NATIVE['inner/T28/T01/'+name+'/0']
    field = next(f for f in parent['train_fields'] if f in PROBES['T28.json']['fields']['T24'])
    image,mask,step = study_field(field,Path(config['data_root']))
    indices = methods.sample_indices(mask,'study',int(field[1:]))
    kwargs = dict(cache=LOCAL/'sampling/cache',identity=config['encoder_identity'])
    with threadpool_limits(limits=2,user_api='blas'):
        view = pitch.grid(image,step,name,'fixed',**kwargs)
        rows = pitch.sample_features(view,indices)
        labels = mask.ravel()[indices].astype(int)
        fitted = pitch.fit([(rows,labels)],name)
        state = tmp_path/'state.npz'
        model_state.save_fitted(state,fitted)
        logits = pitch.scores(view,fitted)
        threshold = metrics.calibrate({field:logits},{field:mask},{field:'T24'})
        receipt = dict(arm='fixed',target_nm=pitch.TARGET_NM,method=name,threshold=threshold,
                       fitted_state_hash=encoder.sha256(state),implementation=encoder.sha256(pitch.__file__),
                       iterations=int(fitted.head.n_iter_[0]))
        replay = pitch.load(state,receipt)
        exact = pitch.predict(image,step,replay,receipt['arm'],**kwargs)
        np.testing.assert_array_equal(exact,logits)
        projected = replay.head.decision_function(replay.scaler.transform(rows))
        np.testing.assert_allclose(exact.ravel()[indices],projected,atol=2e-5,rtol=2e-5)
