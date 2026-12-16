"""Audited study input and deliberately synthetic fixture input."""

import hashlib
import json
from pathlib import Path

import h5py
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / "docs/reference/nomad_inputs.json").read_text())
GROUPS = tuple(MANIFEST["exclusion_groups"])
MARKED = {key: val for key, val in MANIFEST["fields"].items() if val["role"] == "marked"}


def fixture_field(field: str, shape: tuple[int, int], seed: int):
    """Return one repeatable synthetic image, mask, and arbitrary fixture pitch."""
    number = int(field[1:])
    rng = np.random.default_rng(seed + number)
    rows, cols = np.indices(shape)
    centre = shape[0] * (0.34 + 0.06 * (number % 4))
    curve = centre + 3.5 * np.sin(cols / 7 + number * 0.3)
    distance = np.abs(rows - curve)
    mask = distance <= 1.35
    contrast = np.where((cols > shape[1] // 3) & (cols < shape[1] // 2), 12, 65)
    image = 145 - contrast * np.exp(-distance**2 / 3.0)
    image += 9 * np.sin(rows / 4 + number) + rng.normal(0, 7, shape)
    return np.clip(image, 0, 255).astype(np.uint8), mask, 5.51


def _read_array(root: Path, spec: dict, shape: tuple[int, int]):
    path = root / spec["path"]
    with h5py.File(path, "r") as handle:
        data = np.asarray(handle[spec["dataset"]])
        if data.shape != shape or data.dtype != np.uint8:
            raise ValueError(f"{path}: expected uint8 {shape}, got {data.dtype} {data.shape}")
        digest = hashlib.sha256(np.ascontiguousarray(data).tobytes()).hexdigest()
        if digest != spec["sha256_uint8_c_order"]:
            raise ValueError(f"{path}: SHA256 mismatch")
        if "axis_i_step_nm" in spec:
            prefix = spec["dataset"].rsplit("/", 1)[0]
            for axis, expected in (("axis_i", spec["axis_i_step_nm"]),
                                   ("axis_j", spec["axis_j_step_nm"])):
                axis_dataset = handle[f"{prefix}/{axis}"]
                units = axis_dataset.attrs.get("units", "")
                if isinstance(units, bytes): units = units.decode()
                if units != "nm":
                    raise ValueError(f"{path}: {axis} units must be nm")
                values = np.asarray(axis_dataset)
                if values.ndim != 1 or len(values) != shape[0]:
                    raise ValueError(f"{path}: invalid {axis}")
                if not np.allclose(np.diff(values), expected, rtol=1e-5, atol=1e-5):
                    raise ValueError(f"{path}: {axis} calibration mismatch")
        return data


def study_field(field: str, root: Path):
    """Load one audited clean image and its private drawing."""
    entry = MANIFEST["fields"][field]
    shape = tuple(MANIFEST["shape_yx"])
    image = _read_array(root, entry["image"], shape)
    drawing = entry.get("drawing")
    mask = None
    if drawing:
        raw = _read_array(root, drawing, shape)
        mask = raw > 0
        if int(mask.sum()) != drawing["painted_pixels"]:
            raise ValueError(f"{field}: painted count mismatch")
    return image, mask, float(entry["image"]["axis_i_step_nm"])


def preflight(profile: str, data_root: Path | None, encoder: Path | None, encoder_sha: str | None):
    """Return all actionable missing or invalid prerequisites."""
    if profile == "fixture":
        return []
    errors = []
    if data_root is None:
        errors.append("Set --data-root to the extracted NOMAD project root (or NOMAD_DATA_ROOT).")
    else:
        for field, entry in MANIFEST["fields"].items():
            for role in ("image", "drawing"):
                if role in entry and not (data_root / entry[role]["path"]).is_file():
                    errors.append(f"{field} {role}: put {entry[role]['path']} under {data_root}")
        if not errors:
            for field in MANIFEST["fields"]:
                try:
                    study_field(field, data_root)
                except Exception as exc:
                    errors.append(f"{field}: {exc}")
    if encoder is None or encoder_sha is None:
        errors.append("Set encoder_checkpoint and encoder_sha256 in config/study.json to pinned DINOv2 ViT-S/14 weights and SHA256.")
    elif not encoder.is_file():
        errors.append(f"Place pinned encoder weights at {encoder}")
    elif hashlib.sha256(encoder.read_bytes()).hexdigest() != encoder_sha:
        errors.append(f"{encoder}: encoder SHA256 mismatch")
    return errors
