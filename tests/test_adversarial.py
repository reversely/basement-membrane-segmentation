import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from nomad_harness.data import GROUPS, MARKED
from nomad_harness.engine import (_evaluate, _phase, _report, terminate_worker,
                                  verify_committed_artifacts, run)
from nomad_harness.ledger import Ledger
from nomad_harness.metrics import binary_metrics, calibrate
from nomad_harness.worker import run as worker_run


@pytest.fixture
def ledger(tmp_path):
    db = Ledger(tmp_path / 'ledger.sqlite')
    db.init('audit', {'profile': 'fixture'})
    db.set_state('running')
    yield db
    db.close()


def committed(ledger, tmp_path):
    from nomad_harness.ledger import digest_bytes
    key = ledger.enqueue('inner', 'T01', 'T24', 'W')
    assert ledger.lease(key, 'current')
    data = b'artifact'
    path = tmp_path / 'objects' / (digest_bytes(data) + '.npz')
    path.parent.mkdir()
    path.write_bytes(data)
    assert ledger.commit(key, 'current', path, {'dice': 1})
    return key, path


def test_late_failure_cannot_requeue_committed(ledger, tmp_path):
    key, _ = committed(ledger, tmp_path)
    ledger.fail(key, 'current', 'late callback', 2)
    assert ledger.rows()[0]['state'] == 'committed'


def test_artifact_and_receipt_corruption_detected(ledger, tmp_path):
    _, path = committed(ledger, tmp_path)
    verify_committed_artifacts(ledger)
    path.write_bytes(b'corrupt')
    with pytest.raises(ValueError, match='Corrupt'):
        verify_committed_artifacts(ledger)
    path.write_bytes(b'artifact')
    ledger.db.execute("UPDATE jobs SET receipt='{}'")
    ledger.db.commit()
    with pytest.raises(ValueError, match='altered receipt'):
        verify_committed_artifacts(ledger)


def test_locked_decision_is_idempotent_and_immutable(ledger):
    ledger.lock_decision('T01', 'W', 'fallback', {})
    ledger.lock_decision('T01', 'W', 'fallback', {})
    assert ledger.db.execute("SELECT COUNT(*) FROM events WHERE kind='decision'").fetchone()[0] == 1
    with pytest.raises(ValueError, match='locked decision'):
        ledger.lock_decision('T01', 'L', 'changed', {})


def test_failed_phase_never_advances(ledger, tmp_path):
    key = ledger.enqueue('outer', 'T01', 'T01', 'W')
    ledger.lease(key, 'token')
    ledger.fail(key, 'token', 'invalid computation', 1)
    assert not _phase(ledger, 'outer', tmp_path, {'worker_timeout_seconds': 1, 'max_attempts_per_job': 1}, io.StringIO())
    assert ledger.state()['state'] == 'blocked'


def test_partial_outer_report_stays_sealed(ledger, tmp_path):
    for group in GROUPS:
        ledger.lock_decision(group, 'W', 'fallback', {})
    ledger.enqueue('outer', 'T01', 'T01', 'W')
    _report(ledger, tmp_path, {})
    result = json.loads((tmp_path / 'results.json').read_text())
    assert result['outer_effects'] == {}


@pytest.mark.parametrize('fault', ['missing', 'foreign', 'nan', 'shape', 'dtype'])
def test_reject_invalid_inference_maps(ledger, tmp_path, fault):
    row = {'search': 'T01', 'fold': 'T24', 'phase': 'inner', 'method': 'W', 'seed_offset': 0}
    maps = {f: np.zeros((8, 8), dtype=np.float32) for f, x in MARKED.items() if x['group'] != 'T01'}
    first = next(iter(maps))
    if fault == 'missing': maps.pop(first)
    if fault == 'foreign': maps['T05'] = np.zeros((8, 8), dtype=np.float32)
    if fault == 'nan': maps[first][0, 0] = np.nan
    if fault == 'shape': maps[first] = np.zeros((4, 4), dtype=np.float32)
    if fault == 'dtype': maps[first] = maps[first].astype(np.float64)
    path = tmp_path / 'maps.npz'
    np.savez(path, **maps)
    with pytest.raises(ValueError):
        _evaluate(ledger, row, path, {'fixture_shape': [8, 8], 'seed': 42})


