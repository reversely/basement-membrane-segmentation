"""Real late projections and independent, released marked-chain inventories only."""
from pathlib import Path

import numpy as np
import pytest

from interplane import curved_routes as routes, internal_gaps, interruption_assessment
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, read
from test_frontier_models import _product, _release


def test_frozen_t28_competition_and_coverage():
    reg,previous = _release('five-split-depth')
    field = fold = 'T28'
    config = PRIVATE.parent/reg['design']['study']/'config.json'
    if not config.is_file() or not (PRIVATE/'late-gap-inventory'/'ledger.sqlite').is_file():
        pytest.skip('Requires original development inventories')
    root = Path(read(config)['data_root'])
    if not all((root/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires original T28 acquired pixels')
    pools = {}
    for grid in GRIDS:
        path,record = _product(reg,'predict',fold,'late-'+field,grid+'.npy')
        score = np.load(path,mmap_mode='r',allow_pickle=False)
        cutoff = record['thresholds'][grid]
        pitch = MARKED[field]['image']['axis_i_step_nm']
        pool = pools[grid] = routes.geometry(score,cutoff,pitch,field=field,fold=fold,grid=grid)
        tips = np.asarray(pool['tips'])
        mask = (score>=cutoff).ravel()
        assert len(pool['pairs'])+pool['outside']==len(tips)*(len(tips)-1)//2
        assert pool['competing']>0
        for pair in pool['pairs']:
            a,b = tips[pair['ends']]
            for trial in pair['trials']:
                sag = trial['sag_pixels']
                assert 8*sag*pitch/pair['chord_nm']**2<=1/routes.MIN_RADIUS
                assert sag*pitch<=routes.CORRIDOR
                if trial['reason']:
                    continue
                left,right = routes._mirror(a,b,sag)
                assert np.array_equal(left+right[::-1],np.broadcast_to(a+b,left.shape))
                assert len(set(trial['counts']))==1
                assert set(trial['added'][0])!=set(trial['added'][1])
                for path,added in zip((left,right),trial['added'],strict=True):
                    steps = np.diff(path,axis=0)
                    assert np.all(abs(steps).max(axis=1)==1)
                    assert np.linalg.norm(steps,axis=1).sum()*pitch==pytest.approx(trial['length_nm'])
                    ids = np.ravel_multi_index(path.T,score.shape)
                    assert added==ids[~mask[ids]].tolist()
                    assert trial['area_nm2']==len(added)*pitch**2
    ref = internal_gaps.reference(field,root)
    records = {}
    for grid in GRIDS:
        inventory,_ = interruption_assessment._inventory(previous,field,grid)
        row = records[grid] = routes.coverage(pools[grid],ref,inventory)
        assert row['spans']==inventory['distinct_bounded_spans']
        assert row['differential_sites']<=row['reached_sites']<=row['internal_sites']
        assert row['competing']==sum(row['budgets'].values())
        print(grid,row['nearby'],row['competing'],row['reached_spans'],row['differential_sites'])
    with pytest.raises(ValueError,match='grid'):
        routes.coverage(pools['original'],ref,inventory)
    with pytest.raises(ValueError,match='every marked'):
        routes.summarize({field:records})
