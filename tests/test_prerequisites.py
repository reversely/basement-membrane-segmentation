"""Reconstruct the source decision and the dispersion bound from real measurements."""
from fractions import Fraction

import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from interplane import (dispersion, prerequisite_cycle, prerequisite_records,
                        prerequisites, verified_panel)
from nomad_harness import frontier_weights
from nomad_harness.cycle_records import PROGRAMS, checked_result, ordered_programs
from nomad_harness.data import GROUPS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


PLANS = [p for p,r in ordered_programs() if r['policy'].get('kind')==prerequisites.KIND]


@pytest.mark.parametrize('folder',PLANS,ids=lambda p:p.name)
def test_prerequisite_authority(folder):
    plan,spec,reg,review,decision,release = prerequisites.proposal(folder)
    d = prerequisites.design(folder)
    assert d['limits']['max_fits']==0 and plan['seeds']==[d['source_trial']]
    assert prerequisite_cycle.ready(PROGRAMS/plan['policy']['predecessor'],plan)
    assert reg['design']['proposal']==d['source_trial'] and d['parent']==digest(reg)
    assert decision['decision']!='exclude' and decision['review']==d['review']==digest(review)
    assert d['outcome']==release['result_digest']
    assert prerequisite_records.describe(d,spec['settings'],release['results'])
    if d['primary']=='dispersion':
        v = review['review']
        cfg = d['settings']
        assert str(cfg['logit_width'])+' logit' in v['change']
        assert str(cfg['random_partitions'])+' prespecified random' in v['control']
        assert format(cfg['minimum_reduction'],'.0%')+' lower' in v['prerequisites']
        assert str(cfg['maximum_mean_change'])+' against' in v['prerequisites']
    else:
        assert d['settings']['target'] in review['review']['prerequisites']


def test_actual_interval_bound_covers_all_possible_single_row_moves():
    folder = next(p for p in PLANS if read(p/'plan.json')['policy']['check']['measurement']=='dispersion')
    d = prerequisites.design(folder)
    if not (PRIVATE/d['source_trial']/'ledger.sqlite').is_file():
        pytest.skip('Requires the original training rows and teacher state')
    previous,release,context = verified_panel.load(d['source_trial'])
    data = verified_panel.training(previous,context)
    width = d['settings']['logit_width']
    g = sorted(GROUPS)[0]
    f = data.folds[g]['train'][0]
    with threadpool_limits(limits=2,user_api='blas'):
        teacher,_,_ = frontier_weights._sources(data,g)
        with np.load(data.model.inputs[g,f][0]/'rows.npz',allow_pickle=False) as rows:
            rows_mask = ~rows['labels']
            weights = rows['examples'][rows_mask]
            logits = teacher.head.decision_function(teacher.scaler.transform(rows['original']))[rows_mask]
            shape = frontier_weights.MANIFEST['shape_yx']
            y,x = np.unravel_index(rows['indices'][rows_mask],shape)
    core = frontier_weights.encoder.CORE
    codes = (y//core)*((shape[1]+core-1)//core)+x//core
    r = dispersion.bounds(logits,weights,codes,width)
    expected = release['assignments'][g]['fields'][f]
    assert r['observed']/r['denominator']==expected['concentration']['parent']
    # Enumerate the actual possible neighbours independently of sorted lookup.
    changes = [np.abs(weights[np.abs(logits-s)<=width]-w).max() for s,w in zip(logits,weights,strict=True)]
    assert r['bound']/r['denominator']==sum(changes)/(2*len(changes))
    order = np.argsort(logits)
    with pytest.raises(ValueError):
        dispersion.bounds(logits[order],weights[order][::-1],codes[order],width)


@pytest.mark.parametrize('folder',PLANS,ids=lambda p:p.name)
def test_signed_prerequisite_measurements(folder):
    plan,spec,_,_,_,origin = prerequisites.proposal(folder)
    if not (folder/'registration.json').is_file():
        pytest.skip('Waiting for the prerequisite registration')
    d = prerequisites.design(folder)
    name = d['proposal']
    reg = read(PUBLIC/name/'registration.json')
    assert reg['design']==d and read(folder/'registration.json')['registration']==digest(reg)
    release = checked_result(name,digest(reg))
    if not release:
        pytest.skip('No published prerequisite measurement yet')
    r = release['results']
    ok,verdict,_,_,values = prerequisite_records.summary(d,r,origin['results'])
    assert ok==('investigate' in prerequisite_cycle.options(d,r)) and verdict and values
    if d['primary']=='dispersion':
        for g,record in r['folds'].items():
            high = Fraction(record['exact']['upper'])
            low = Fraction(record['exact']['lower'])
            assert record['ruled_out']==(low>high*(1-Fraction(str(d['settings']['minimum_reduction']))))
    if (folder/'assessment.json').is_file():
        decision = prerequisite_cycle.verified(folder,d,release)
        assert decision['assessment']['action'] in prerequisite_cycle.options(d,r)
