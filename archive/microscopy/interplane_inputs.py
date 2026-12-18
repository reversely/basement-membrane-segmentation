"""Create target-blind TEM contexts and independent, unfitted reference banks."""
from itertools import islice

import numpy as np
from scipy import ndimage as ndi

from . import acquire, images, patches, records, sectioning as op

X = np.arange(-400,401,5)
Y = op.STATIONS
HIDDEN = abs(Y)<=20
CONTEXT = abs(Y)>=50


def group(record):
    return next((f["group"] for f in acquire.MANIFEST["fields"].values()
                 if record["array"].split("-")[0]==f["image"]["sha256_uint8_c_order"]),None)


def plane(root,r):
    a = images.array(root,r["array"])
    if images.digest(a)!=r["array"].split("-")[0] or a.shape!=(r["height"],r["width"]):
        raise ValueError("Invalid acquisition "+r["name"])
    return a if a.dtype==np.uint8 else (a>>8).astype("uint8")


def dark_mask(raw,pitch):
    # The legacy SBF ensemble was fit on TEM tissue, including evaluation fields.
    # Neither reference bank uses trained weights, scores or manual drawings.
    sy,sx = np.array(pitch[::-1],float)
    smooth = ndi.gaussian_filter(raw.astype("f"),[12/sy,12/sx])
    contrast = ndi.gaussian_filter(smooth,[60/sy,60/sx])-smooth
    threshold = float(np.quantile(contrast,.925))
    return contrast>threshold,threshold


def serial_bank(root,serial,step):
    receipts = {}
    for r in serial:
        mask,threshold = dark_mask(plane(root,r),r["pitch"])
        receipts[r["name"]] = dict(product=acquire.product(root,mask=mask),threshold=threshold,input=r["array"])
    sources,failed = patches.sources(root,serial,receipts,step)
    return dict(sources=sources,masks=receipts,exclusions=failed),projections(root,sources)


def projections(root,sources):
    refs = []
    for s in sources:
        s["id"] = records.digest(s)
        data = acquire.load(root,s["product"])
        poses = op.sweep(5)
        for i,p in enumerate(poses):
            image = op.render(data["field"],s["spacing"],p)
            refs.append(dict(parent=s["id"],name=s["name"],index=i,pose=p,image=image))
    return refs


def tem_bank(root,r):
    mask,threshold = dark_mask(plane(root,r),r["pitch"])
    x,y = np.meshgrid(X,Y)
    refs,used = [],set()
    for window in islice(acquire.windows(mask,r["pitch"]),400):
        frame = window["frame"]
        if window["trace"] in used or not acquire.crop_ok(frame,mask.shape,410,110):
            continue
        used.add(window["trace"])
        refs.append(dict(parent=r["array"],name=r["name"],group=group(r),index=window["trace"],
                         threshold=threshold,frame=frame,image=acquire.sample(mask,frame,x,y).astype("f")))
        if len(refs)==24:
            break
    return refs


def design(shape,pitch):
    """Fix all withheld bands from dimensions and pitch, before viewing the field."""
    h,w = shape
    x,y = pitch
    if not (1<=min(x,y)<=max(x,y)<=20) or w*x<1000 or h*y<300:
        return [],np.zeros(h,bool)
    n = min(16,int(h*y/300))
    centres = np.linspace(120/y,h-1-120/y,n).round().astype(int)
    withheld = np.zeros(h,bool)
    for centre in centres:
        withheld |= abs(np.arange(h)-centre)*y<=30
    return centres.tolist(),withheld


def censor(raw,withheld):
    # Copy only allowed rows, including for preprocessing and score normalization.
    allowed = np.flatnonzero(~withheld)
    if not allowed.size:
        raise ValueError("No visible flanks")
    out = np.empty(raw.shape,raw.dtype)
    out[allowed] = raw[allowed]
    blocked = np.flatnonzero(withheld)
    before = allowed[np.searchsorted(allowed,blocked)-1]
    after = allowed[np.searchsorted(allowed,blocked)]
    out[blocked] = ((out[before].astype(float)+out[after])/2).astype(raw.dtype)
    return out


def edge(line,pitch,centre=0,prior=None):
    """Opposing native gradients around one dark trough. Abstain on weak evidence."""
    smoothed = ndi.gaussian_filter1d(line.astype(float),max(.65,8/pitch))
    x = (np.arange(len(line))-len(line)//2)*pitch
    if prior is not None:
        centre = sum(prior)/2
    zone = np.flatnonzero(abs(x-centre)<=60)
    if not len(zone):
        return None
    trough = zone[np.argmin(smoothed[zone]+.12*abs(x[zone]-centre))]
    d = np.diff(smoothed)
    mid = x[:-1]+pitch/2
    left = np.flatnonzero((mid<x[trough]) & (mid>=x[trough]-115))
    right = np.flatnonzero((mid>x[trough]) & (mid<=x[trough]+115))
    if not len(left) or not len(right):
        return None
    a,b = left[np.argmin(d[left])],right[np.argmax(d[right])]
    if min(-d[a],d[b])<max(1.5,np.median(abs(d))*1.25) or not 15<=mid[b]-mid[a]<=200:
        return None
    if prior is not None and max(abs(mid[a]-prior[0]),abs(mid[b]-prior[1]))>35:
        return None
    return [float(mid[a]),float(mid[b])]


def contexts(raw,pitch,fold,extent,limit=4):
    centres,withheld = design(raw.shape,pitch)
    if not centres:
        return [],dict(reason="Need 1–20 nm/px, at least 1000 × 300 nm")
    safe = censor(raw,withheld)
    px,py = pitch
    if fold and px==py:
        scores = acquire.predict(safe,px,[fold])
        method = "W excluding "+fold
    else:
        scores = ndi.gaussian_filter(safe.astype("f"),(60/py,60/px))-safe
        method = "local contrast"
    radius = int(np.ceil(400/px))
    sites = []
    for centre in centres:
        ys = centre+np.rint(Y/py).astype(int)
        rows = [int(i) for i in np.flatnonzero(CONTEXT & (abs(Y)<=extent))]
        # Multiple stations can land on the same native row. Count it once.
        rows = sorted({int(ys[i]):i for i in rows}.values())
        if withheld[ys[rows]].any() or not withheld[ys[HIDDEN]].all():
            continue
        strength = np.minimum(*[scores[ys[[i for i in rows if sign*Y[i]>0]]].mean(0)
                                for sign in (-1,1)])
        strength = ndi.gaussian_filter1d(strength,15/px)
        peaks = np.flatnonzero(strength==ndi.maximum_filter1d(strength,2*int(100/px)+1))
        peaks = peaks[(peaks>=radius)&(peaks<safe.shape[1]-radius)]
        for col in sorted(peaks,key=lambda i:-strength[i])[:12]:
            edges = [edge(safe[ys[i],col-radius:col+radius+1],px) if i in rows else None for i in range(len(Y))]
            counts = [sum(edges[i] is not None for i in rows if sign*Y[i]>0) for sign in (-1,1)]
            if min(counts)<2:
                continue
            sites.append(dict(x=int(col),y=centre,rows=ys.tolist(),radius=radius,
                              strength=float(strength[col]),context=edges,stations=rows))
            break
    sites.sort(key=lambda s:(-s["strength"],s["y"]))
    return sites[:limit],dict(method=method,censored=images.digest(safe),withheld=np.flatnonzero(withheld).tolist(),
                              centres=centres,eligible=len(sites),selected=min(len(sites),limit))
