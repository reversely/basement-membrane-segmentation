"""Network-free checks for the independent volume transfer experiment."""

import numpy as np
import pytest

from microscopy.validation import dense


@pytest.mark.parametrize("dz", [50, 70])
@pytest.mark.parametrize("pitch", [7, 8])
def test_seven_slices_and_calibration_ignore_heldout(dz, pitch):
    z, y, x = np.indices((64, 40, 40))
    a = (z * 4 + y + x).astype(np.float32)
    b = a.copy()
    b[sorted(dense.heldout(dz))] = 10000
    obs = dense.sample(a, dz, pitch)
    np.testing.assert_array_equal(obs, dense.sample(b, dz, pitch))
    np.testing.assert_allclose(obs.mean((1, 2)), 39 + 4 * dense.faces(dz), rtol=1e-6)
    assert dense.calibrate(a) == dense.calibrate(b)
    for key, sig in dense.signals(obs, pitch).items():
        assert sig.shape[0] == 7
        np.testing.assert_array_equal(sig[2], dense.signals(obs[2:3], pitch)[key][0])


def test_native_measurements_have_no_direct_contribution_to_either_input():
    targets = dense.heldout(50) & dense.heldout(70)
    assert len(targets) == 20 and 35 in targets
    for dz in (50, 70):
        for z in dense.faces(dz):
            assert np.floor(z) not in targets and np.ceil(z) not in targets


def test_signed_interpolation_recovers_translating_boundary(monkeypatch):
    monkeypatch.setattr(dense, "projections", lambda *args: {})
    mask = np.broadcast_to(
        np.arange(64)[None, None, :] < (20 + 4 * np.arange(7))[:, None, None],
        (7, 64, 64),
    )
    fields, _ = dense.predict(mask, 64, 8, [35], 64)
    assert (fields["signed_distance"] <= 0).sum() > (fields["nearest_z"] <= 0).sum()
    np.testing.assert_array_equal(fields["linear_mask"] <= 0, fields["nearest_z"] <= 0)


def test_identical_axially_constant_volume_has_exact_sections(monkeypatch):
    monkeypatch.setattr(dense, "ANGLES", (15,))
    monkeypatch.setattr(dense, "SLABS", (70,))
    xy = np.arange(384)[None, :] % 24 < 12

    def project(dz, n):
        field = np.broadcast_to(0.5 - xy, (n, 384, 384))
        return dense.projections(field, (dz, 8, 8), n // 2)[70, 15]

    score = dense.score(project(8, 64), project(50, 7))
    assert score["coverage"] == 1
    assert score["dice"] == 1 and score["mae"] == 0


def test_unsupported_and_empty_are_not_perfect_scores():
    score = dense.score(np.zeros(2), np.array([0, np.nan]))
    assert score["coverage"] == 0.5 and score["dice"] is None
    score = dense.score(np.zeros(2), np.full(2, np.nan))
    assert score["mae"] is None
