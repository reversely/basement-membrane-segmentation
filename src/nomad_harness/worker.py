"""Short-lived fixture fit and inference worker."""

import argparse
import json
from pathlib import Path

import numpy as np

from .data import MARKED, fixture_field
from .methods import fit, predict, sample_rows


def run(payload: dict, output: Path):
    if payload["profile"] != "fixture":
        raise RuntimeError("Study worker isolation and DINOv2 extraction are unavailable")
    shape = tuple(payload["shape"])
    fields = {field: fixture_field(field, shape, payload["seed"])
              for field in MARKED}
    train_fields = [field for field, item in MARKED.items()
                    if item["group"] in payload["train_groups"]]
    validation_fields = [field for field, item in MARKED.items()
                         if item["group"] == payload["validation_group"]]
    rows = []
    coordinates = {}
    for field in train_fields:
        image, mask, pitch = fields[field]
        x, y, ix = sample_rows(image, mask, pitch, payload["method"], "fixture",
                               int(field[1:]) + payload["seed_offset"])
        rows.append((x, y))
        coordinates[field] = ix.tolist()
    model = fit(rows, payload["method"])
    scores = {}
    for field in train_fields + validation_fields:
        image, _, pitch = fields[field]
        scores[field] = predict(image, pitch, model, "fixture")
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output, **scores)
    return {"train_fields": train_fields, "validation_fields": validation_fields,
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
