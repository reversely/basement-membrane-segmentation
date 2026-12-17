"""Network-free checks of the TEM physics and the experimental split."""
from dataclasses import replace

import numpy as np
import pytest
from scipy.ndimage import center_of_mass

from microscopy.validation import bench, tilt
from microscopy.validation.tem import Camera, detector, expose, project, trajectory


@pytest.mark.parametrize("angle", [0, 15, 30, 45, 60, 75])
def test_absorbing_slab(angle):
    slab = np.full((7, 5, 149), .007)
    camera = Camera(pixels=1, subpixels=1, step=.1, twist=0, convergence=0)
    thickness = 70/np.cos(np.deg2rad(angle))
    actual = expose(slab, (10, 1, 2), angle, camera)
    assert actual.item() == pytest.approx(np.exp(-.007*thickness), abs=.0008)


def test_exit_indexed_helix_and_arc_length():
    mu, k, length = .00035, .0001, 350
    def point(t):
        return (13-29j)*(1-k*t)*np.exp(-1j*mu*t)
    end = point(length)
    for t in [0, 57, 300, length]:
        x, y, speed = trajectory(end.real, end.imag, t, length, mu, k)
        assert x+1j*y == pytest.approx(point(t))
        deriv = (point(t+.01)-point(t-.01))/.02
        assert speed == pytest.approx(np.hypot(1, abs(deriv)), abs=1e-10)


@pytest.mark.parametrize("angle", [-45, 0, 45])
def test_fiducial_position(angle):
    z, y, x = np.ogrid[-23:24, -40:41, -40:41]
    marker = .16*((x-15)**2+(y+12)**2+(z-7)**2 <= 4.5**2)
    cam = Camera(pixels=65, pitch=1, blur=1, step=.75, twist=0, convergence=0)
    xy = np.array(center_of_mass(1-expose(marker, (1, 1, 1), angle, cam)))[::-1]-32
    a = np.deg2rad(angle)
    np.testing.assert_allclose(xy, [15*np.cos(a)+7*np.sin(a), -12], atol=.05)


def test_detector_averages_flux_and_noise_is_repeatable():
    cam = Camera(pixels=1, blur=0)
    assert detector(np.array([[0., np.log(2)]]*2), cam).item() == pytest.approx(.75)
    v = np.full((20, 11, 11), .005)
    cam = replace(cam, pixels=5, pitch=1, convergence=0, twist=0)
    assert np.allclose(project(v, (1, 1, 1), 0, cam, helical=True), .1)
    def shot(seed):
        return expose(v, (1, 1, 1), 0, cam, seed=seed)
    assert np.array_equal(shot(44), shot(44))
    assert not np.array_equal(shot(44), shot(43))
    with pytest.raises(ValueError):
        expose(-v, (1, 1, 1), 0, cam)
    with pytest.raises(ValueError):
        expose(v, (1, 1, 1), 0, replace(cam, convergence=.01))


def test_sampling_phase_can_remove_aperture():
    direct, sampled, _ = bench.volumes("perforated", 50, 40, 50)
    assert direct[17, 75, 75] == .001
    np.testing.assert_allclose(sampled[:, 75, 75], .01)
    centred = bench.volumes("perforated", 50, 40, 0)[1]
    assert centred[17, 75, 75] == .001


def test_holdouts_never_enter_alignment_or_reconstruction(monkeypatch, tmp_path):
    angles = np.arange(-63, 64, 2)
    seen = []
    def read(path, i):
        assert angles[i] not in tilt.HOLD
        seen.append(int(i))
        return np.full((256, 256), angles[i], float)
    monkeypatch.setattr(tilt, "alignment", lambda frames: np.zeros((len(frames), 2)))
    monkeypatch.setattr(tilt, "reconstruct", lambda frames, angles: np.array(len(frames)))
    monkeypatch.setattr(tilt, "models", lambda volume, angle, seed: {"size": volume})
    plan, predictions = tilt.predict(None, angles, read=read)
    assert plan["train_indices"] == seen and len(seen) == 59
    for i in plan["held_indices"]:
        assert predictions[f"{i}_size"] == 59
        assert np.all(predictions[f"{i}_linear"] == angles[i])
    bad = tmp_path/"frozen.npz"
    bad.write_bytes(b"changed")
    with pytest.raises(ValueError, match="lock"):
        tilt.score(None, (bad, "old"))


@pytest.mark.parametrize(("diameter", "step", "phase"), [(40, 50, 4), (80, 70, 67), (120, 70, 97)])
def test_cached_central_exposure_matches_full_rays(diameter, step, phase):
    from microscopy.validation.aperture import transmission, weights
    cached = transmission(step, diameter, np.array([phase/100]), *weights())
    full = bench.simulate("perforated", str(step), 0, "helical", diameter, phase, images=False)
    assert cached[0] == pytest.approx(full["centre"][1], abs=5.1e-7)
