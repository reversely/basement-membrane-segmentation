"""Built-in native operators and fixture-only encoder stand-in."""

from dataclasses import dataclass

import numpy as np
from scipy import ndimage as ndi
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


METHODS = ("L", "W", "E", "W+E", "W-no500", "B-local", "B-global",
           "N-random", "W-smooth50", "W-smooth100")


@dataclass
class Fitted:
    method: str
    scaler: StandardScaler | None
    head: LogisticRegression | None


def _native(image: np.ndarray, pitch: float, method: str):
    x = image.astype(np.float32) / 255.0
    columns = [x]
    radii = (50, 100) if method == "L" else (50, 100, 250)
    if method != "W-no500" and method != "L":
        radii += (500,)
    means = {}
    stds = {}
    for radius in radii:
        width = 2 * round(radius / pitch) + 1
        mean = ndi.uniform_filter(x, width, mode="reflect")
        std = np.sqrt(np.maximum(ndi.uniform_filter(x * x, width, mode="reflect") - mean**2, 0))
        columns.extend((mean, std))
        means[radius], stds[radius] = mean, std
    if method == "B-local":
        columns.append((x - means[500]) / np.maximum(stds[500], 1 / 255))
    elif method == "B-global":
        columns.append((x - x.mean()) / max(float(x.std()), 1 / 255))
    return np.stack(columns, axis=-1)


def _fixture_encoder(image: np.ndarray):
    """Small deterministic image transform, never used in a study profile."""
    x = image.astype(np.float32) / 255
    return np.stack((ndi.gaussian_filter(x, 2), ndi.gaussian_filter(x, 5),
                     ndi.gaussian_gradient_magnitude(x, 2), x**2), axis=-1)


def features(image: np.ndarray, pitch: float, method: str, profile: str):
    base = method.replace("-smooth50", "").replace("-smooth100", "")
    if base == "E":
        if profile != "fixture":
            raise RuntimeError("DINOv2 extraction is not installed; study E is blocked")
        return _fixture_encoder(image)
    native = _native(image, pitch, "L" if base == "L" else base)
    if base == "W+E":
        if profile != "fixture":
            raise RuntimeError("DINOv2 extraction is not installed; study W+E is blocked")
        return np.concatenate((native, _fixture_encoder(image)), axis=-1)
    if base == "N-random":
        rng = np.random.default_rng(1905)
        matrix = rng.normal(size=(native.shape[-1], 4)).astype(np.float32) / np.sqrt(native.shape[-1])
        return np.concatenate((native, np.maximum(native @ matrix, 0)), axis=-1)
    return native


def sample_rows(image: np.ndarray, mask: np.ndarray, pitch: float,
                method: str, profile: str, seed: int):
    if mask is None or mask.shape != image.shape:
        raise ValueError("Training requires its matching drawing")
    indices = sample_indices(mask, profile, seed)
    values = features(image, pitch, method, profile).reshape(-1, features_dim(method, profile))[indices]
    return values, mask.ravel()[indices].astype(int), indices


def sample_indices(mask: np.ndarray, profile: str, seed: int):
    rng = np.random.default_rng(seed)
    flat = mask.ravel()
    positive = np.flatnonzero(flat)
    negative = np.flatnonzero(~flat)
    if not len(positive) or not len(negative):
        raise ValueError("Training drawing must contain both classes")
    sample_count = 64 if profile == "fixture" else 4096
    indices = np.concatenate((rng.choice(positive, min(sample_count, len(positive)), replace=False),
                              rng.choice(negative, min(sample_count, len(negative)), replace=False)))
    return indices


def features_dim(method: str, profile: str):
    if method == "L":
        return 5
    if method == "E":
        return 4 if profile == 'fixture' else 384
    if method == "W-no500":
        return 7
    if method in ("B-local", "B-global"):
        return 10
    if method == 'W+E':
        return 13 if profile == 'fixture' else 393
    if method == "N-random":
        return 13
    return 9


def fit(training: list[tuple[np.ndarray, np.ndarray]], method: str):
    x = np.concatenate([part[0] for part in training])
    y = np.concatenate([part[1] for part in training])
    scaler = StandardScaler().fit(x)
    head = LogisticRegression(C=1, solver="lbfgs", max_iter=1000,
                              random_state=0).fit(scaler.transform(x), y)
    return Fitted(method, scaler, head)


def predict(image: np.ndarray, pitch: float, fitted: Fitted, profile: str):
    x = features(image, pitch, fitted.method, profile)
    flat = x.reshape(-1, x.shape[-1])
    scores = np.empty(len(flat), dtype=np.float32)
    for start in range(0, len(flat), 262144):
        end = min(start + 262144, len(flat))
        scores[start:end] = fitted.head.decision_function(fitted.scaler.transform(flat[start:end]))
    result = scores.reshape(image.shape)
    if fitted.method.endswith("smooth50") or fitted.method.endswith("smooth100"):
        radius = 50 if fitted.method.endswith("smooth50") else 100
        result = ndi.gaussian_filter(result, radius / pitch)
    if not np.isfinite(result).all():
        raise ValueError("Non-finite score map")
    return result
