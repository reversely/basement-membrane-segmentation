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
    # Each field contributes cumulative selected and hit counts at a cutoff.
    cutoffs = set()
    grouped = {}
    for field, score in scores.items():
        if score.shape != masks[field].shape or not np.isfinite(score).all():
            raise ValueError(f"Invalid training score in {field}")
        values, inverse = np.unique(score.ravel(), return_inverse=True)
        counts = np.bincount(inverse, minlength=len(values))
        hits = np.bincount(inverse, weights=masks[field].ravel(), minlength=len(values))
        grouped[field] = (values, np.cumsum(counts[::-1])[::-1],
                          np.cumsum(hits[::-1])[::-1], int(masks[field].sum()))
        cutoffs.update(float(x) for x in values)
    best = (-1.0, float("inf"))
    # inf represents empty prediction and wins a tie as the higher cutoff.
    for cutoff in [float("inf")] + sorted(cutoffs, reverse=True):
        region_values = {}
        for field, (values, counts, hits, painted) in grouped.items():
            index = int(np.searchsorted(values, cutoff, side="left"))
            selected = int(counts[index]) if index < len(values) else 0
            hit = float(hits[index]) if index < len(values) else 0.0
            dice = 2 * hit / (selected + painted) if selected + painted else 0.0
            region_values.setdefault(groups[field], []).append(dice)
        result = float(np.mean([np.mean(v) for v in region_values.values()]))
        if result > best[0] + 1e-12:
            best = (result, cutoff)
    return best[1]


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
