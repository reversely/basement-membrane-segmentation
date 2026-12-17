"""Synthetic tilt reconstruction controls for alignment-free numerical verification."""
import json

import numpy as np
from scipy.ndimage import gaussian_filter

from .sparse import OUT
from .tem import Camera, expose
from .tilt import reconstruct, PITCH

# 9 nm markers in three planes, including two near opposite surfaces.
MARKERS = np.array([[-25, -33, -38], [23, 35, 25], [10, -29, 42]])


def phantom():
    z, y, x = np.ogrid[-30:31, -56:57, -96:97]
    radius = np.hypot(x-.3*z, np.maximum(y, 0))
    wall = np.exp(-.5*((radius-20)/3)**2)*np.exp(-.5*(z/14)**2)
    volume = .008*wall
    for k, j, i in MARKERS:
        volume += .1*((x-i)**2+(y-j)**2+(z-k)**2 <= 4.5**2)
    return volume


def compare(ref, prediction):
    # Shapes, gradient agreement and profiles in the central field.
    roi = np.s_[2:-2, 8:-8, 32:-32]
    def gradients(v):
        return np.stack(np.gradient(gaussian_filter(v, 1)[roi]))
    a, b = gradients(ref), gradients(prediction)
    def cosine(a, b):
        return float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b)))
    residual = prediction-ref
    errors = []
    for centre in MARKERS+np.array([30, 56, 96]):
        region = tuple(slice(c-5, c+6) for c in centre)
        patch = prediction[region]
        mass = np.maximum(0, patch-.5*patch.max())
        com = np.average(np.indices(mass.shape).reshape(3, -1), axis=1, weights=mass.ravel())
        errors.append(float(np.linalg.norm(com-5)))
    return dict(marker_errors_nm=errors, gradient_cosine=cosine(a, b),
                gradient_zyx=[cosine(u, v) for u, v in zip(a, b)],
                central_profile_cosine=cosine(ref[30, 56], prediction[30, 56]),
                rmse_per_nm=float(np.sqrt(np.mean(residual[roi]**2))))


def run():
    volume = phantom()
    camera = Camera(pixels=211, pitch=1, blur=.6, step=1, subpixels=1, twist=0, convergence=0)
    angles = np.arange(-88, 89, 4)
    images = np.ones((len(angles), 256, 256))
    for i, angle in enumerate(angles):
        images[i, 23:234, 23:234] = expose(volume, (1,)*3, angle, camera)
    rows = []
    for limit in (88, 60, 40):
        use = abs(angles) <= limit
        # Backprojection is homogeneous in the inverse voxel pitch.
        recovered = reconstruct(images[use], angles[use])*PITCH
        rows.append(dict(limit_deg=limit, views=int(use.sum()), **compare(volume, recovered)))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"recovery.json").write_text(json.dumps(rows, indent=2, allow_nan=False)+"\n", encoding="utf8")
    print(rows)


if __name__ == "__main__":
    run()
