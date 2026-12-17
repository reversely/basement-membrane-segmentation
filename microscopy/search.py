"""Frozen candidate search, trial receipts and review-order controls."""
import math
import random
from collections import Counter, deque

import numpy as np
from scipy import ndimage as ndi

from . import acquire, investigate, records, sectioning as op


def projection_hash(array):
    return acquire.images.digest(np.ascontiguousarray(array))


def bank_for(root, source, pixel):
    data = acquire.load(root,source["product"])
    poses = op.sweep(pixel)
    stack = np.stack([op.render(data["field"],source["spacing"],p) for p in poses])
    product = acquire.product(root,projections=stack)
    return dict(poses=poses,product=product,stack=stack,profiles=[op.measure(a,pixel) for a in stack],
                masks=data["masks"])


def trace_path(mask, xy):
    # A global component can join far outside the projected interruption.
    # Search only within 35 nm of the segment, including the two flank windows.
    a,b = xy
    vector = b-a
    if not vector.any():
        return []
    y,x = np.nonzero(mask)
    points = np.column_stack((x,y))
    t = np.clip(((points-a) @ vector)/(vector @ vector),0,1)
    near = np.linalg.norm(points-a-t[:,None]*vector,axis=1)<=7
    allowed = set(map(tuple,points[near].tolist()))
    def anchor(point):
        return min(allowed,key=lambda q:((point[0]-q[0])**2+(point[1]-q[1])**2,q))
    if not allowed:
        return []
    start,end = anchor(a),anchor(b)
    if start==end or np.linalg.norm(a-start)>7 or np.linalg.norm(b-end)>7:
        return []
    queue = deque([start])
    parents = {start:None}
    while queue:
        point = queue.popleft()
        if point==end:
            path = []
            while point is not None:
                path.append(list(point))
                point = parents[point]
            return path[::-1]
        x,y = point
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                if (i,j) in allowed and (i,j) not in parents:
                    parents[i,j] = point
                    queue.append((i,j))
    return []


def support(source, masks, profile, p):
    if not profile["gaps"]:
        return dict(status="no projected gap",paths=[])
    first,last = min(profile["gaps"])-1,max(profile["gaps"])+1
    if profile["centres"][first] is None or profile["centres"][last] is None:
        return dict(status="unknown",paths=[])
    anchors = np.array([[profile["centres"][i],int(op.STATIONS[i]),0,1] for i in (first,last)])
    mapped = (op.transform(p) @ anchors.T).T
    paths = []
    for face,mask in zip(source["faces"],masks):
        if not face["supported"] or np.max(abs(mapped[:,2]-face["z"]))>source["spacing"][0]+p["slab"]/2:
            continue
        xy = np.rint(mapped[:,:2]/source["spacing"][1:][::-1]+(np.array(mask.shape[::-1])-1)/2).astype(int)
        if np.any(xy<0) or np.any(xy>=mask.shape[::-1]):
            continue
        track = trace_path(mask,xy)
        if track:
            paths.append(dict(face=face["name"],z=face["z"],path=track))
    adjacent = any(abs(b["z"]-a["z"]-source["spacing"][0])<1e-6 for a,b in zip(paths,paths[1:]))
    return dict(status="continuous" if adjacent else "unknown",paths=paths,anchors=mapped.tolist())


def trial(search, source, p, image, profile, metric, product, index, parent=None,
          actor="numerical worker",reason="frozen grid"):
    return dict(id=records.uid(),run=search,source=source["id"],name=source["name"],
                parent=parent,actor=actor,reason=reason,pose=p,matrix=op.transform(p).tolist(),
                projection=projection_hash(image),product=product,index=index,profile=profile,metric=metric)


def extra(root, target, source, parent, p, model, actor, reason, persist=True):
    data = acquire.load(root,source["product"])
    image = op.render(data["field"],source["spacing"],p)
    profile = op.measure(image,p["pixel"])
    metric = op.compare(target["features"],profile,target["kind"])
    op.score(metric,model)
    receipt = acquire.product(root,projections=image[None]) if persist else None
    result = trial(parent["run"],source,p,image,profile,metric,receipt,0,parent["id"],actor,reason)
    result["serial"] = support(source,data["masks"],profile,p)
    return result,image


