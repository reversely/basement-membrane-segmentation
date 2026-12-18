import json
from pathlib import Path

import numpy as np

from nomad_harness.ledger import Ledger
from nomad_harness.metrics import binary_metrics, calibrate


def test_exact_tied_threshold_matches_brute_force():
    scores = {"a": np.array([[0., 0., 1.], [1., 2., 2.]], dtype=np.float32),
              "b": np.array([[0., 1.], [1., 2.]], dtype=np.float32)}
    masks = {"a": np.array([[0, 1, 1], [0, 1, 0]], dtype=bool),
             "b": np.array([[0, 1], [0, 1]], dtype=bool)}
    groups = {"a": "one", "b": "two"}
    found = calibrate(scores, masks, groups)
    values = [float("inf"), 2., 1., 0.]
    means = [np.mean([binary_metrics(scores[k] >= v, masks[k])["dice"]
                      for k in scores]) for v in values]
    expected = values[int(np.argmax(means))]
    assert found == expected


def test_empty_subset_and_stale_lease(tmp_path: Path):
    truth = np.array([True, True, False])
    assert binary_metrics(np.array([False, False, False]), truth)["dice"] == 0
    assert binary_metrics(np.array([True, False, False]), truth)["recall"] == 0.5
    db = Ledger(tmp_path / "ledger.sqlite")
    db.init("test", {"a": 1})
    key = db.enqueue("inner", "T01", "T24", "W")
    assert db.lease(key, "fresh")
    artifact = tmp_path / "a"
    artifact.write_bytes(b"valid")
    assert not db.commit(key, "old", artifact, {"dice": 1})
    assert db.commit(key, "fresh", artifact, {"dice": 1})
    assert not db.commit(key, "fresh", artifact, {"dice": 0})
    assert json.loads(db.rows()[0]["receipt"])["dice"] == 1
    db.close()
