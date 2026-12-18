"""Geometric replay from genuine committed predictions. No contacts or drawings."""
from collections import Counter
import gzip
import json

import numpy as np
import pytest

from interplane import curved_routes, directional_gaps, route_match
from nomad_harness import directional_filter
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256
from test_frontier_models import _product


def _registration(trial):
    if not (PUBLIC/trial/'results.json').is_file() or not (PRIVATE/trial/'ledger.sqlite').is_file():
        pytest.skip('Requires published local prediction jobs')
    return read(PUBLIC/trial/'registration.json')


def _prediction(field,grid):
    reg = _registration('curved-route-opportunity')
    source = _registration(reg['design']['source_trial'])
    assert digest(source)==reg['design']['panel']
    fold = MARKED[field]['group']
    entry = reg['inputs'][field][grid]
    archive,packet = _product(reg,'predict',fold,field+'-'+grid,'record.json.gz')
    score,prior = _product(source,'predict',fold,field,grid+'-late.npy')
    assert packet['input']==digest(entry) and packet['sha256']==sha256(archive)
    assert digest(prior)==entry['prediction'] and sha256(score)==entry['map']
    pool = json.loads(gzip.decompress(archive.read_bytes()))
    assert pool['receipt']==packet['geometry'] and pool['threshold']==entry['threshold']
    return pool,np.load(score,allow_pickle=False,mmap_mode='r')>=entry['threshold']


@pytest.mark.parametrize('field',sorted(MARKED))
@pytest.mark.parametrize('grid',GRIDS)
def test_frozen_direction_and_native_support(field,grid):
    pool,mask = _prediction(field,grid)
    scale = directional_filter._IMAGE_SIGMA_NM
    rows,summary = route_match.match(pool,mask,scale_nm=scale)
    directional_gaps._verify(summary)
    assert summary['geometry']==pool['receipt']
    assert summary['competing']==len(rows)==pool['competing']
    catalogue = [(k,l) for k,p in enumerate(pool['pairs'])
                 for l,t in enumerate(p['trials']) if not t['reason']]
    assert [(row['pair_index'],row['trial_index']) for row in rows]==catalogue
    tips = np.asarray(pool['tips'])
    pitch = pool['pitch_nm']
    retained,excluded,losses = [],Counter(),Counter()
    for ordinal,row in enumerate(rows):
        pair = pool['pairs'][row['pair_index']]
        trial = pair['trials'][row['trial_index']]
        assert row['index']==ordinal and row['ends']==pair['ends']
        assert row['sag_pixels']==trial['sag_pixels']
        a,b = tips[pair['ends']]
        left,right = curved_routes._mirror(a,b,trial['sag_pixels'])
        steps = [np.diff(path,axis=0) for path in (left,right)]
        assert np.array_equal(steps[0],steps[1][::-1])
        for path,delta in zip((left,right),steps,strict=True):
            assert np.array_equal(path[[0,-1]],[a,b])
            assert np.linalg.norm(delta,axis=1).sum()*pitch==pytest.approx(trial['length_nm'])
        assert trial['counts'][0]==trial['counts'][1]
        assert trial['area_nm2']==trial['counts'][0]*pitch**2
        shared = set(trial['added'][0])&set(trial['added'][1])
        # Compare the analytic tangent rays at the same tip, over one scale
        # measured along the chord, independently of the digital first step.
        slope = 4*trial['sag_pixels']/np.linalg.norm(b-a)
        reason = None
        if 2*slope*scale>pitch:
            reason = 'endpoint_tangent'
        elif min(row['support'])==0:
            reason = 'empty_support'
        elif row['support'][0]!=row['support'][1]:
            reason = 'unequal_support'
        assert row['reason']==reason
        if reason:
            excluded[reason]+=1
            assert row['parts'] is None
        for side,path in enumerate((left,right)):
            flat = np.ravel_multi_index(path.T,mask.shape)
            assert flat[~mask[tuple(path.T)]].tolist()==trial['added'][side]
            locations = []
            for i,site in enumerate(flat):
                if mask.flat[site]:
                    continue
                losses['added_locations']+=1
                if site in shared:
                    losses['shared_locations']+=1
                elif min(np.linalg.norm(path[i]-tip) for tip in (a,b))*pitch<=scale:
                    losses['endpoint_locations']+=1
                else:
                    locations.append(i)
            assert row['positions'][side]==locations and row['support'][side]==len(locations)
            original = np.asarray(trial['added'][side])[row['added_positions'][side]]
            assert np.array_equal(original,flat[locations])
            if reason:
                losses['filtered_locations']+=len(locations)
            else:
                pixels,secants = row['parts'][side]
                assert np.array_equal(pixels,path[locations])
                indices = np.asarray(locations)
                assert np.array_equal(secants,path[indices+1]-path[indices-1])
                retained.extend(flat[locations])
    assert Counter(summary['excluded'])==excluded
    assert summary['eligible']==len(rows)-sum(excluded.values())
    assert summary['locations']==len(retained) and summary['unique_locations']==len(set(retained))
    for key in ('added_locations','shared_locations','endpoint_locations','filtered_locations'):
        assert summary[key]==losses[key]
