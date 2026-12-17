"""Auditable comparison summaries. Drawings are accessed only after ranking."""
from collections import defaultdict

import numpy as np

from . import acquire, discovery, records, sectioning, store


def drawing_contact(root,manifest,result):
    fields = {r["name"]:r for r in manifest["records"]}
    contact = {}
    for t in result["targets"]:
        field = fields[t["field"]]
        if not field.get("drawing"):
            continue
        x,y = np.meshgrid(acquire.grid(400,t["pixel"]),sectioning.STATIONS)
        drawn = acquire.sample(acquire.images.array(root,field["drawing"]),t["frame"],x,y)>0
        samples = acquire.load(root,t["product"])["samples"]
        contact[t["name"]] = dict(common_rows=int((samples & drawn).any(axis=1).sum()),
                                  marked_rows=int(drawn.any(axis=1).sum()),
                                  predicted_rows=int(samples.any(axis=1).sum()))
    return contact


def summary(root,key,batch):
    manifest = store.catalog(root,key)
    scores = discovery.evaluation(root,key,batch)
    groups = defaultdict(list)
    for r in manifest["records"]:
        if r["name"] not in scores or r["kind"]!="TEM":
            continue
        for entry in acquire.MANIFEST["fields"].values():
            if r["array"].split("-")[0]==entry["image"]["sha256_uint8_c_order"]:
                groups[entry["group"]].append(scores[r["name"]]["dice"])
    dice = {k:float(np.mean(v)) for k,v in groups.items()}
    cases = {}
    with store.database(root) as db:
        job = records.analysis(db,key,batch)
        result = job["result"]
        if job["state"]!="completed":
            raise ValueError("Only completed comparisons have final review orders")
        for s in result["summaries"]:
            def brief(identifier):
                if not identifier:
                    return None
                cut = records.read(db,"trial",identifier,batch)
                m = cut["metric"]
                return dict(id=identifier,source=cut["name"],pose=cut["pose"],projection=cut["projection"],
                            measured=m["measured"],median_abs_nm=m["error"],iou=m["iou"],exclusion=m["exclusion"])
            decision = s["decision"]
            cases[s["name"]] = dict(search=s["search"],target=s["target"],orders=s["orders"],
                lead=brief(s["trial"]),choice=decision.get("choice"),agent=decision["status"],
                followup=brief(s["followup"]),votes=s["votes"]["baseline"],separation_nm=s["separation"])
    return dict(batch=batch,parent=job["parent"],workspace=key,operator=job["plan"]["operator"],
                pool=result["frozen"],predictions=len(result["predictions"]),masks=scores,
                region_dice=dice,mean_region_dice=float(np.mean(list(dice.values()))) if dice else None,
                drawing_contact=drawing_contact(root,manifest,result),cases=cases,
                review=result["review"],simulation=result["simulation"],usage=result["usage"],
                discovery=discovery.discover(root,key,batch))
