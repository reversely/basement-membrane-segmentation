"""Central TEM detector response for 6,000 sparse aperture placements.

At zero tilt the 2 nm midpoint nodes coincide with slab grid centres.
Cache the path weights across placements, retaining the full 4σ PSF footprint.
"""
import json
import numpy as np

from .bench import PROBE, simulate
from .sparse import OUT
from .tem import trajectory


def weights():
    assert (PROBE.pitch, PROBE.subpixels, PROBE.blur, PROBE.step) == (2, 2, 2, 2)
    u = np.arange(-8.5, 9)
    x, y = np.meshgrid(u, u)
    g = np.exp(-np.arange(-8, 9)**2/8)
    k = np.convolve(g/g.sum(), [.5, .5])
    psf = np.outer(k, k).ravel()
    kernel = []
    for t in np.arange(1, 70, 2):
        X, Y, speed = trajectory(x.ravel(), y.ravel(), t, 70, PROBE.twist, PROBE.convergence)
        # All x interpolation neighbours lie inside the 50 nm sheet, even
        # after projecting the 7 nm acquisition through the 2 nm grid.
        assert abs(X).max() < 10 and abs(Y).max() < 10
        y2 = np.arange(-10, 11, 2)
        y7 = np.arange(-14, 15, 7)
        def tent(d, pitch):
            return np.maximum(0, 1-abs(d)/pitch)
        lateral = tent(Y[:, None]-y2, 2) @ tent(y2[:, None]-y7, 7)
        kernel.append(2*speed[:, None]*lateral)
    return np.stack(kernel, axis=1).reshape(len(psf), -1), psf


def transmission(step, diameter, phases, kernel, psf):
    # Positive phase places the centre beyond the fourth acquired face.
    faces = (np.arange(-3, 4)[None, :]-phases[:, None])*step
    holes = np.hypot(faces[:, :, None], np.arange(-14, 15, 7)) < diameter/2
    z = np.arange(34, -35, -2)
    interp = np.maximum(0, 1-abs(z[None, :, None]-faces[:, None, :])/step)
    coeff = .010-.009*(interp @ holes)
    depth = coeff.reshape(len(phases), -1) @ kernel.T
    return np.exp(-depth) @ psf


def run():
    kernel, psf = weights()
    phases = (np.arange(1000)+.5)/1000
    intact = transmission(50, 0, phases[:1], kernel, psf)[0]
    rows = []
    for diameter in (40, 80, 120):
        for step in (50, 70):
            direct, control = simulate("perforated", str(step), 0, "helical", diameter, 50,
                                       images=False)["centre"]
            check = transmission(step, diameter, np.array([.5]), kernel, psf)[0]
            if abs(check-control) > 5.1e-7:
                raise ValueError("Cached operator differs from full detector")
            signal = transmission(step, diameter, phases, kernel, psf)
            rows.append(dict(diameter_nm=diameter, step_nm=step, direct=direct,
                             reconstructed_quantiles=np.quantile(signal, [0, .25, .5, .75, 1]).round(7).tolist(),
                             indistinguishable_from_intact=int((abs(signal-intact) < 1e-10).sum()),
                             below_half_direct_contrast=int((signal-intact < .5*(direct-intact)).sum())))
    data = dict(intact=float(intact), phase_count=1000, rows=rows)
    (OUT/"aperture.json").write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    print(rows)


if __name__ == "__main__":
    run()
