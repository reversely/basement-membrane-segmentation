"""Exploratory recurrence across measured profiles with distinct serial displacement."""
from itertools import combinations

import numpy as np

from . import acquire, records, sectioning as op, store


def ranges(root, source):
    mask = acquire.load(root,source["product"])["masks"]
    centres = []
    for plane in mask:
        x = np.flatnonzero(plane[60])
        if len(x) and np.all(np.diff(x)==1):
            centres.append(float((x.mean()-100)*5))
        else:
            centres.append(None)
    valid = [c for c in centres if c is not None]
    return dict(centre_nm=centres,excursion_nm=max(valid)-min(valid) if len(valid)>1 else None)


def discover(root,key,batch):
    with store.database(root) as db:
        job = records.analysis(db,key,batch)
    result = job["result"]
    by_id = {t["id"]:t for t in result["targets"]}
    sources = {s["name"]:s for s in result["sources"]}
    motion = {k:ranges(root,s) for k,s in sources.items()}
    eligible = [r for r in result["summaries"] if r["kind"]=="width" and r["eligible"]]
    groups,exceptions = [],[]
    total = 0
    for first,second in combinations(eligible,2):
        total += 1
        a,b = [by_id[r["target"]] for r in (first,second)]
        comparison = op.compare(a["features"],b["features"])
        if comparison["exclusion"] or comparison["error"]>max(a["pixel"],b["pixel"]):
            continue
        left,right = [r["orders"]["baseline"][0] for r in (first,second)]
        a_motion,b_motion = [motion[k]["excursion_nm"] for k in (left,right)]
        if a_motion is None or b_motion is None:
            continue
        delta = abs(a_motion-b_motion)
        pair = dict(targets=[a["id"],b["id"]],sources=[sources[k]["id"] for k in (left,right)],
                    trials=[first["trial"],second["trial"]],residual_nm=comparison["error"],
                    divergence_nm=delta,measured=comparison["measured"])
        (groups if delta>=35 else exceptions).append(pair)
    return dict(denominator=total,profiles=len(eligible),groups=groups,counterexamples=exceptions,
                motion=motion,method="Exploratory · median profile residual ≤ coarser pitch, central lateral excursion differs by ≥35 nm",
                batch=batch)


def evaluation(root,key,batch):
    with store.database(root) as db:
        result = records.analysis(db,key,batch)["result"]
    manifest = store.catalog(root,key)
    scores = {}
    for r in manifest["records"]:
        if not r.get("drawing") or r["name"] not in result["predictions"]:
            continue
        reference = acquire.images.array(root,r["drawing"])>0
        mask = acquire.cached_mask(root,result["predictions"][r["name"]])
        common = int((reference & mask).sum())
        if not reference.any():
            continue
        scores[r["name"]] = dict(dice=2*common/int(reference.sum()+mask.sum()),
                                  precision=common/int(mask.sum()) if mask.any() else None,recall=common/int(reference.sum()),
                                  drawing=r["drawing"],prediction=result["predictions"][r["name"]]["product"])
    return scores
