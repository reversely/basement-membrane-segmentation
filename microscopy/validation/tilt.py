"""Withhold five experimental images on each IMOD tutorial axis.

Run with python -m microscopy.validation.tilt --download. Only numeric
comparisons, provenance and prediction digests leave the local data directory.
"""
import argparse
import hashlib
import json
import shutil
import tarfile
import urllib.request
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, rotate, shift
from skimage.registration import phase_cross_correlation

from .tem import Camera, detector, project

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/".nomad/validation"
ARCHIVE = "tutorialData-1K.tar.gz"
URL = "https://bio3d.colorado.edu/imod/files/"+ARCHIVE
SHA = "48e32835ed98c1e3bfee406c05d0c51b289a54908c4bd85d67fb36173951c8be"
AXES = ("BBa", "BBb")
HOLD = (-39, -19, 1, 21, 41)
BIN = 4
PITCH = 1.009*BIN
CAMERA = Camera(pixels=81, pitch=PITCH, step=PITCH, blur=2., dose=2000.)
CROP = np.s_[88:169, 88:169]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare(download):
    DATA.mkdir(parents=True, exist_ok=True)
    archive = DATA/ARCHIVE
    if not archive.exists() and download:
        with urllib.request.urlopen(URL, timeout=120) as src, archive.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    if digest(archive) != SHA:
        raise ValueError("Unexpected IMOD archive")
    with tarfile.open(archive) as tar:
        for name in AXES:
            filename = name+".st"
            with tar.extractfile("tutorialData/"+filename) as src, (DATA/filename).open("wb") as dst:
                shutil.copyfileobj(src, dst)


def header(path):
    with path.open("rb") as f:
        h = f.read(1152)
    if (np.frombuffer(h, "<i4", 4).tolist() != [1024, 1024, 64, 1]
            or np.frombuffer(h, "<i4")[23] != 128 or b"rotation angle = -12.5" not in h
            or not np.isclose(np.frombuffer(h, "<f4")[10]/10240, PITCH/BIN)):
        raise ValueError("Unsupported tutorial stack")
    return np.frombuffer(h[1024:], "<i2")/100


def image(path, index):
    with path.open("rb") as f:
        f.seek(1152+int(index)*1024**2*2)
        raw = np.fromfile(f, "<i2", 1024**2).reshape(256, BIN, 256, BIN).mean((1, 3))
    return rotate(raw, -12.5, reshape=False, order=1, mode="reflect")


def alignment(frames):
    window = np.outer(np.hanning(192), np.hanning(192))
    offsets = []
    for frame in frames:
        part = frame[32:-32, 32:-32]
        band = (gaussian_filter(part, .8)-gaussian_filter(part, 4))*window
        if offsets:
            change = phase_cross_correlation(previous, band, normalization=None, upsample_factor=10)[0]
            offsets.append(offsets[-1]+change)
        else:
            offsets.append(np.zeros(2))
        previous = band
    return np.array(offsets)


def reconstruct(aligned, angles):
    """Windowed ramp FBP with angular trapezoidal weights on the retained views."""
    rows = aligned[:, 72:185]
    ref = np.percentile(rows[:, :, 48:-48], 99, axis=(1, 2))
    density = -np.log(np.maximum(rows/ref[:, None, None], .01))
    freq = np.fft.rfftfreq(512)
    ramp = abs(freq)*np.cos(np.pi*freq)**2
    filtered = np.fft.irfft(np.fft.rfft(density, n=512)*ramp)[..., :256]
    z, x = np.ogrid[-30:31, -96:97]
    angles = np.deg2rad(angles)
    widths = np.diff(angles)
    weights = np.convolve(widths, [.5, .5])
    output = np.zeros((113, 61, 193))
    for frame, a, w in zip(filtered, angles, weights, strict=True):
        u = 128+np.cos(a)*x+np.sin(a)*z
        j = np.floor(u).astype(int)
        output += (frame[:, j]*(1-(u-j))+frame[:, j+1]*(u-j))*w/PITCH
    # The ramp removes the DC term. Estimate a uniform background from the
    # near-normal average optical depth, retaining nonnegative coefficients.
    dc = density[np.argmin(abs(angles)), :, 48:-48].mean()/(61*PITCH)
    return np.maximum(0, output.transpose(1, 0, 2)+dc)


