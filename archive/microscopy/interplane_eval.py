"""Reveal the image and drawing only after all field predictions are immutable."""
from collections import defaultdict

import numpy as np

from . import acquire, conditional, images, interplane as study_db, interplane_inputs as inputs, records, store

METHODS = ("image","linear","tem","geometry")
GUIDES = ("native","linear","tem","geometry")


def counts(mask,drawing):
    tp = int(np.count_nonzero(mask & drawing))
    predicted,marked = int(mask.sum()),int(drawing.sum())
    return dict(intersection=tp,predicted=predicted,marked=marked,pixels=int(mask.size),
                dice=2*tp/(predicted+marked) if predicted+marked else None,
                error=(predicted+marked-2*tp)/mask.size)


def pooled(rows):
    tp,pred,marked,pixels = (sum(r[k] for r in rows) for k in ("intersection","predicted","marked","pixels"))
    return dict(dice=2*tp/(pred+marked) if pred+marked else None,
                error=(pred+marked-2*tp)/pixels if pixels else None,
                predicted=pred,marked=marked,pixels=pixels,intersection=tp)


def guidance(lines,original,x,px,proposal):
    revised = original.copy()
    decisions = []
    for j,line in enumerate(lines):
        prior = conditional.intercept(proposal[j]) if proposal is not None else None
        if prior:
            prior = [v+200 for v in prior]  # proposal spans -200..200 nm
        if proposal is not None and not prior:
            decisions.append("No single proposed band")
            continue
        pair = inputs.edge(line,px,prior=prior)
        changes = np.flatnonzero(np.diff(original[j]))
        if not original[j].any():
            decisions.append("Gap preserved")
        elif original[j,0] or original[j,-1] or len(changes)!=2:
            decisions.append("Ambiguous localization")
        elif pair is None or not -200<=pair[0]<pair[1]<=200:
            decisions.append("Weak or distant transitions")
        else:
            candidate = (x>=pair[0]) & (x<pair[1])
            if not (candidate & original[j]).any():
                decisions.append("Different route")
                continue
            revised[j] = candidate
            decisions.append("Supported")
    return revised,decisions


def reveal(root,r,site,prediction,raw,mask,drawing):
    px,py = r["pitch"]
    radius = site["radius"]
    xs = np.arange(-radius,radius+1)
    ys = np.asarray(site["rows"])
    lines = raw[ys[:,None],site["x"]+xs]
    original = mask[ys[:,None],site["x"]+xs]
    # Only one vote per native sample when the station grid is finer than the input.
    idx = np.array(sorted({int(ys[i]):int(i) for i in sorted(conditional.U,key=lambda i:-abs(int(i)-10))}.values()))
    use = abs(xs*px)<=200
    native_x = xs[use]*px
    nearest = np.rint(native_x/5).astype(int)+40
    observed = original[idx][:,use]
    truth = drawing[ys[idx,None],site["x"]+xs[use]] if drawing is not None else None
    products = dict(lines=lines,original=original,rows=idx,transverse=native_x,localization=observed)
    if truth is not None:
        products["drawing"] = truth
    pairs = [inputs.edge(line,px) for line in lines]
    products["boundaries"] = np.array([((xs*px>=a[0]) & (xs*px<a[1])) if a else np.zeros(len(xs),bool)
                                       for a in pairs])
    decisions = {}
    methods = {"image":observed}
    for guide in GUIDES:
        prior = None
        if guide!="native":
            values = prediction["linear"] if guide=="linear" else prediction[guide]["agreement"]
            if values is None:
                continue
            prior = np.array(values)[idx-conditional.U[0]]
            methods[guide] = prior[:,nearest]>=.5
        revised,decisions[guide] = guidance(lines[idx],observed,native_x,px,prior)
        methods["guided_"+guide] = revised
    scores = {k:counts(v,truth) for k,v in methods.items()} if truth is not None else {}
    disagreement = None
    if "geometry" in methods:
        disagreement = float((observed!=methods["geometry"]).mean())
    return dict(product=acquire.product(root,**products,**methods),scores=scores,edges=pairs,
                native_rows=idx.tolist(),decisions=decisions,disagreement=disagreement,
                supported_edges=sum(p is not None for p in pairs),changed_pixels={
                    k:int((v!=observed).sum()) for k,v in methods.items() if k.startswith("guided_")})


