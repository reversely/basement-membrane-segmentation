"""Trusted benchmark arithmetic independent of candidate code."""

import numpy as np


def binary_metrics(mask: np.ndarray, truth: np.ndarray) -> dict:
    if mask.shape != truth.shape or mask.dtype != bool or truth.dtype != bool:
        raise ValueError("Masks must be boolean arrays with identical shape")
    predicted = int(mask.sum())
    painted = int(truth.sum())
    hit = int(np.count_nonzero(mask & truth))
    return {
        "dice": 2 * hit / (predicted + painted) if predicted + painted else None,
        "precision": hit / predicted if predicted else None,
        "recall": hit / painted if painted else 0.0,
        "predicted": predicted,
        "painted": painted,
        "intersection": hit,
    }


def calibrate(scores: dict[str, np.ndarray], masks: dict[str, np.ndarray],
              groups: dict[str, str]) -> float:
    """Sweep distinct tied scores exactly, maximizing equal-region mean Dice."""
    if set(scores) != set(masks) or set(scores) != set(groups):
        raise ValueError("Calibration field sets differ")
    if not scores:
        raise ValueError("Calibration requires training fields")
    region_counts = {g: sum(v == g for v in groups.values()) for g in set(groups.values())}
    cutoffs, increments = [], []
    for field, score in scores.items():
        mask = masks[field]
        if score.shape != mask.shape or mask.dtype != bool or not np.isfinite(score).all():
            raise ValueError(f"Invalid training score or mask in {field}")
        values, inverse = np.unique(score.ravel(), return_inverse=True)
        counts = np.bincount(inverse, minlength=len(values))[::-1]
        hits = np.bincount(inverse, weights=mask.ravel(), minlength=len(values))[::-1]
        selected = np.cumsum(counts)
        overlap = np.cumsum(hits)
        dice = 2 * overlap / (selected + int(mask.sum()))
        weight = 1 / (len(region_counts) * region_counts[groups[field]])
        cutoffs.append(values[::-1])
        increments.append(np.diff(np.r_[0., dice]) * weight)
    values = np.concatenate(cutoffs)
    deltas = np.concatenate(increments)
    order = np.argsort(-values, kind="stable")
    values, deltas = values[order], deltas[order]
    starts = np.r_[0, np.flatnonzero(values[1:] != values[:-1]) + 1]
    means = np.r_[0., np.cumsum(np.add.reduceat(deltas, starts))]
    thresholds = np.r_[float("inf"), values[starts]]
    # Roundoff tolerance only resolves numerically equal maxima; prefer higher cutoff.
    best = np.flatnonzero(means >= means.max() - 1e-12)[0]
    return float(thresholds[best])



def paired_region_effect(candidate: dict, parent: dict, groups: dict[str, str]):
    effects = {}
    for field in candidate:
        a = candidate[field]["dice"]
        b = parent[field]["dice"]
        if a is None or b is None:
            continue
        effects.setdefault(groups[field], []).append(a - b)
    regions = {key: float(np.mean(values)) for key, values in effects.items()}
    return {"regions": regions, "mean": float(np.mean(list(regions.values()))) if regions else None}
