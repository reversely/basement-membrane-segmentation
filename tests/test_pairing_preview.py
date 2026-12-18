"""Check the signed pairing labels before release and genuine native masks after release."""
from pathlib import Path

import numpy as np
import pytest

from interplane import paired_assessment, pairing_preview
from nomad_harness import image_progress as images
from nomad_harness.data import MANIFEST, MARKED, ROOT, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, read, sha256


NAME = 'five-depth-pairing'


def test_registered_grid_schedule_and_map_only():
    reg = read(PUBLIC/NAME/'registration.json')
    field = next(iter(MARKED))
    outside = next(f for f in MANIFEST['fields'] if f not in MARKED)
    for pair in reg['schedules']:
        for grid in GRIDS:
            prefix = pair+'-'+grid+'-'
            for arm in reg['design']['arms']:
                for policy in ('deployed','matched'):
                    assert pairing_preview._request(reg,field,prefix+arm,policy) == (pair,grid,arm)
            # All of these exist as score averages, never as physical maps.
            for cell in paired_assessment.CELLS:
                with pytest.raises(PermissionError):
                    pairing_preview._request(reg,field,prefix+cell,'deployed')
    for f,label,policy in ((field,None,'deployed'), (field,'overlap-cross-ab','matched'),
                           (outside,'p1-overlap-u','deployed'), (field,'p1-overlap-u','shared')):
        with pytest.raises(PermissionError):
            pairing_preview._request(reg,f,label,policy)


def test_unpublished_or_nonlocal_pairing_never_opens_an_image():
    if (PUBLIC/NAME/'results.json').is_file() and (PRIVATE/NAME/'ledger.sqlite').is_file():
        pytest.skip('The paired study has a local release')
    for policy in ('deployed','matched'):
        with pytest.raises(PermissionError, match='published local result'):
            images.trial_overlay(ROOT,NAME,next(iter(MARKED)),True,'p1-overlap-cross-ab',policy)


@pytest.mark.parametrize('pair,group,grid,arm', [
    ('p1','T28','overlap','cross-ab'), ('p3','T40','original','shared-b'),
    ('p5','T28','original','ma'),
])
def test_native_masks_match_released_counts_and_each_policy(pair,group,grid,arm):
    if not (PUBLIC/NAME/'results.json').is_file() or not (PRIVATE/NAME/'ledger.sqlite').is_file():
        pytest.skip('Requires published schedule pairs and local prediction receipts')
    root,reg,record,identity = images._release(ROOT,NAME)
    d,r = reg['design'],record['results']
    field = next(f for f,v in MARKED.items() if v['group']==group)
    receipt,_,directory = images._receipt(root,d,identity,field,pair+'-'+field,
                                           'predict',images.score_rows(root,identity))
    path = directory/(grid+'-'+arm+'.npy')
    measured = r['observations'][pair][field][grid]['arms'][arm]
    assert receipt['products'][path.name] == measured['map'] == sha256(path)
    calibration = r['training'][pair][group]['calibration']['arms'][arm]
    assert measured['threshold'] == calibration['thresholds'][grid]
    assert measured['matched']['threshold'] == calibration['matched'][grid]['threshold']
    config = ROOT/'.nomad'/d['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the acquired field configuration')
    source = Path(read(config)['data_root'])
    if not all((source/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires the acquired field and drawing')
    raw,truth,_ = study_field(field,source)
    score = np.load(path,allow_pickle=False,mmap_mode='r')
    stride = max(1,(len(raw)+511)//512)
    view = np.s_[::stride,::stride]
    for policy,point in [('deployed',measured),('matched',measured['matched'])]:
        mask = score >= point['threshold']
        counts = (int(truth.sum()),int(mask.sum()),int((mask & truth).sum()))
        assert counts == tuple(point['whole'][k] for k in ('painted','predicted','intersection'))
        selected,marks = mask[view],truth[view]
        expected = np.repeat(raw[view][...,None],3,axis=-1)
        expected[selected & marks] = [37,230,169]
        expected[~selected & marks] = [255,162,44]
        expected[selected & ~marks] = [234,85,138]
        actual = images.trial_overlay(ROOT,NAME,field,True,pair+'-'+grid+'-'+arm,policy)
        np.testing.assert_array_equal(actual,expected)