def search(root, batch, target, pool, banks, model, plan):
    uid = records.uid()
    kind = target["kind"]
    query = dict(id=uid,workspace=plan["workspace"],target=target["id"],pool=records.digest(pool),
                 candidates=[s["id"] for s in pool],kind=kind,protocol=plan["protocol"],
                 baseline=plan["operator"],model=records.digest(model),features=op.FEATURES,
                 seed=107,budget=12,eligibility=plan["eligibility"])
    ranking = op.retrieve(target["features"],{k:v["profiles"] for k,v in banks.items()},kind,model)
    links, trials = [],[]
    for row in ranking:
        name = row["source"]
        source = next(s for s in pool if s["name"]==name)
        bank = banks[name]
        cuts = []
        tied = []
        for i,metric in enumerate(row["trials"]):
            op.score(metric,model)
            t = trial(uid,source,bank["poses"][i],bank["stack"][i],bank["profiles"][i],
                      metric,bank["product"],i)
            t["serial"] = support(source,bank["masks"],t["profile"],t["pose"])
            if i in row["ties"]:
                tied.append(t)
            cuts.append(t)
        trials.extend(cuts)
        winner = cuts[row["best"]["index"]]
        evidence = {t["serial"]["status"] for t in tied}
        links.append(dict(id=records.uid(),stable=records.digest([target["name"],source["name"],plan["workspace"]]),
                          run=uid,target=target["id"],source=source["id"],name=name,
                          trials=[t["id"] for t in cuts],best=winner["id"],ties=[t["id"] for t in tied],
                          baseline=row.get("baseline_rank"),learned=row.get("learned_rank"),
                          serial=next(iter(evidence)) if len(evidence)==1 else "unresolved",
                          actor="numerical worker",relation="morphological analogue",previous=None,
                          reason="lowest eligible residual" if tied else "no eligible pose"))
    return query,links,trials


def propose(root, target, links, trials, banks, model):
    eligible = [l for l in links if l["baseline"]]
    if len(eligible)<2:
        return dict(id=records.uid(),status="unresolved",reason="fewer than two eligible candidates")
    pair = eligible[:2]
    views = [acquire.load(root,target["product"])["raw"]]
    descriptors = []
    for link in pair:
        t = trials[link["best"]]
        descriptors.append(dict(name=link["name"],error=t["metric"]["error"],coverage=t["metric"]["measured"],
                                angle=t["pose"]["angle"],slab=t["pose"]["slab"]))
        projected = banks[t["name"]]["stack"][t["index"]]
        picture = np.nan_to_num(projected,nan=.35)
        views.append(ndi.zoom(picture,(121/21,201/picture.shape[1]),order=0)*255)
    image = np.hstack(views).astype("uint8")
    try:
        decision = investigate.request(target,*descriptors,image,model=model)
    except (OSError,ValueError,KeyError,TimeoutError) as exc:
        return dict(id=records.uid(),status="unavailable",reason=str(exc),model=model)
    choice = decision["choice"]
    parent,competitor = sorted(pair,key=lambda l:l["name"]!=choice["source"])
    change,z,question = investigate.TOOLS[choice["action"]]
    original = trials[parent["best"]]
    p = dict(original["pose"],angle=original["pose"]["angle"]+change,depth=z)
    return dict(**decision,id=records.uid(),status="requested",parent=parent["best"],
                competitor=competitor["best"],pose=p,distinction=question,
                image=acquire.product(root,image=image))


def order_review(summaries):
    gaps = sorted([r for r in summaries if r["kind"]=="gap" and r["separation"] is not None],
                  key=lambda r:(-r["separation"],r["name"]))
    def order(votes):
        return [r["name"] for r in sorted(gaps,key=lambda r:not votes.get(r["name"]))]
    rng = random.Random(107)
    orders = {"TEM":order({})}
    for mode in ("baseline","learned","refined"):
        votes = {r["name"]:r["votes"][mode]["continuous"] for r in gaps}
        orders[mode] = order(votes)
        if mode=="baseline":
            for group in {r["eligible"] for r in gaps}:
                keys = [r["name"] for r in gaps if r["eligible"]==group]
                shuffled = [votes[k] for k in keys]
                rng.shuffle(shuffled)
                votes.update(zip(keys,shuffled))
            orders["shuffled"] = order(votes)
    for r in gaps:
        r["positions"] = {k:names.index(r["name"])+1 for k,names in orders.items()}
    return dict(orders=orders,budget=math.ceil(len(gaps)*.2),seed=107,
                outcomes=None,reason="No independent blinded TEM outcomes")


def summarize(target, query, links, trials, decision, followup):
    eligible = [l for l in links if l["baseline"]]
    votes,orders = {},{}
    for mode in ("baseline","learned","refined"):
        def metric(link):
            best = trials[link["best"]]["metric"]
            if mode=="refined" and followup and followup["parent"]==link["best"]:
                other = followup["metric"]
                if not other["exclusion"] and op.order(other,target["kind"])<op.order(best,target["kind"]):
                    return other
            return best
        ranked = sorted(eligible,key=lambda l:l["learned"] if mode=="learned" else
                        (op.order(metric(l),target["kind"]),l["name"]))
        orders[mode] = [l["name"] for l in ranked]
        evidence = Counter(l["serial"] if metric(l) is trials[l["best"]]["metric"] else
                           followup["serial"]["status"] for l in ranked[:3])
        votes[mode] = dict(continuous=evidence["continuous"],unknown=evidence["unknown"],
                           conflicting=evidence["unresolved"],total=min(len(ranked),3))
    return dict(name=target["name"],target=target["id"],kind=target["kind"],search=query["id"],
                separation=target["separation"],orders=orders,votes=votes,eligible=len(eligible),
                trial=eligible[0]["best"] if eligible else None,decision=decision,followup=followup and followup["id"])
