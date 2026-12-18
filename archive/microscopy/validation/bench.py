"""Paired TEM exposures for the shared instrument and offline validation."""
import base64
import json
from dataclasses import asdict, replace
from functools import lru_cache

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.registration import phase_cross_correlation

from .sparse import OUT, SHAPES, phantom
from .tem import Camera, expose

PROBE = Camera(pixels=101)
SEED = 341
BEAMS = ("helical", "straight", "shot noise")


def sample(a, pitch, z, y, x):
    grid = np.broadcast_arrays(z, y, x)
    coords = [v/d+(n-1)/2 for v, d, n in zip(grid, pitch, a.shape, strict=True)]
    if any(c.min() < 0 or c.max() > n-1 for c, n in zip(coords, a.shape)):
        raise ValueError("Sampling outside available volume")
    return map_coordinates(a, coords, order=1)


@lru_cache(maxsize=1)
def register(frames):
    """Whole-crop translation estimates, no contours. All faces are in-sample."""
    arr = np.asarray([np.frombuffer(b, np.uint8).reshape(960, 1024) for b in frames], float)
    band = arr-gaussian_filter(arr, (0, 8, 8))
    steps = [phase_cross_correlation(a, b, normalization=None)[0] for a, b in zip(band, band[1:])]
    shifts = np.cumsum([(0, 0), *steps], 0).astype(int)
    shifts -= shifts[3]
    stack = []
    for a, (dy, dx) in zip(arr, shifts):
        patch = a[642-dy:803-dy, 447-dx:608-dx]
        if patch.shape != (161, 161):
            raise ValueError("Insufficient registration support")
        stack.append(np.clip(1+(a.mean()-patch)/a.std(), 0, 4)*.004)
    return np.stack(stack), shifts.tolist()


def volumes(specimen, step, diameter, phase, frames=None, dense=None):
    """Cut the same physical 70 nm section after direct or sparse sampling."""
    z, y, x = np.ogrid[-34:35:2, -150:151:2, -150:151:2]
    if specimen == "NOMAD":
        stack, shifts = register(frames)
        y, x = y*3.5, x*3.5
        return (sample(stack, (120-step, 7, 7), z, y, x),
                sample(stack, (step, 7, 7), z, y, x),
                dict(shifts_yx_px=shifts, centre_xy_px=[527, 722], reference=f"{120-step} nm spacing",
                     candidate=f"{step} nm spacing", pitch_nm=7))
    zs, ys, xs = np.ogrid[-3:4, -22:23, -22:23]
    zs = (zs-phase/100)*step
    if specimen == "dense":
        def field(z, y, x):
            return sample(dense, (8,)*3, z, y, x)
    else:
        def field(z, y, x):
            return .001+.009*phantom(specimen, z, y, x, diameter)
    acquired = field(zs, ys*7, xs*7)
    sparse = sample(acquired, (step, 7, 7), z+phase*step/100, y, x)
    return field(z, y, x), sparse, dict(reference="Direct", candidate=f"Seven planes · {step} nm", pitch_nm=2)


def simulate(specimen, spacing, tilt, beam, diameter_nm, phase_pct, *, frames=None, dense=None, images=True):
    direct, sparse, info = volumes(specimen, int(spacing), diameter_nm, phase_pct, frames, dense)
    pitch = info["pitch_nm"]
    camera = replace(PROBE, pitch=pitch)
    if beam == "straight":
        camera = replace(camera, twist=0, convergence=0)
    a, b = [expose(v, (2, pitch, pitch), tilt, camera, seed=SEED+i if beam == "shot noise" else None)
            for i, v in enumerate([direct, sparse])]
    diff = abs(a-b)
    mae = round(float(diff.mean()), 7)
    info.update(summary=f"{specimen} · {spacing} nm · {tilt}° · {mae:.2%} mean absolute transmission difference",
                mae=mae, p95=round(float(np.percentile(diff, 95)), 7),
                centre=[round(float(m[50, 50]), 6) for m in [a, b]],
                camera=asdict(camera), slab_nm=70, seeds=[SEED, SEED+1] if beam == "shot noise" else None,
                interpretation="Illustrative attenuation. NOMAD compares two spacing assumptions on unpaired tissue."
                if specimen == "NOMAD" else "Paired simulation with assumed attenuation.")
    if images:
        info["profiles"] = [m[50].round(5).tolist() for m in [a, b]]
        info["rasters"] = [base64.b64encode(np.rint(np.clip(m, 0, 1)*255).astype("u1")).decode()
                           for m in [a, b]]
    return info


def run():
    from ..studio import operations as ops
    from .dense import load_volume
    a = load_volume().astype(float)
    dense = np.clip(1+(a.mean()-a)/a.std(), 0, 4)*.004
    frames = tuple(ops.image(f).tobytes() for f in ops.FACES)
    rows = []
    for name in (*SHAPES, "dense", "NOMAD"):
        for step in (50, 70):
            for tilt in (-15, 0, 15):
                args = dict(specimen=name, spacing=str(step), tilt=tilt, diameter_nm=80, phase_pct=0, beam="helical")
                result = simulate(**args, frames=frames, dense=dense, images=False)
                rows.append(dict(**args, **{k: result[k] for k in ("mae", "p95", "centre")}))
    report = dict(camera=asdict(PROBE), nomad_pitch_nm=7, nomad_shifts_yx_px=register(frames)[1],
                  slab_nm=70, rows=rows)
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/"bench.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    run()
