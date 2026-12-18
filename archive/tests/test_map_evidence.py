import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import grid_inference, map_evidence
from nomad_harness.data import study_field
from nomad_harness.encoder import sha256
from nomad_harness.evidence import reference
from nomad_harness.grid_interventions import plan
from nomad_harness.ledger import Ledger


ROOT = Path(__file__).resolve().parents[1]


def test_archived_grid_improves_dice_and_contradicts_its_mechanism():
    from nomad_harness.grid_scoring import summarize
    archive = ROOT/'artifacts/reports/inner01/grid-interventions.json'
    report = json.loads(archive.read_text())['T28/overlap/results.json']
    result = summarize(report['fields'],report['plan'],report['action'])
    assert result==report['summary']
    assert result['interpretation']['result']=='recurring contradiction'
    assert result['comparisons']['W+E']['mean']['dice']>0
    assert result['comparisons']['W+E']['mean']['Q10']<0
    del report['fields']['T40']['T46']
    with pytest.raises(ValueError,match='Missing or foreign'):
        summarize(report['fields'],report['plan'],report['action'])


def test_archived_brightness_diagnoses_replay_against_parent_and_w():
    archive = ROOT/'artifacts/reports/inner01/assessment-evidence.json'
    for record in json.loads(archive.read_text()).values():
        plan = record['plan']
        assert {plan['parent'],'W'}<=set(plan['comparators'])
        result = map_evidence.summarize(record['fields'],plan['search'],plan['candidate'],
                                        plan['comparators'],parent=plan['parent'])
        assert result==record['summary']


def test_sign_classification_uses_regions_and_preserves_missing():
    report = json.loads((ROOT/'artifacts/reports/inner01/grid-evidence.json').read_text())
    regions = report['T28/results.json']['evidence']['regions']
    signs = map_evidence.classify_signs({r:v['comparisons']['W+E vs W']['interior']['P']
                                         for r,v in regions.items()})
    assert signs['result']=='mixed'
    assert signs['contradiction']==['T01','T40']
    assert signs['support']==['T24','T32']
    assert map_evidence.available_mean([1,None]) is None


def test_calibration_excludes_sealed_and_validation_images():
    root = ROOT/'.nomad/inner01'
    if not (root/'grid/T28/results.json').exists():
        pytest.skip('Needs development ledger')
    path = root/'grid/T28/results.json'
    actions = json.loads(path.read_text())['evidence']['actions']
    trial = plan(root,'T28',actions)
    archive = json.loads((ROOT/'artifacts/reports/inner01/inner-receipts.json').read_text())
    for fold in trial['folds']:
        row = archive[f'inner/T28/{fold}/W+E/0']
        training,validation = grid_inference.partition(trial,fold,row)
        assert not set(training).intersection(validation)
        assert 'T28' not in [*training,*validation]
        with pytest.raises(ValueError):
            grid_inference.partition(trial,fold,{**row,'train_fields':training+validation})
    assert grid_inference.grids(trial,'overlap')==((0,112),)
    with pytest.raises(ValueError):
        grid_inference.grids(trial,'average')


def test_assessment_reproduces_received_maps_and_sealed_review(tmp_path):
    root = ROOT/'.nomad/inner01'
    if not (root/'grid/T01/results.json').exists():
        pytest.skip('Needs measured development maps')
    config = json.loads((root/'config.json').read_text())
    field,fold,search = 'T26','T24','T01'
    methods = ['W+E','W']
    ledger = Ledger(root/'ledger.sqlite')
    try:
        jobs = {j['method']:j for j in ledger.rows('inner') if j['search']==search and j['fold']==fold}
    finally:
        ledger.close()
    scores,thresholds,pools,reviews = {},{},{},{}
    for method in methods:
        row = jobs[method]
        with np.load(root/'objects'/(row['artifact_hash']+'.npz'),allow_pickle=False) as data:
            scores[method] = data[field]
        thresholds[method] = json.loads(row['receipt'])['threshold']
        directory = root/'review'/search/fold/method
        pools[method] = json.loads((directory/(field+'.proposals.json')).read_text())
        reviews[method] = json.loads((directory/(field+'.json')).read_text())['results']
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    path = tmp_path/'details.json.gz'
    result = map_evidence.inspect_maps(image,truth,ref,scores,thresholds,pools,methods[0],methods[1:],path)
    assert sha256(path)==result['details']
    with gzip.open(path,'rt') as stream:
        records = json.load(stream)
    for method in methods:
        assert records['methods'][method]['review']['results']==reviews[method]
        expected = json.loads(jobs[method]['receipt'])['fields'][field]
        assert expected.items()<=result['methods'][method].items()
    assert len(records['methods']['W']['profiles'])==len(ref['ids'])


def test_overlapping_cores_match_the_original_tokens_and_independent_point_scores(tmp_path):
    from nomad_harness import grid_features
    from nomad_harness.encoder import CHANNELS, CORE, interpolate_points, open_cache, tile_origins
    from nomad_harness.methods import _native
    from nomad_harness.model_state import load_fitted
    root = ROOT/'.nomad/inner01'
    if not (root/'grid-actions/plan.json').exists():
        pytest.skip('Requires registered overlap experiment on real acquisitions')
    config = json.loads((root/'config.json').read_text())
    work = json.loads((root/'grid-actions/plan.json').read_text())
    trial = next(item for item in work if 'overlap' in item['questions'])
    fold = sorted(trial['folds'])[0]
    field = trial['folds'][fold][0]
    image,_,pitch = study_field(field,Path(config['data_root']))
    original,_ = open_cache(config['encoder_cache'],image,config['encoder_identity'])
    directory = root/'grid'/'features'
    stride = trial['stride']
    tokens,_ = grid_inference.read_grid(config,directory,image,0,stride)
    starts = grid_features.origins(image.shape,0,stride)
    for i,origin in enumerate(tile_origins(image.shape)):
        np.testing.assert_array_equal(original[i],tokens[starts.index(origin)])
    head = load_fitted(root/'objects'/(trial['parent_heads'][fold]+'.npz'),'study')
    scores,meta = grid_inference.predict(config,directory,image,pitch,head,trial,'overlap')
    native = _native(image,pitch,'W')
    assert len(head.scaler.scale_)==CHANNELS+native.shape[2]
    for row,col in [(0,0),(stride-1,CORE),(stride,stride),(CORE-1,CORE-1),(CORE,CORE),
                    (image.shape[0]-1,image.shape[1]-1)]:
        predictions = []
        for i,(y,x) in enumerate(starts):
            if y<=row<y+CORE and x<=col<x+CORE:
                observed = interpolate_points(tokens[i],[row-y],[col-x])[0]
                features = np.concatenate([native[row,col],observed])
                values = (features-head.scaler.mean_)/head.scaler.scale_
                predictions.append(values@head.head.coef_[0]+head.head.intercept_[0])
        assert len(predictions)==(1+(row>=stride))*(1+(col>=stride))
        np.testing.assert_allclose(scores[row,col],np.mean(predictions),rtol=1e-5,atol=1e-5)
    (tmp_path/'objects').mkdir()
    meta['artifact'] = grid_inference.save_map(tmp_path,tmp_path,field,scores)
    np.testing.assert_array_equal(scores,grid_inference.verified_score(tmp_path,field,meta))
    with pytest.raises(ValueError,match='Changed intervention predictions'):
        grid_inference.verified_score(tmp_path,field,dict(meta,score_bytes=meta['artifact']))
