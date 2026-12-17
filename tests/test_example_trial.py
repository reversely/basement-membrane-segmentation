"""Verify rank probabilities with existing measurements. No head refits or predictions."""
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from nomad_harness.data import ROOT, study_field
from nomad_harness.example_trial import _parent, _partition, fit, paired_weights, predict
from nomad_harness.methods import sample_indices


def _records():
    return {v['fold']:v for key,v in json.loads(
        (ROOT/'artifacts'/'reports'/'inner01'/'inner-receipts.json').read_text()).items()
        if key.startswith('inner/T28/') and v['method']=='W+E'}


def test_exact_training_folds_and_arm_boundary(tmp_path):
    parents = _records()
    assert len(parents) == 4
    for fold, receipt in parents.items():
        assert _partition('T28', fold) == (receipt['train_fields'], receipt['validation_fields'])
    with pytest.raises(ValueError, match='distinct'):
        _partition('T28','T28')
    with pytest.raises(ValueError, match='arm'):
        fit(dict(scope='development'),'T28','T01','uniform',0,None,tmp_path,print)
    with pytest.raises(ValueError, match='development'):
        predict({},'T28',tmp_path,None,tmp_path)


def test_matching_archived_heads():
    directory = ROOT/'.nomad'/'inner01'/'objects'
    if not directory.exists():
        pytest.skip('Requires saved study heads')
    for fold, r in _records().items():
        state = directory/(r['fitted_state_hash']+'.npz')
        model, digest = _parent(dict(parent_heads={fold:state}), fold)
        assert digest == r['fitted_state_hash'] and model.method == 'W+E'


def test_exact_pair_probabilities_on_saved_scores():
    # This arithmetic test reads an existing score map. The fit itself uses
    # only its own training rows and corresponding parent head.
    run = ROOT/'.nomad'/'inner01'
    if not (run/'ledger.sqlite').exists():
        pytest.skip('Requires local archived scores')
    db = sqlite3.connect((run/'ledger.sqlite').as_uri()+'?mode=ro', uri=True)
    try:
        digest, = db.execute("SELECT artifact_hash FROM jobs WHERE key=? AND state='committed'",
                             ('inner/T28/T24/W+E/0',)).fetchone()
    finally:
        db.close()
    data = Path(json.loads((run/'config.json').read_text())['data_root'])
    field, = _records()['T24']['validation_fields']
    _, truth, _ = study_field(field, data)
    seed = int(field[1:])
    indices = sample_indices(truth,'study',seed)
    painted = truth.ravel()[indices]
    with np.load(run/'objects'/(digest+'.npz'), allow_pickle=False) as maps:
        scores = maps[field].ravel()[indices]
    arms, summary = paired_weights(scores, painted, seed)
    json.dumps(summary, allow_nan=False)
    other, again = paired_weights(scores, painted, seed)
    assert again == summary
    unmarked = scores[~painted]
    # Count the ordered pairs in which each row wins outright or shares a tie.
    exact = [(2*np.count_nonzero(unmarked < s) + np.count_nonzero(unmarked == s))/len(unmarked)
             for s in unmarked]
    np.testing.assert_array_equal(arms['hard'][~painted], exact)
    for name,w in arms.items():
        np.testing.assert_array_equal(w,other[name])
        np.testing.assert_array_equal(np.sort(w[~painted]),np.sort(exact))
        assert (w[painted] == 1).all() and (w > 0).all() and w.sum() == len(scores)
    assert summary['weighted_mean_logit'] > summary['mean_logit']
    assert summary['changed_rows'] > 0
    with pytest.raises(ValueError, match='both classes'):
        paired_weights(scores[painted], painted[painted], seed)
