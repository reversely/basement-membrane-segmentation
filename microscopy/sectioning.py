"""Common 21-station comparison and finite-depth sampling in physical xyz."""
import itertools
import math
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation

from .acquire import grid

STATIONS = np.arange(-100,101,10)
FEATURES = ["width_nm","gap_fraction","turn_radians","support_fraction"]


def pose(angle=0, slab=0, pixel=5, depth=0, tilt=0, shift=0, along=0):
    params = locals().copy()
    for name,limit in zip(params,(90,200,40,5000,90,350,250)):
        value = params[name]
        if type(value) not in (int,float) or not -limit <= value <= limit:
            raise ValueError("Invalid "+name)
    if slab < 0 or pixel < 1:
        raise ValueError("Invalid slab or pixel pitch")
    return params


def transform(p):
    matrix = np.eye(4)
    matrix[:3,:3] = Rotation.from_euler("yx",[-p["angle"],p["tilt"]],degrees=True).as_matrix()
    matrix[:3,3] = [p["shift"],p["along"],p["depth"]]
    return matrix


def render(field, spacing, p, rows=STATIONS, step=2):
    # NaN neighbours with exactly zero interpolation weight must not invalidate a measured face.
    matrix = transform(p)
    x,y = np.meshgrid(grid(400,p["pixel"]),rows)
    base = matrix[:3,:2] @ np.stack([x.ravel(),y.ravel()])
    base += matrix[:3,3,None]
    count = max(1,math.ceil(p["slab"]/step))
    occupied = np.zeros(x.size)
    valid = np.ones(x.size,bool)
    origin = (np.array(field.shape)-1)/2
    origin[0] = field.shape[0]//2  # The acquisition at floor(n/2) anchors the serial frame.
    supported = np.isfinite(field)
    data = np.nan_to_num(field)
    partial = not supported.all()
    for offset in ((np.arange(count)+.5)/count-.5)*p["slab"]:
        xyz = base+matrix[:3,2,None]*offset
        coords = xyz[::-1]/np.asarray(spacing)[:,None]+origin[:,None]
        values = map_coordinates(data,coords,order=1,mode="constant",cval=np.nan)
        if partial:
            values[map_coordinates(supported,coords,order=1,output=float)<.999999] = np.nan
        valid &= np.isfinite(values)
        occupied += values<=0
    result = np.where(valid,occupied/count,np.nan)
    return result.reshape(x.shape).astype("f")


def runs(row):
    edges = np.flatnonzero(np.diff(np.pad(row.astype(np.int8),1)))
    return edges.reshape(-1,2)


def measure(occupancy, pixel):
    widths, centres, flags = [], [], []
    for row in occupancy:
        mask = row>=.5
        segments = runs(mask)
        width = centre = None
        if not np.isfinite(row).all():
            flag = "unsupported"
        elif mask[0] or mask[-1]:
            flag = "boundary"
        elif len(segments)>1:
            flag = "multiple"
        elif len(segments)==0:
            flag = "empty"
        else:
            flag = "measured"
            a,b = segments[0]
            width = float((b-a)*pixel)
            centre = float((a+b-len(row))*pixel/2)
        widths.append(width)
        centres.append(centre)
        flags.append(flag)
    gaps = []
    for a,b in runs(np.array(flags)=="empty"):
        if a and b<len(flags) and flags[a-1]==flags[b]=="measured":
            gaps.extend(range(int(a),int(b)))
    return dict(widths=widths,centres=centres,flags=flags,gaps=gaps)


def compare(target, prediction, kind="width"):
    a,b = [np.asarray(m["widths"],float) for m in (target,prediction)]
    joint = np.isfinite(a+b)
    support = np.array([u in ("measured","empty") and v in ("measured","empty")
                        for u,v in zip(target["flags"],prediction["flags"])])
    gaps = [set(m["gaps"]) & set(np.flatnonzero(support)) for m in (target,prediction)]
    union = gaps[0] | gaps[1]
    iou = len(gaps[0]&gaps[1])/len(union) if union else None
    exclusion = None
    if kind == "gap":
        if support.sum()<17:
            exclusion = "under 17 supported rows"
        elif not gaps[0] or joint.sum()<4 or not (joint[:min(gaps[0])].any() and joint[max(gaps[0])+1:].any()):
            exclusion = "missing gap flanks"
    elif joint.sum()<17:
        exclusion = "under 17 measured widths"
    delta = b-a
    error = float(np.median(abs(delta[joint]))) if joint.any() else None
    angles = []
    for m in (target,prediction):
        centres = np.array(m["centres"],float)
        angles.append(np.diff(np.arctan2(np.diff(centres),10)))
    turns = np.abs(angles[0]-angles[1])
    turning = float(np.nanmean(turns)) if np.isfinite(turns).any() else None
    features = [error,float(len(gaps[0]^gaps[1])/max(1,support.sum())),turning,
                abs(int(np.isfinite(a).sum())-int(np.isfinite(b).sum()))/len(a)]
    return dict(coverage=joint.tolist(), support=support.tolist(), measured=int(joint.sum()),
                residual=[float(x) if np.isfinite(x) else None for x in delta],
                error=error, iou=iou, exclusion=exclusion, features=features)


def order(result, kind):
    score = result["error"] if result["error"] is not None else math.inf
    return ((-(result["iou"] or 0),) if kind=="gap" else ())+(score,-result["measured"])


def score(result, model):
    if result["exclusion"]:
        return
    vector = [v if v is not None else model["mean"][i] for i,v in enumerate(result["features"])]
    parts = (np.array(vector)-model["mean"])/model["scale"]*model["coef"]
    result.update(contributions=dict(zip(FEATURES,parts.tolist())),
                  learned=float(model["intercept"]+parts.sum()))


def retrieve(target, bank, kind, model=None):
    ranks = []
    for source, predictions in bank.items():
        trials = []
        for idx,prediction in enumerate(predictions):
            result = compare(target,prediction,kind)
            result["index"] = idx
            trials.append(result)
        valid = [t for t in trials if not t["exclusion"]]
        best = min(valid,key=lambda t:order(t,kind)) if valid else max(trials,key=lambda t:t["measured"])
        tied = [t["index"] for t in valid if order(t,kind)==order(best,kind)]
        if model:
            score(best,model)
        ranks.append(dict(source=source,best=best,ties=tied,trials=trials))
    ranks.sort(key=lambda r:(bool(r["best"]["exclusion"]),order(r["best"],kind),r["source"]))
    eligible = [r for r in ranks if not r["best"]["exclusion"]]
    for i,item in enumerate(eligible,1):
        item["baseline_rank"] = i
    if model:
        for i,item in enumerate(sorted(eligible,key=lambda r:(-r["best"]["learned"],r["source"])),1):
            item["learned_rank"] = i
    return ranks


def sweep(pixel):
    return [pose(angle,slab,pixel) for slab,angle in itertools.product((0,50,80),range(-60,61,5))]