def test_study_cannot_enter_fixture_supervisor():
    with pytest.raises(ValueError, match='substitution forbidden'):
        run('must-not-exist', {'profile': 'study'})


def test_training_partition_rejects_sealed_group(tmp_path):
    with pytest.raises(ValueError, match='leaking'):
        worker_run({'profile': 'fixture', 'shape': [8, 8], 'train_groups': ['T01', 'T28', 'T32'],
                    'validation_group': 'T24', 'sealed_group': 'T01'}, tmp_path / 'out.npz')


def test_worker_termination_reaps_real_process():
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'], start_new_session=True)
    try:
        terminate_worker(child)
        assert child.poll() is not None
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()


def test_grouped_sweep_matches_unequal_region_brute_force():
    rng = np.random.default_rng(17)
    groups = {'a': 'one', 'b': 'one', 'c': 'two'}
    for _ in range(30):
        scores = {f: rng.integers(-2, 3, (5, 5)).astype(np.float32) for f in groups}
        masks = {f: rng.random((5, 5)) < .3 for f in groups}
        cutoffs = [float('inf'), 2, 1, 0, -1, -2]
        def objective(t):
            d = {f: binary_metrics(scores[f] >= t, masks[f])['dice'] for f in groups}
            return ((d['a'] + d['b']) / 2 + d['c']) / 2
        expected = max(cutoffs, key=objective)
        assert calibrate(scores, masks, groups) == expected


def test_confirmation_required_and_reversal_retains_w(ledger):
    from nomad_harness.engine import fixture_choices
    search, candidate = 'T01', 'W-no500'
    ledger.event('adaptive_brief', {'search': search, 'method': candidate})
    def evidence(phase, fold, method, offset, dice):
        key = ledger.enqueue(phase, search, fold, method, offset)
        fields = {f: {'dice': dice} for f, x in MARKED.items() if x['group'] == fold}
        ledger.db.execute("UPDATE jobs SET state='committed',receipt=? WHERE key=?",
                          (json.dumps({'fields': fields}), key))
        ledger.db.commit()
    folds = [g for g in GROUPS if g != search]
    for fold in folds:
        evidence('inner', fold, 'W', 0, .5)
        evidence('adaptive', fold, candidate, 0, .6)
    assert fixture_choices(ledger) == []
    for fold in folds[:-1]:
        evidence('confirmation', fold, 'W', 10000, .5)
        evidence('confirmation', fold, candidate, 10000, .4)
    assert fixture_choices(ledger) == []
    evidence('confirmation', folds[-1], 'W', 10000, .5)
    evidence('confirmation', folds[-1], candidate, 10000, .4)
    choice, = fixture_choices(ledger)
    assert choice['selected'] == 'W'
    assert 'sampling sensitivity' in choice['reason']


def test_budget_reservation_fallback_is_explicit(ledger):
    from nomad_harness.engine import fixture_choices
    ledger.event('adaptive_brief', {'search': 'T01', 'method': None})
    choice, = fixture_choices(ledger)
    assert choice['selected'] == 'W'
    assert choice['reason'] == 'protected work reservation'


def test_fixture_confirmation_uses_different_coordinates():
    from nomad_harness.data import fixture_field
    from nomad_harness.methods import sample_rows
    image, mask, pitch = fixture_field('T05', (48, 48), 42)
    first = sample_rows(image, mask, pitch, 'W', 'fixture', 5)[2]
    second = sample_rows(image, mask, pitch, 'W', 'fixture', 10005)[2]
    assert set(first) != set(second)
    assert len(first) == len(second) == 128
