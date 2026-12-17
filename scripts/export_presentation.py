"""Export the INTERPLANE story from checksum-verified NeXus arrays.

Run from the repository root with the locked microscopy environment.
This is an illustration seeded by a drawing, outside the evaluation pipeline.
"""
import json

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from skimage.graph import route_through_array
from skimage.registration import optical_flow_ilk

from microscopy.nomad_data import PROJECT, read

ROOT = PROJECT / ".nomad/microscopy"
OUT = PROJECT / "web/presentation/data"
TEM = {
    "field": ("T11", 0, 476, 1600, 1216),
    "bend": ("T44", 1020, 590, 1000, 760),
    "contrast": ("T11", 1000, 650, 1000, 760),
    "adjacent": ("T39", 540, 540, 1000, 760),
    "gap": ("T17", 540, 1150, 1000, 760),
}


def export_tem():
    fields = json.loads((PROJECT / "docs/reference/nomad_inputs.json").read_text())["fields"]
    views = {}
    for key, (name, x, y, w, h) in TEM.items():
        for kind in ("image", "drawing"):
            spec = fields[name][kind]
            raw, _, pitch = read(ROOT, spec["path"], spec, marked=kind == "drawing")
            crop = raw[y:y+h, x:x+w]
            if kind == "image":
                views[key] = dict(field=name, pitch=pitch[0], crop=[x, y, w, h])
                Image.fromarray(crop).save(OUT / f"{key}.png")
            else:
                Image.fromarray(crop > 0).save(OUT / f"{key}-mask.png")
    return views


def face(name, marked=False):
    path = f"SEM_nxs_files/03_Image_sequence_sorted_Hackathon{name}.nxs"
    pixels, _, _ = read(ROOT, path, name, marked=marked)
    return pixels[:960, 2160:3184]


def seed():
    # Follow one connected S31 stroke from its top to its left crop crossing.
    mark = face("0031_Basalamina", True) > 0
    start = (0, int(np.median(np.flatnonzero(mark[0]))))
    end = (int(np.median(np.flatnonzero(mark[:, 0]))), 0)
    cost = np.where(mark, 1 / (.01 + gaussian_filter(mark.astype(float), 4)), np.inf)
    path, _ = route_through_array(cost, start, end)
    points = np.asarray(path, dtype=float).T
    if not mark[tuple(points.astype(int))].all():
        raise ValueError("Broken source drawing")
    return gaussian_filter1d(points, 5, axis=1, mode="nearest")[:, ::6]


def export_serial():
    previous = None
    points = seed()
    traces = []
    for number in range(31, 24, -1):
        raw = face(f"{number:04d}")
        Image.fromarray(raw).save(OUT / f"{number}.png")
        # Local optical flow on smoothed half-resolution image pairs, ordered
        # from the only marked face back to 0025. Preserve all native crops.
        frame = gaussian_filter(raw.astype(np.float32), 2)[::2, ::2]
        if previous is not None:
            flow = optical_flow_ilk(previous, frame, radius=12, num_warp=6, prefilter=True)
            step = np.array([map_coordinates(d, points / 2, order=1, mode="nearest") for d in flow])
            points = points + gaussian_filter1d(step * 2, 4, axis=1)
        traces.append(points[::-1].T.round(2).tolist())
        previous = frame
    # Trim both ends to the common field of view, keeping point correspondence.
    tracks = np.asarray(traces)
    inside = ((tracks >= 0) & (tracks < [1024, 960])).all(axis=(0, 2))
    first, last = np.flatnonzero(inside)[[0, -1]]
    if not inside[first:last+1].all():
        raise ValueError("Track leaves the field of view")
    return tracks[:, first:last+1].tolist()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    data = dict(tem=export_tem(), traces=export_serial())
    (OUT / "study.json").write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")
