"""Short-lived fixture fit and inference worker."""

import argparse
import json
from pathlib import Path

import numpy as np

from .data import GROUPS, MARKED, fixture_field
from .methods import fit, predict, sample_rows
from .model_state import save_fitted, load_fitted
from .provenance import verify_runtime


def run(payload: dict, output: Path):
    if payload["profile"] != "fixture":
        raise RuntimeError("Study worker isolation and DINOv2 extraction are unavailable")
    if payload.get("runtime") is not None:
        verify_runtime(payload["runtime"])
    shape = tuple(payload["shape"])
    training = payload["train_groups"]
    validation = payload["validation_group"]
    sealed = payload.get("sealed_group")
    if (len(training) != len(set(training)) or not set(training) <= set(GROUPS)
            or validation not in GROUPS or validation in training
            or sealed in training or (sealed is not None and sealed == validation)
            or len(training) != (3 if sealed else 4)):
        raise ValueError("Invalid or leaking training partition")
    train_fields = [f for f, item in MARKED.items() if item["group"] in training]
    validation_fields = [f for f, item in MARKED.items() if item["group"] == validation]
    fields = {f: fixture_field(f, shape, payload["seed"]) for f in train_fields + validation_fields}
    rows = []
    coordinates = {}
    for field in train_fields:
        image, mask, pitch = fields[field]
        x, y, ix = sample_rows(image, mask, pitch, payload["method"], "fixture",
                               int(field[1:]) + payload["seed_offset"])
        rows.append((x, y))
        coordinates[field] = ix.tolist()
    model = fit(rows, payload["method"])
    state_path = Path(str(output) + ".state.npz")
    output.parent.mkdir(parents=True, exist_ok=True)
    save_fitted(state_path, model)
    restored = load_fitted(state_path, "fixture")
    replay_image, _, replay_pitch = fields[validation_fields[0]]
    original_map = predict(replay_image, replay_pitch, model, "fixture")
    replay_map = predict(replay_image, replay_pitch, restored, "fixture")
    replay_error = float(np.max(np.abs(original_map - replay_map)))
    if replay_error != 0:
        raise ValueError(f"Saved fitted state failed exact fixture replay: {replay_error}")
    scores = {}
    for field in train_fields + validation_fields:
        image, _, pitch = fields[field]
        scores[field] = predict(image, pitch, model, "fixture")
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output, **scores)
    return {"train_fields": train_fields, "validation_fields": validation_fields,
            "training_coordinates": coordinates, "fitted_replay_max_abs_error": replay_error,
            "coordinates_sha256": __import__("hashlib").sha256(
                json.dumps(coordinates, sort_keys=True).encode()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("payload")
    parser.add_argument("output")
    args = parser.parse_args()
    receipt = run(json.loads(Path(args.payload).read_text()), Path(args.output))
    Path(args.output + ".json").write_text(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
