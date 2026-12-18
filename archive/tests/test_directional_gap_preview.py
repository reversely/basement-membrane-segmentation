"""Public registration, publication barrier and genuine native gap overlays."""
from pathlib import Path

import numpy as np
import pytest

from interplane import interruption_assessment, interruption_design
from nomad_harness import image_progress as images
from nomad_harness.data import GROUPS, MARKED, ROOT, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.metrics import binary_metrics
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256


@pytest.fixture(scope='module')
def registration():
    folder = PUBLIC/'five-directional-gaps'
    if not (folder/'registration.json').is_file():
        pytest.skip('Requires the signed gap registration')
    reg = read(folder/'registration.json')
    assert reg['design']==read(folder/'design.json')
    assert reg['design']['proposal']==folder.name
    return reg


def test_registered_gap_options_preserve_both_grids(registration):
    design = registration['design']
    assert design['operator']==images.DIRECTIONAL_GAPS==interruption_design.OPERATOR
    assert design['operator'] not in images.OVERLAP_OPERATORS
    assert images._gap_arms(design)=={
        key(arm,grid):(grid,arm) for grid in GRIDS for arm in interruption_assessment.ARMS}
    assert set(registration['inputs'])==set(GROUPS)
    for fold,split in registration['inputs'].items():
        assert set(split['test'])=={f for f in MARKED if MARKED[f]['group']==fold}
        assert set(split['train'])==set(MARKED)-set(split['test'])
        for field in split['test']:
            for arm in design['arms']:
                assert images.prediction_method(design,arm,field)==field


def test_no_gap_image_before_publication(registration):
    design = registration['design']
    trial = design['proposal']
    if (PUBLIC/trial/'results.json').is_file():
        pytest.skip('Gap comparison already published')
    assert images.directional_gap_preview_fields(ROOT,trial)=={}
    assert all(card['trial']!=trial for card in images.trial_previews(ROOT).values())
    for label in (None,*images._gap_arms(design)):
        with pytest.raises(PermissionError,match='published local result'):
            images.trial_overlay(ROOT,trial,design['target'],True,arm=label)


def test_released_gap_previews_use_the_exact_deployed_products(registration):
    design = registration['design']
    trial = design['proposal']
    if not (PUBLIC/trial/'results.json').is_file() or not (PRIVATE/trial/'ledger.sqlite').is_file():
        pytest.skip('Awaiting the genuine gap release and local trial ledger')
    field = design['target']
    fold = MARKED[field]['group']
    config = ROOT/'.nomad'/design['study']/'config.json'
    if not config.is_file():
        pytest.skip('Original study configuration unavailable')
    data = Path(read(config)['data_root'])
    if any(not (data/MARKED[field][kind]['path']).is_file() for kind in ('image','drawing')):
        pytest.skip('Original native acquisition or drawing unavailable')
    root,actual,record,identity = images.release(ROOT,trial)
    assert actual==design and identity==digest(registration)
    result = record['results']
    cards = images.directional_gap_preview_fields(ROOT,trial)
    assert set(cards)==set(MARKED)
    options = images._gap_arms(design)
    primary = key(design['primary'],'overlap')
    for card in cards.values():
        assert card['candidate']==card['arm']==primary and card['grid']=='overlap'
        assert set(card['arms'])==set(options)
    image,truth,_ = study_field(field,data)
    prediction,_,folder = images.prediction_receipt(root,design,identity,field,design['primary'])
    fit,_,_ = images._receipt(root,design,identity,field,'correction','fit',images.score_rows(root,identity,'fit'))
    assert prediction['result']==result['predictions'][field]
    assert digest(fit['result'])==prediction['result']['training']
    assert result['barrier']==digest(result['predictions'])
    for label,(grid,arm) in options.items():
        assert images.candidate_format(design,record,label)==(arm,label+'.npy')
        row = result['evaluations'][field][grid]
        cutoff = fit['result']['calibration'][grid][arm]['threshold']
        assert cutoff==row['calibration'][arm]['threshold']==row['thresholds'][label]
        assert cutoff==result['summary']['grids'][grid]['calibration'][fold][arm]['threshold']
        path = folder/(label+'.npy')
        assert sha256(path)==prediction['products'][path.name]==row['products'][arm]['map']
        mask = np.load(path,mmap_mode='r',allow_pickle=False)>=cutoff
        metrics = binary_metrics(mask,truth)
        measured = images.candidate_fields(design,record,label)
        assert set(measured)==set(MARKED)
        assert all(measured[field][k]==v for k,v in metrics.items())
        assert cards[field]['arms'][label]==dict(grid=grid,method=arm,threshold=cutoff,
            **{m:metrics[m] for m in ('dice','precision','recall')})
        stride = (len(image)+511)//512
        selected,marked = mask[::stride,::stride],truth[::stride,::stride]
        expected = np.repeat(image[::stride,::stride,None],3,axis=-1)
        expected[selected & marked] = [37,230,169]
        expected[~selected & marked] = [255,162,44]
        expected[selected & ~marked] = [234,85,138]
        np.testing.assert_array_equal(images.trial_overlay(ROOT,trial,field,True,arm=label),expected)
        if label==primary:
            np.testing.assert_array_equal(images.trial_overlay(ROOT,trial,field,True),expected)
    for unregistered in (design['primary'],'matched-'+primary):
        with pytest.raises(PermissionError):
            images.trial_overlay(ROOT,trial,field,True,arm=unregistered)
