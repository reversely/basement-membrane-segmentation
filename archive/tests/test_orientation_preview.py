"""Inspect the six signed native orientation products and two cutoff policies."""
from pathlib import Path

import numpy as np
import pytest

from interplane import orientation_design as design
from nomad_harness import image_progress as images
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256

NAME = 'five-axis-exchange'


def test_registered_native_views_and_publication_barrier():
    reg = read(PUBLIC/NAME/'registration.json')
    d = reg['design']
    assert d==design.authorized(design.PROGRAMS/d['cycle'])
    assert d['operator']==images.ORIENTATION and images.ORIENTATION in images.OVERLAP_OPERATORS
    for g,v in reg['inputs'].items():
        for f in v['test']:
            assert MARKED[f]['group']==g and f not in v['train']
            for a in d['arms']:
                assert images.prediction_method(d,a,f)==f
    if not (PUBLIC/NAME/'results.json').is_file() or not (PRIVATE/NAME/'ledger.sqlite').is_file():
        for policy in ('deployed','shared'):
            with pytest.raises(PermissionError,match='published local result'):
                images.trial_overlay(ROOT,NAME,next(iter(MARKED)),True,policy=policy)


def test_published_view_matches_frozen_scores_and_decisions():
    if not (PUBLIC/NAME/'results.json').is_file() or not (PRIVATE/NAME/'ledger.sqlite').is_file():
        pytest.skip('Requires the genuine published orientation maps and local ledger')
    root,reg,release,identity = images._release(ROOT,NAME)
    d,r = reg['design'],release['results']
    field = next(iter(MARKED))
    config = ROOT/'.nomad'/d['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the local study configuration')
    data = Path(read(config)['data_root'])
    if not all((data/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires the original field and its drawing')
    raw,truth,_ = study_field(field,data)
    assert identity==digest(reg) and r['barrier']==digest(r['predictions'])
    assert r['prediction_met']==all(r['checks'].values())
    for grid in d['grids']:
        for arm in d['arms']:
            label = grid+'-'+arm
            method,file = images.candidate_format(d,release,label)
            receipt,_,directory = images.prediction_receipt(root,d,identity,field,method)
            assert receipt['products'][file]==sha256(directory/file)
            score = np.load(directory/file,mmap_mode='r',allow_pickle=False)
            state = r['evaluations'][field][grid]
            for policy,threshold in [('deployed',state['thresholds'][label]),('shared',state['shared'][arm]['threshold'])]:
                stride = max(1,(len(raw)+511)//512)
                mask = score[::stride,::stride]>=threshold
                marks = truth[::stride,::stride]
                expected = np.repeat(raw[::stride,::stride,None],3,axis=-1)
                expected[mask&marks] = [37,230,169]
                expected[~mask&marks] = [255,162,44]
                expected[mask&~marks] = [234,85,138]
                actual = images.trial_overlay(ROOT,NAME,field,True,arm=label,policy=policy)
                np.testing.assert_array_equal(actual,expected)
    with pytest.raises(PermissionError):
        images.trial_overlay(ROOT,NAME,field,True,arm=r['reference'])
    with pytest.raises(PermissionError):
        images.trial_overlay(ROOT,NAME,field,True,policy='matched')
