"""Resolve previously released W+E maps only by verified native array identity."""
import json

import numpy as np

from . import acquire, images
from .nomad_data import PROJECT


def available(manifest):
    archive = PROJECT/"artifacts/reports/overlap01/comparison.json"
    if not archive.exists():
        return {}
    outputs = json.loads(archive.read_text())["outputs"]
    maps = {}
    for r in manifest["records"]:
        if r["kind"]!="TEM":
            continue
        for name,entry in acquire.MANIFEST["fields"].items():
            image = entry["image"]
            if (image["sha256_uint8_c_order"]!=r["array"].split("-")[0] or
                    [image["axis_i_step_nm"],image["axis_j_step_nm"]]!=r["pitch"]):
                continue
            if entry["role"]=="marked":
                record = outputs[entry["group"]]
                if name not in record["fold"]["test"]:
                    raise ValueError("Unbound held-out TEM score")
                meta = record["fields"][name]
                path = "overlap01/objects/"+meta["artifact"]+".npz"
                spec = dict(path=path,digest=meta["artifact"],score_hash=meta["score_bytes"],
                            threshold=record["threshold"],operator="overlap01 W+E",field=name)
            else:
                pair = next(p for p in acquire.MANIFEST["repeat_translations"] if p["target"]==name)
                receipt = PROJECT/".nomad/transfer01/repeats"/(pair["source"]+"-"+name+".json")
                if not receipt.exists():
                    continue
                meta = json.loads(receipt.read_text())["methods"]["W+E"]
                spec = dict(path="transfer01/repeats/"+name+"-W+E.npy",digest=meta["sha256"],
                            threshold=meta["threshold"],operator="transfer01 W+E",field=name)
            if (PROJECT/".nomad"/spec["path"]).is_file():
                maps[r["name"]] = spec
    return maps


def import_score(root,r,spec):
    path = PROJECT/".nomad"/spec["path"]
    if images.digest(path.read_bytes())!=spec["digest"]:
        raise ValueError("Changed released prediction")
    if images.digest(images.array(root,r["array"]))!=r["array"].split("-")[0]:
        raise ValueError("Changed acquisition")
    if path.suffix==".npz":
        with np.load(path,allow_pickle=False) as archive:
            score = archive[spec["field"]]
        if images.digest(score)!=spec["score_hash"]:
            raise ValueError("Changed native score")
    else:
        score = np.load(path,allow_pickle=False)
    if score.shape!=(r["height"],r["width"]) or not np.isfinite(score).all():
        raise ValueError("Invalid prediction grid")
    mask = score>=spec["threshold"]
    return dict(input=r["array"],calibration=r["pitch"],operator=spec["operator"],
                model=spec["digest"],threshold=spec["threshold"],pixels=int(mask.sum()),
                product=acquire.product(root,score=score,mask=mask))
