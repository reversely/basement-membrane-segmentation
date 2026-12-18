"""Read genuine equal-area artifacts. Decoding must preserve the last tied pixel."""
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from interplane import allocation_preview, axis_budget
from nomad_harness import image_progress
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


NAME = 'five-axis-budget'


def test_published_masks_have_an_unambiguous_url():
    design = read(PUBLIC/NAME/'design.json')
    options = allocation_preview.selections()
    assert len(options)==len(design['grids'])*len(design['arms'])*len(design['settings']['budgets'])
    for label,(grid,arm,level) in options.items():
        assert grid in design['grids'] and arm in design['arms'] and level in design['settings']['budgets']
        assert label==f'{grid}-{arm}-{int(100*Fraction(level))}'
    if not (PRIVATE/NAME/'ledger.sqlite').is_file() or not (PUBLIC/NAME/'results.json').is_file():
        with pytest.raises(PermissionError,match='published local result'):
            image_progress.trial_overlay(ROOT,NAME,next(iter(MARKED)),True,next(iter(options)))


def test_packed_selection_is_the_displayed_selection():
    if not (PRIVATE/NAME/'ledger.sqlite').is_file() or not (PUBLIC/NAME/'results.json').is_file():
        pytest.skip('Requires the released masks and their original ledger')
    root,reg,record,identity = image_progress._release(ROOT,NAME)
    config = ROOT/'.nomad'/reg['design']['study']/'config.json'
    if not config.exists():
        pytest.skip('Requires the local study')
    data = Path(read(config)['data_root'])
    r = record['results']
    # Select a real split tie if the study produced one.
    margins = [(v['tied']-v['taken'],f,g,arm,b)
               for f,fields in r['predictions'].items() for g,packet in fields.items()
               for b,entry in packet['budgets'].items() for arm,v in entry['arms'].items()]
    _,field,_,_,_ = max(margins)
    if not all((data/MARKED[field][k]['path']).exists() for k in ('image','drawing')):
        pytest.skip('Requires the original acquisition and its drawing')
    raw,truth,_ = study_field(field,data)
    stride = max(1,(len(raw)+511)//512)
    sub = np.s_[::stride,::stride]
    for label,(grid,arm,b) in allocation_preview.selections().items():
        row = r['evaluations'][field][grid]['budgets'][b]['arms'][arm]
        mask,counts = allocation_preview.selection(root,reg,record,identity,field,label,'deployed')
        assert axis_budget._hash(mask)==row['mask_sha256']
        assert counts[field]==row['whole'] and mask.sum()==row['whole']['predicted']
        expected = np.repeat(raw[sub][...,None],3,axis=-1)
        expected[(mask&truth)[sub]] = [37,230,169]
        expected[(mask&~truth)[sub]] = [234,85,138]
        expected[(~mask&truth)[sub]] = [255,162,44]
        assert np.array_equal(image_progress.trial_overlay(ROOT,NAME,field,True,label),expected)
    for label,policy in [('overlap-mean','deployed'),('overlap-mean-100','matched'),(None,'deployed')]:
        with pytest.raises(PermissionError):
            image_progress.trial_overlay(ROOT,NAME,field,True,label,policy)
