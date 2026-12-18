"""Calibrated display geometry derived from the same signed field as the cut."""
import numpy as np
from skimage.measure import find_contours, marching_cubes

from . import acquire, evidence, store


def geometry(field, spacing):
    field = np.asarray(field, dtype=np.float32)
    pitch = np.array(spacing)
    centre = (np.asarray(field.shape) - 1) / 2
    centre[0] = len(field) // 2
    contours = []
    for i, face in enumerate(field):
        contours.append([((path[:, ::-1] - centre[:0:-1]) * pitch[:0:-1]).round(4).tolist()
                         for path in find_contours(face, 0)])
    # Mesh only contiguous acquired faces. Never cap an unsupported end.
    vertices, triangles = [], []
    valid = np.isfinite(field).all(axis=(1, 2))
    ends = np.flatnonzero(np.diff(np.r_[False, valid, False]))
    for lo, hi in ends.reshape(-1, 2):
        block = field[lo:hi]
        if hi - lo < 2 or not block.min() < 0 < block.max():
            continue
        points, faces, _, _ = marching_cubes(block, 0, spacing=spacing, allow_degenerate=False)
        points = points + ([lo, 0, 0] - centre) * pitch
        triangles.extend((faces + len(vertices)).tolist())
        vertices.extend(points[:, ::-1].round(4).tolist())
    return dict(vertices=vertices, triangles=triangles, contours=contours,
                extent=(centre * pitch)[::-1].tolist())


def surface(root, key, identifier):
    with store.database(root) as db:
        _, source = evidence.resolve(db, key, "observation_revision", identifier)
    if source["modality"] != "SBF-SEM":
        raise ValueError("Select a serial patch.")
    return geometry(acquire.load(root, source["product"])["field"], source["spacing"])
