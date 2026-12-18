"""Check eligibility and the exact grouped sweep on real, local training observations."""
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import continuation_design, five_trial, matched_rate
from nomad_harness.cycle import PLANS
from nomad_harness.data import MARKED, study_field
from nomad_harness.match_trial import RateMatch
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


PROGRAM = PLANS/'model-investigations'


def test_all_screened_losses_are_paired_recurrent_and_negative():
    reports = list((PROGRAM/'reports').glob('*.json'))
    assert reports
    for path in reports:
        report = read(path)
        s = continuation_design.screen(PROGRAM,report['trial'])
        assert s['eligible']==(report['method_supported'] and bool(s['recurring']))
        for k,loss in s['recurring'].items():
            assert len(loss)>=2 and all(v>0 if k.endswith('/omission_nm') else v<0 for v in loss.values())
        assert s['outcome']==report['outcome']


def test_sweep_matches_brute_force_on_training_observations_with_unequal_regions():
    name = 'five-course-weighting'
    if not (PRIVATE/name/'ledger.sqlite').exists():
        pytest.skip('Requires local five-region models and the original fields')
    d,root,config,benchmark,_ = five_trial.setup(name)
    worker = five_trial.Comparison(d,root,config,benchmark)
    op = RateMatch(dict(d,source_trial=name),worker,read(PUBLIC/name/'results.json')['results'])
    op.load()
    # Compare observed logits on a small stratified subset of this model's own training images.
    fold = 'T40'
    scores,masks,groups = {},{},{}
    for f in worker.folds[fold]['train']:
        g = MARKED[f]['group']
        if g not in ('T24','T32'):
            continue
        _,mask,_ = study_field(f,Path(config['data_root']))
        values,_ = worker.scores(fold,'linear',f,True)
        idx = np.r_[np.flatnonzero(mask)[:24],np.flatnonzero(~mask)[:45]]
        scores[f] = values['overlap'].ravel()[idx]
        masks[f],groups[f] = mask.ravel()[idx],g
    assert len(set(groups.values()))==2 and len(groups)==3
    levels = np.unique(np.concatenate(list(scores.values())))
    candidates = [(cut,matched_rate.at_cutoff(scores,masks,groups,cut)) for cut in levels]
    reference = worker.fits[fold,'linear'][1]
    assert reference['train_fields']==worker.folds[fold]['train']
    original = op.result['fits'][fold]['linear']['calibration']['thresholds']['overlap']
    target_rates = matched_rate.at_cutoff(scores,masks,groups,original)
    assert target_rates['precision'] is not None
    for objective in ('precision','recall'):
        target = target_rates[objective]
        result = matched_rate.choose(scores,masks,groups,objective,target)
        expected = [r for r in candidates if r[1][objective] is not None]
        minimum = min(abs(x[objective]-target) for _,x in expected)
        tied = [(cut,x['dice']) for cut,x in expected if abs(x[objective]-target)<=minimum+1e-12]
        best = max(d for _,d in tied)
        assert result['threshold']==max(c for c,dice in tied if dice>=best-1e-12)
