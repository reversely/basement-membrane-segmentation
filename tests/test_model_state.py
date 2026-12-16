import numpy as np
import pytest

from nomad_harness.data import fixture_field
from nomad_harness.methods import fit, predict, sample_rows
from nomad_harness.model_state import load_fitted, save_fitted
from nomad_harness.provenance import runtime_identity, verify_runtime


@pytest.mark.parametrize('method', ['L', 'W', 'E', 'W+E', 'B-local', 'W-no500'])
def test_numeric_fitted_state_roundtrip(tmp_path, method):
    image, mask, pitch = fixture_field('T05', (48, 48), 42)
    x, y, _ = sample_rows(image, mask, pitch, method, 'fixture', 5)
    fitted = fit([(x, y)], method)
    path = tmp_path / 'state.npz'
    save_fitted(path, fitted)
    restored = load_fitted(path, 'fixture')
    np.testing.assert_array_equal(predict(image, pitch, fitted, 'fixture'),
                                  predict(image, pitch, restored, 'fixture'))


def test_reject_invalid_fitted_state(tmp_path):
    path = tmp_path / 'bad.npz'
    np.savez(path, method=np.array('W'), coefficients=np.array([float('nan')]))
    with pytest.raises(ValueError, match='members'):
        load_fitted(path, 'fixture')


def test_runtime_identity_detects_changed_source():
    identity = runtime_identity()
    verify_runtime(identity)
    identity['files']['src/nomad_harness/worker.py'] = 'changed'
    with pytest.raises(ValueError, match='runtime changed'):
        verify_runtime(identity)