def models(volume, angle, seed):
    point = replace(CAMERA, subpixels=1)
    spacing = (PITCH,)*3
    optical = project(volume, spacing, angle, point)
    fine = project(volume, spacing, angle, CAMERA)
    beam = project(volume, spacing, angle, CAMERA, helical=True)
    mean = detector(beam, CAMERA)
    return dict(A=-project(volume, spacing, angle, point, thin=True),
                B=-optical, C=np.exp(-optical), D=detector(fine, CAMERA),
                E_mean=mean, E_noise=np.random.default_rng(seed).poisson(mean*CAMERA.dose)/CAMERA.dose)


def predict(path, angles, read=image):
    """Complete train-only stage. Targets are excluded even from registration."""
    held = [int(np.argmin(abs(angles-h))) for h in HOLD]
    train = [i for i in np.argsort(angles) if i not in held]
    a = angles[train]
    frames = [read(path, i) for i in train]
    offsets = alignment(frames)
    offsets -= offsets[np.argmin(abs(a))]
    aligned = np.stack([shift(f, d, order=1, mode="reflect") for f, d in zip(frames, offsets)])
    volume = reconstruct(aligned, a)
    predictions = {}
    transforms = {}
    for i in held:
        lo = np.searchsorted(a, angles[i])-1
        f = (angles[i]-a[lo])/(a[lo+1]-a[lo])
        transforms[str(i)] = ((1-f)*offsets[lo]+f*offsets[lo+1]).tolist()
        left, right = aligned[lo][CROP], aligned[lo+1][CROP]
        row = models(volume, angles[i], 2700+i)
        row.update(nearest=left if f <= .5 else right, linear=(1-f)*left+f*right)
        predictions.update({f"{i}_{key}": arr for key, arr in row.items()})
    return dict(train_indices=list(map(int, train)), held_indices=held, train_shifts_px=offsets.tolist(),
                shifts_px=transforms, angles_deg=angles.tolist(), shape=list(volume.shape)), predictions


def freeze(path):
    plan, predicted = predict(path, header(path))
    target = path.with_suffix(".predictions.npz")
    np.savez(target, **predicted, plan=json.dumps(plan, sort_keys=True))
    return target, digest(target)


def metrics(pred, obs):
    # Correlation and frequency-domain agreement ignore unknown detector gain.
    p, o = pred-pred.mean(), obs-obs.mean()
    window = np.outer(np.hanning(len(p)), np.hanning(len(p)))
    fp, fo = (np.fft.fft2(arr*window) for arr in (p, o))
    f = np.fft.fftfreq(len(p))
    radius = np.hypot(f[:, None], f)
    def corr(x, y):
        return round(float(np.vdot(x, y).real/(np.linalg.norm(x)*np.linalg.norm(y))), 6)
    bands = [corr(fp[mask], fo[mask]) for lo, hi in [(0, .1), (.1, .25), (.25, .5)]
             if (mask := (radius > lo) & (radius <= hi)).any()]
    return dict(r=corr(p, o), fourier_bands=bands)


def score(path, frozen):
    target, checksum = frozen
    if checksum != digest(target):
        raise ValueError("Prediction lock mismatch")
    with np.load(target) as predictions:
        plan = json.loads(str(predictions["plan"]))
        rows = []
        for i in plan["held_indices"]:
            d = plan["shifts_px"][str(i)]
            observed = shift(image(path, i), d, order=1, mode="reflect")[CROP]
            rows.append(dict(index=i, angle_deg=plan["angles_deg"][i], shift_px=d,
                             scores={k.split("_", 1)[1]: metrics(predictions[k], observed)
                                     for k in predictions if k.startswith(f"{i}_")}))
    means = {k: round(float(np.mean([r["scores"][k]["r"] for r in rows])), 6)
             for k in rows[0]["scores"]}
    return dict(predictions_sha256=checksum, stack_sha256=digest(path), volume_zyx=plan["shape"],
                train_count=len(plan["train_indices"]), mean_r=means, views=rows)


def run(download=False):
    prepare(download)
    paths = [DATA/(a+".st") for a in AXES]
    locked = {p: freeze(p) for p in paths}
    report = dict(source=URL, archive_sha256=SHA, camera=asdict(CAMERA),
                  axes={p.stem: score(p, locked[p]) for p in paths})
    out = ROOT/"docs/progress/validation/tilt.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    for key, data in report["axes"].items():
        print(key, data["mean_r"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    run(parser.parse_args().download)