def summarize(cases):
    all_methods = METHODS+tuple("guided_"+g for g in GUIDES)
    eligible = [row for row in cases if all(k in row["scores"] for k in all_methods)]
    fields,regions = {},defaultdict(list)
    for name in sorted({r["field"] for r in eligible}):
        part = [row for row in eligible if row["field"]==name]
        fields[name] = {k:pooled([r["scores"][k] for r in part]) for k in all_methods}
        regions[part[0]["group"]].append(name)
    def mean(data):
        values = [x for x in data if x is not None]
        return sum(values)/len(values) if values else None
    groups = {g:{k:mean([fields[n][k]["dice"] for n in names]) for k in all_methods} for g,names in regions.items()}
    macro = {k:mean([v[k] for v in groups.values()]) for k in all_methods}
    contrasts = {}
    for mode in ("linear","tem","image"):
        delta = [r["scores"][mode]["error"]-r["scores"]["geometry"]["error"] for r in eligible]
        contrasts[mode] = dict(lower_error=sum(x>0 for x in delta),higher_error=sum(x<0 for x in delta),
                               tied=sum(x==0 for x in delta),mean_error_reduction=mean(delta))
    return dict(total=len(cases),annotated=sum(bool(r["scores"]) for r in cases),paired=len(eligible),
                availability={k:sum(k in r["scores"] for r in cases) for k in all_methods},
                marked_sites=sum(r["scores"]["image"]["marked"]>0 for r in eligible),
                fields=fields,region_dice=groups,mean_region_dice=macro,geometry_vs=contrasts,
                gap_truth=None,boundary_truth=None,cases=cases)


def evaluate(root,key,study,plan):
    locked = study_db.read(root,key,study,"locked")
    if set(locked)!=set(plan["group"]):
        raise ValueError("Predictions incomplete")
    with store.database(root) as db:
        predictions = records.analysis(db,key,plan["batch"])["result"]["predictions"]
    all_cases = []
    serial = study_db.read(root,key,study,"serial")
    checks = {}
    for r in store.catalog(root,key)["records"]:
        name = r["name"]
        if r["kind"]=="SBF-SEM" and r.get("drawing") and not plan.get("parent"):
            reference = images.array(root,r["drawing"])>0
            checks[name] = counts(acquire.cached_mask(root,serial["masks"][name]),reference)
        if name not in locked:
            continue
        frozen = study_db.read(root,key,study,"prediction",name)
        if records.digest(frozen)!=locked[name]:
            raise ValueError("Prediction mismatch")
        if name not in predictions or predictions[name]["input"]!=r["array"]:
            study_db.append(root,key,study,"excluded",dict(reason="No valid original segmentation"),name)
            continue
        raw = inputs.plane(root,r)
        original = acquire.cached_mask(root,predictions[name])
        drawing = images.array(root,r["drawing"])>0 if r.get("drawing") else None
        for i,(site,pred) in enumerate(zip(frozen["sites"],frozen["predictions"],strict=True)):
            case = name+"-"+str(i+1)
            result = reveal(root,r,site,pred,raw,original,drawing)
            result.update(id=case,field=name,index=i,group=frozen["group"],origin=[site["x"],site["y"]],
                          prediction=locked[name],original=predictions[name]["product"],drawing=r.get("drawing"))
            study_db.append(root,key,study,"reveal",result,case)
            all_cases.append({k:result[k] for k in ("id","field","group","index","origin","scores",
                                                    "disagreement","supported_edges","changed_pixels")})
    return dict(**summarize(all_cases),serial=checks)
