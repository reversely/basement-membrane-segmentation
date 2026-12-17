"""Read a calibrated region from an existing observation, then apply a separate model."""
import hashlib
from dataclasses import dataclass

import numpy as np

from .. import acquire


@dataclass(frozen=True)
class Observation:
    raw: np.ndarray
    field: str
    origin: tuple
    pitch: float

    def region(self, x, y, size):
        h, w = self.raw.shape
        left, top = x-size//2, y-size//2
        if left < 0 or top < 0 or left+size > w or top+size > h:
            raise ValueError("Region outside crop. Move the centre inward or reduce size.")
        pixels = self.raw[top:top+size, left:left+size]
        return dict(crop_xy=[left, top], native_xy=[self.origin[0]+left, self.origin[1]+top],
                    width_px=size, width_nm=round(size*self.pitch, 3),
                    raw_sha256=hashlib.sha256(pixels.tobytes()).hexdigest())


def infer(observation, x, y, size):
    region = observation.region(x,y,size)
    left, top = region["crop_xy"]
    pitch = observation.pitch
    # Only the raw region plus the largest physical feature's halo reaches the head.
    h,w = observation.raw.shape
    radius = round(500/pitch)
    x0, y0 = max(0,left-radius), max(0,top-radius)
    patch = observation.raw[y0:top+size+radius,x0:left+size+radius]
    bounds = np.s_[top-y0:top-y0+size, left-x0:left-x0+size]
    field = acquire.MANIFEST["fields"].get(observation.field)
    if field is None:
        if observation.field not in [f"{i:04d}" for i in range(25,32)] or pitch != 7:
            raise ValueError("Unrecognized acquisition")
        folds = sorted(acquire.HEADS)
    else:
        if not np.isclose(field["image"]["axis_i_step_nm"],pitch):
            raise ValueError("Field calibration mismatch")
        folds = [field["group"]]
    maps = []
    for fold in folds:
        scores = acquire.predict(patch, pitch, [fold])[bounds]
        if scores.shape != (size,size) or not np.isfinite(scores).all():
            raise ValueError("Invalid score map")
        maps.append(scores)
    thresholds = {f:acquire.HEADS[f]["threshold"] for f in folds}
    votes = np.sum([s>=thresholds[f] for f,s in zip(folds,maps,strict=True)],axis=0)
    mask = votes > len(folds)//2
    # Lossless row runs for a portable overlay, with no drawing or archived prediction input.
    rows = [np.flatnonzero(np.diff(np.pad(row.astype(int),1))).tolist() for row in mask]
    name = "Native W" if field else "W transfer · majority vote"
    return dict(**region, model=acquire.MODEL, operator=acquire.OPERATOR, thresholds=thresholds,
                context_crop=[x0,y0,patch.shape[1],patch.shape[0]],
                edge_reflection=min(left,top,w-left-size,h-top-size)<radius,
                scores_sha256=hashlib.sha256(np.stack(maps).astype("<f4").tobytes()).hexdigest(),
                mask_runs=rows, pixels=int(mask.sum()),
                summary=f"{name} · {int(mask.sum()):,} of {size**2:,} px selected")
