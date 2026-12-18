import numpy as np
import pytest

from nomad_harness.data import ROOT
from nomad_harness.methods import fit, predict, sample_rows
from nomad_harness.model_state import load_fitted, save_fitted
from nomad_harness.provenance import runtime_identity, verify_runtime


@pytest.mark.parametrize('method', ['L', 'W', 'E', 'W+E', 'B-local', 'W-no500'])
def test_numeric_fitted_state_roundtrip(tmp_path, method):
    import json
    archive = ROOT/'artifacts/reports/native02'
    if method in ('E', 'W+E', 'L', 'W'):
        receipts = json.loads((archive/'receipts.json').read_text())
        receipt = receipts[f'native/T01/T01/{method}/0']
        fitted = load_fitted(archive/'fitted-state'/(receipt['fitted_state_hash']+'.npz'), 'study')
    else:
        from nomad_harness.methods import features_dim
        x = np.eye(features_dim(method, 'study'))
        fitted = fit([(x, np.arange(len(x)) % 2)], method)
    path = tmp_path / 'state.npz'
    save_fitted(path, fitted)
    restored = load_fitted(path, 'study')
    points = np.eye(fitted.head.n_features_in_)
    np.testing.assert_array_equal(fitted.head.decision_function(fitted.scaler.transform(points)),
                                  restored.head.decision_function(restored.scaler.transform(points)))


def test_reject_invalid_fitted_state(tmp_path):
    path = tmp_path / 'bad.npz'
    np.savez(path, method=np.array('W'), coefficients=np.array([float('nan')]))
    with pytest.raises(ValueError, match='members'):
        load_fitted(path, 'study')


def test_runtime_identity_detects_changed_source():
    identity = runtime_identity()
    verify_runtime(identity)
    identity['files']['src/nomad_harness/worker.py'] = 'changed'
    with pytest.raises(ValueError, match='runtime changed'):
        verify_runtime(identity)


@pytest.mark.parametrize('fault', ['zero_scale', 'nan_coefficient', 'wrong_dimension'])
def test_reject_malformed_numeric_state(tmp_path, fault):
    path = tmp_path / 'invalid.npz'
    arrays = dict(method=np.array('W'), mean=np.zeros(9), scale=np.ones(9),
                  coefficients=np.zeros((1, 9)), intercept=np.zeros(1), iterations=np.ones(1, dtype=int))
    if fault == 'zero_scale': arrays['scale'][0] = 0
    if fault == 'nan_coefficient': arrays['coefficients'][0, 0] = np.nan
    if fault == 'wrong_dimension': arrays['mean'] = np.zeros(8)
    np.savez(path, **arrays)
    with pytest.raises(ValueError):
        load_fitted(path, 'study')
