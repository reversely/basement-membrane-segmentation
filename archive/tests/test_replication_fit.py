"""Replay committed controls and real training rows. No optimization or trial dispatch."""
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from nomad_harness import loss_fitting, loss_inputs, matrix_trial, methods, replication_fit, site_measure
from nomad_harness.cycle import PLANS
from nomad_harness.data import MARKED, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


ROOT = PLANS/'model-investigations'
PARENT = 'five-nonlinear-head'


@pytest.fixture(scope='module')
def released():
    job,d = site_measure.actual(ROOT,PARENT)
    if not all((PRIVATE/name/'ledger.sqlite').is_file() for name in (PARENT,d['source_trial'],d['measure_from'])):
        pytest.skip('Requires the original nonlinear, decoded loss and foreground checkpoints')
    data = loss_inputs.Inputs(PARENT)
    result = read(PUBLIC/job['name']/'results.json')
    assert result['registration'] == job['registration'] and digest(result['results']) == result['result_digest']
    prior = d['measure_from']
    trial = loss_fitting.NumericTrial(prior,read(PUBLIC/prior/'registration.json'))
    proofs = read(PUBLIC/job['name']/'provenance.json')
    db = sqlite3.connect((PRIVATE/prior/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        foreground = {}
        for r in db.execute("SELECT * FROM jobs WHERE phase='fit' AND state='committed'"):
            assert r['artifact_hash'] == proofs['receipts'][r['key']]
            foreground[r['fold']] = trial.validated(r)
    finally:
        db.close()
    patched = read(ROOT/'implementations'/PARENT/'submission.json')['patch']
    decoded = matrix_trial.committed(d['source_trial'],{'decode'})
    return data,trial,patched,foreground,decoded,result['results']


def test_verified_draw_reconstructs_three_registered_controls_and_reference(released):
    data,trial,patch,foreground,decoded,result = released
    g = next(iter(sorted(data.folds)))
    reference = data.committed['fit',g,data.arm]
    offsets = {s['seed'] - int(f[1:]) for f,s in result['samples'].items()}
    assert len(offsets) == 1
    draw = dict(offset=data.design['seed_offset'], initialization=reference[1]['seed'], foreground=offsets.pop())
    training = replication_fit.Training(data,draw,patch,None,trial)
    rows = training.rows(g)
    fits = dict(unchanged=decoded['decode',g,'unchanged'], centerline=decoded['decode',g,'penalty'],
                foreground=foreground[g])
    proof = replication_fit.verify_training(rows.proof, reference, fits, patch, trial.design['revision'])
    assert proof['states']['unchanged'] == proof['states']['reference']
    assert proof['states']['foreground'] == result['fits'][g]['fitted_state_hash']
    assert proof['penalties']['centerline'] != proof['penalties']['foreground']
    assert proof['draw'] == draw and proof['coordinate_digest'] == data.folds[g]['coordinate_digest']
    assert set(proof['support']) == {f for f,r in MARKED.items() if r['group']!=g}
    for arm,(_,receipt) in fits.items():
        inputs = replication_fit._ObjectiveInputs(rows,reference,arm)
        batch,scaler,model,details = inputs.training(g)
        assert all(receipt[k]==v for k,v in details.items())
        assert np.array_equal(scaler.mean_,model['mean']) and np.array_equal(scaler.scale_,model['scale'])
        assert all(np.shares_memory(rows.common[k], batch[k]) for k in rows.common)
        assert len(batch['skeleton']) == sum(v['count'] for v in proof['support'].values())
        assert inputs.committed['fit',g,data.arm] == reference
    for f,s in proof['support'].items():
        assert s == result['samples'][f]
        positions = rows.positions
        common = np.intersect1d(positions[f+'_centerline'],positions[f+'_foreground'])
        assert len(common) == s['shared']
        assert len(positions[f+'_examples']) == proof['samples'][f]['count']
    with pytest.raises(ValueError, match='support'):
        replication_fit.verify_training(rows.proof, reference, dict(fits, foreground=fits['centerline']),
                                        patch, trial.design['revision'])
    with pytest.raises(ValueError, match='Only an eligible'):
        replication_fit._drawing(data,g,data.folds[g]['test'][0],draw)
    with pytest.raises(ValueError, match='three'):
        replication_fit.verify_training(rows.proof,reference,{'foreground':foreground[g]},patch,trial.design['revision'])


def test_independent_seed_and_sampling_offset_match_a_real_recorded_redraw(released):
    data,*_ = released
    name = 'nonlinear-head-repeat'
    if not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires the previously completed nonlinear development redraw')
    trial = matrix_trial.committed(name,{'fit'})
    receipt = next(r for (_,_,arm),(_,r) in trial.items() if arm == data.arm)
    assert receipt['seed'] != receipt['seed_offset']
    positions = {}
    for f in receipt['train_fields']:
        _,mask,_ = study_field(f,Path(data.config['data_root']))
        positions[f] = methods.sample_indices(mask,'study',int(f[1:])+receipt['seed_offset']).tolist()
    assert digest(positions) == receipt['coordinate_digest']
    order = replication_fit.schedule(receipt['seed'],sum(map(len, positions.values())))
    assert all(receipt[k] == value for k,value in order.items())
