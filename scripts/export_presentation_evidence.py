"""Extract fixed development examples for the presentation. No inference or fitting."""
import hashlib
import io
import json
from zipfile import ZipFile

import numpy as np
from PIL import Image

from microscopy.conditional import ROI, U
from nomad_harness.grid_inference import verified_score
from scripts.export_presentation import OUT, PROJECT, ROOT, TEM, read


def export_comparisons():
    report = json.loads((PROJECT / "artifacts/reports/overlap01/comparison.json").read_text())
    for key, (field, x, y, w, h) in TEM.items():
        if key == "field":
            continue
        fold, result = next((k, r) for k, r in report["outputs"].items() if field in r["fold"]["test"])
        if result["fold"] != report["plan"]["folds"][fold]:
            raise ValueError("Unbound comparison")
        scores = verified_score(PROJECT / ".nomad/overlap01", field, result["fields"][field])
        mask = scores[y:y+h, x:x+w] >= result["threshold"]
        Image.fromarray(mask).save(OUT / f"{key}-prediction.png")


def export_pilot():
    receipt = json.loads((PROJECT / "docs/progress/microscopy-interplane.json").read_text())
    archive = ROOT / receipt["archive"]["name"]
    with archive.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != receipt["archive"]["sha256"]:
            raise ValueError("Unexpected development archive")
    with ZipFile(archive) as z:
        records = json.loads(z.read("manifest.json"))["ledger"]
        frozen = next(e["data"] for e in records if e["phase"] == "prediction" and e["name"] == "T38")
        result = next(e["data"] for e in records if e["phase"] == "reveal" and e["name"] == "T38-1")
        ranking = frozen["predictions"][0]["geometry"]["ranking"][:3]
        references = []
        with np.load(io.BytesIO(z.read(f"products/{frozen['packet']}.npz"))) as packet:
            metadata = json.loads(str(packet["metadata"]))
            images = packet["images"]
            agreement = np.zeros((len(U), int(ROI.sum())))
            for rank in ranking:
                i = rank["index"]
                pose = metadata[i]
                # Same transverse translation as microscopy.conditional.agreement.
                patch = images[i][:, np.flatnonzero(ROI) - rank["shift"] // 5]
                agreement += rank["weight"] * patch[U]
                references.append(dict(name=pose["name"], distance=rank["distance"], weight=rank["weight"]))
                Image.fromarray(np.rint(patch * 255).astype("uint8")).save(OUT / f"{pose['name'].lower()}.png")
            np.testing.assert_array_equal(agreement.round(6), frozen["predictions"][0]["geometry"]["agreement"])
        with np.load(io.BytesIO(z.read(f"products/{result['product']}.npz"))) as product:
            masks = {k: product[k].astype(int).tolist() for k in ("geometry", "drawing", "image", "guided_geometry")}
    # Display a native 73 x 37 px window. Keep withheld rows out of this image.
    site = frozen["sites"][0]
    spec = json.loads((PROJECT / "docs/reference/nomad_inputs.json").read_text())["fields"]["T38"]["image"]
    raw, _, pitch = read(ROOT, spec["path"], spec)
    x, y = result["origin"]
    rows = np.arange(y-18, y+19)
    crop = raw[rows, x-36:x+37]
    crop[np.isin(rows, frozen["footprint"]["withheld"])] = 0
    Image.fromarray(crop).save(OUT / "t38.png")
    edges = [[row-y+18, *[36 + v / pitch[0] for v in pair]]
             for row, pair in zip(site["rows"], site["context"], strict=True) if pair]
    windows = {field: [c["scores"]["image"]["marked"] for c in receipt["outcomes"]["cases"]
                       if c["field"] == field] for field in receipt["outcomes"]["fields"]}
    pilot = dict(edges=edges, references=references, masks=masks, windows=windows,
                 paired=receipt["outcomes"]["paired"], marked=receipt["outcomes"]["marked_sites"],
                 dice={k: v["dice"] for k, v in receipt["pooled"].items()})
    (OUT / "pilot.json").write_text(json.dumps(pilot, separators=(",", ":")) + "\n", encoding="utf8")


if __name__ == "__main__":
    export_comparisons()
    export_pilot()
