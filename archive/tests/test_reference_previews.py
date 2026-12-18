"""Recognition overlays use genuine released field products and training cutoffs."""
from pathlib import Path

import numpy as np
import pytest

from interplane.evidence_design import OPERATORS
from nomad_harness import image_progress as images
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.metrics import binary_metrics
from nomad_harness.trial_control import PRIVATE, PUBLIC, read, sha256


def _registered(operator):
    for path in PUBLIC.glob('*/design.json'):
        design = read(path)
        if design['operator']==operator:
            yield design


def test_native_boundary_is_never_an_overlap_product():
    assert OPERATORS['references']==images.REFERENCE
    assert images.REFERENCE in images.OVERLAP_OPERATORS
    assert OPERATORS['boundaries'] not in images.OVERLAP_OPERATORS
    for design in _registered(OPERATORS['boundaries']):
        published = PUBLIC/design['proposal']/'results.json'
        if published.is_file():
            with pytest.raises(PermissionError,match='Boundary profiles'):
                images.candidate_format(design,read(published))


def test_unpublished_reference_queries_are_sealed():
    pending = [d for d in _registered(images.REFERENCE) if not (PUBLIC/d['proposal']/'results.json').is_file()]
    if not pending:
        pytest.skip('No pending registered reference comparison')
    for design in pending:
        for arm in design['arms']:
            with pytest.raises(PermissionError,match='published local result'):
                images.trial_overlay(ROOT,design['proposal'],next(iter(MARKED)),True,'overlap-'+arm)


def test_all_released_reference_previews_match_measured_pixels():
    available = [d for d in _registered(images.REFERENCE) if (PUBLIC/d['proposal']/'results.json').is_file()
                 and (PRIVATE/d['proposal']/'ledger.sqlite').is_file()]
    if not available:
        pytest.skip('Awaiting the published reference comparison and original local ledger')
    for design in available:
        name = design['proposal']
        root,registered,record,identity = images.release(ROOT,name)
        assert registered==design
        config = ROOT/'.nomad'/design['study']/'config.json'
        if not config.is_file():
            pytest.skip('Original study configuration is unavailable')
        field = sorted(MARKED)[0]
        fold = MARKED[field]['group']
        data = Path(read(config)['data_root'])
        if not (data/MARKED[field]['image']['path']).is_file():
            pytest.skip('The original study images are unavailable')
        image,truth,_ = study_field(field,data)
        result = record['results']
        query = result['queries'][field]
        assert images.candidate_format(design,record)==(design['primary'],result['candidate']+'.npy')
        for arm in design['arms']:
            key = 'overlap-'+arm
            assert images.candidate_format(design,record,key)==(arm,key+'.npy')
            fields = images.candidate_fields(design,record,key)
            assert set(fields)==set(MARKED)
            receipt,_,folder = images.prediction_receipt(root,design,identity,field,arm)
            assert receipt['result']==query
            path = folder/(key+'.npy')
            assert sha256(path)==receipt['products'][path.name]
            threshold = result['calibration'][fold][arm]['threshold']
            assert query['thresholds'][key]==result['fields'][field]['thresholds'][key]==threshold
            score = np.load(path,allow_pickle=False)
            selected = score>=threshold
            assert all(fields[field][k]==v for k,v in binary_metrics(selected,truth).items())
            stride = max(1,(image.shape[0]+511)//512)
            grid = np.s_[::stride,::stride]
            drawn,mask = truth[grid],selected[grid]
            expected = np.repeat(image[grid][...,None],3,axis=-1)
            expected[drawn & mask] = [37,230,169]
            expected[drawn & ~mask] = [255,162,44]
            expected[~drawn & mask] = [234,85,138]
            np.testing.assert_array_equal(images.trial_overlay(ROOT,name,field,True,key),expected)
        with pytest.raises(PermissionError):
            images.trial_overlay(ROOT,name,field,True,result['reference'])
