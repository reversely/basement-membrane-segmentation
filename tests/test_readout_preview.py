"""Only acquired fields and signed training products may supply the research reader."""
from pathlib import Path

import numpy as np
import pytest

from interplane import field_design, spatial_design
from nomad_harness import image_progress as images
from nomad_harness.cycle_records import PROGRAMS, ordered_programs
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256


def designs():
    _,items = spatial_design.specification(PROGRAMS/'spatial-readout')
    centers = [field_design.specification(p)[2] for p,plan in ordered_programs()
               if field_design.BRANCH in plan['policy'].get('experiments',{})]
    return [items[spatial_design.MAIN],*centers]


def test_registered_readers_and_publication_barrier():
    assert {item['operator'] for item in designs()}==set(images.READOUTS)
    for spec in designs():
        name = spec['trial']
        assert spec['operator'] in images.OVERLAP_OPERATORS
        for a in [spec['primary'],*spec['controls']]:
            assert images.prediction_method(spec,a,'T28')=='T28'
        if not (PUBLIC/name/'results.json').is_file() or not (PRIVATE/name/'ledger.sqlite').is_file():
            for policy in ('deployed','matched'):
                with pytest.raises(PermissionError,match='published local result'):
                    images.trial_overlay(ROOT,name,'T28',True,'overlap-'+spec['primary'],policy)


@pytest.mark.parametrize('spec',designs(),ids=lambda row:row['trial'])
def test_readout_preview_follows_evaluation_and_registered_calibration(spec):
    name = spec['trial']
    if not (PUBLIC/name/'results.json').is_file() or not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires the released native readout maps and their local ledger')
    root,reg,release,identity = images._release(ROOT,name)
    d,r = reg['design'],release['results']
    assert r['barrier']==digest(r['predictions'])
    config = ROOT/'.nomad'/d['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the local study configuration')
    data = Path(read(config)['data_root'])
    spatial = d['operator']==images.SPATIAL
    fields = [next(f for f,m in MARKED.items() if m['group']==d['fold'])] if spatial else []
    fields.append(next(f for f,m in MARKED.items() if m['group']!=d.get('fold')))
    for field in fields:
        if not all((data/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
            pytest.skip('Requires the acquired source and drawing')
        raw,truth,_ = study_field(field,data)
        stride = max(1,(len(raw)+511)//512)
        marks = truth[::stride,::stride]
        for grid in d['grids']:
            row = r['evaluations'][field][grid]
            for arm in d['arms']:
                label = grid+'-'+arm
                method,file = images.candidate_format(d,release,label)
                receipt,_,directory = images.prediction_receipt(root,d,identity,field,method)
                assert receipt['products'][file]==row['products'][arm]['map']==sha256(directory/file)
                score = np.load(directory/file,mmap_mode='r',allow_pickle=False)
                thresholds = {'deployed':row['thresholds'][label]}
                if spatial:
                    thresholds['matched'] = row['matched'][arm]['threshold']
                for policy,threshold in thresholds.items():
                    mask = score[::stride,::stride]>=threshold
                    expected = np.repeat(raw[::stride,::stride,None],3,axis=-1)
                    expected[mask&marks] = [37,230,169]
                    expected[~mask&marks] = [255,162,44]
                    expected[mask&~marks] = [234,85,138]
                    actual = images.trial_overlay(ROOT,name,field,True,label,policy)
                    np.testing.assert_array_equal(actual,expected)
        with pytest.raises(PermissionError):
            images.trial_overlay(ROOT,name,field,True,r['candidate'],'shared' if spatial else 'matched')
