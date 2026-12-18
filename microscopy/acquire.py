"""Held-region W inference and patch extraction. Coordinates are always x,y in native pixels."""
import hashlib
import json
import sys
import uuid
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from skimage.registration import phase_cross_correlation

from . import images, store
from .nomad_data import PROJECT

sys.path.insert(0, str(PROJECT / "src"))
from nomad_harness import methods, geometry

HEADS = json.loads(Path(__file__).with_name("native_w.json").read_text())
MANIFEST = json.loads((PROJECT/"docs/reference/nomad_inputs.json").read_text())
MODEL = images.digest(store.packed(HEADS).encode())
OPERATOR = images.digest(Path(__file__).read_bytes()+Path(methods.__file__).read_bytes())


def product(root, **arrays):
    folder = root/"products"
    folder.mkdir(exist_ok=True)
    temp = folder / (str(uuid.uuid4())+".tmp")
    with temp.open("wb") as out:
        np.savez_compressed(out, **arrays)
    with temp.open("rb") as stream:
        key = hashlib.file_digest(stream, "sha256").hexdigest()
    target = folder / (key+".npz")
    if target.exists() and images.digest(target.read_bytes()) == key:
        temp.unlink()
    else:
        temp.replace(target)
    return key


def load(root, key):
    path = root/"products"/(key+".npz")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != key:
            raise ValueError("Corrupt scientific artifact "+key)
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


def predict(image, pitch, folds):
    # Tile large planes with the largest physical filter as halo.
    heads = [HEADS[k] for k in folds]
    slopes = np.array([np.ravel(h["coefficients"])/h["scale"] for h in heads])
    offsets = [h["intercept"][0] - m @ h["mean"] for m,h in zip(slopes,heads)]
    weights = slopes.mean(0).astype("f")
    margin = round(500/pitch)+1
    output = np.empty(image.shape, "f")
    for row in range(0,len(image),384):
        start = max(0,row-margin)
        region = image[start:row+384+margin]
        features = methods.features(region, pitch, "W", "native")
        scores = np.einsum("ijk,k->ij",features,weights)+np.float32(np.mean(offsets))
        output[row:row+384] = scores[row-start:row-start+384]
    return output


def segment(root, r):
    key = images.digest(store.packed([r["array"],r["pitch"],r["kind"],MODEL,OPERATOR]).encode())
    folder = root/"predictions"
    folder.mkdir(exist_ok=True)
    cache = folder/(key+".json")
    raw = images.array(root,r["array"])
    if images.digest(raw) != r["array"].split("-")[0]:
        raise ValueError("Raw hash mismatch")
    if cache.exists():
        try:
            receipt = json.loads(cache.read_text())
            if (receipt["input"]!=r["array"] or receipt["calibration"]!=r["pitch"] or
                    receipt["operator"]!=OPERATOR or receipt["model"]!=MODEL):
                raise ValueError("Stale mask")
            load(root, receipt["product"])
            return receipt
        except (OSError, ValueError, KeyError):
            pass
    x,y = r["pitch"]
    if not 1 <= min(x,y) <= max(x,y) <= 40 or max(x,y)/min(x,y)>4:
        raise ValueError("Outside W sampling protocol (1–40 nm/px, aspect ratio ≤4)")
    groups = [v["group"] for v in MANIFEST["fields"].values()
              if v["image"]["sha256_uint8_c_order"] == r["array"].split("-")[0]]
    folds = groups or sorted(HEADS)
    plane = raw if raw.dtype == np.uint8 else (raw >> 8).astype("uint8")
    grid = plane if x == y else ndi.zoom(plane,(y/x,1),order=1)
    scores = predict(grid, x, folds)
    if x != y:
        scores = ndi.zoom(scores,(len(plane)/len(grid),1),order=1)
    # W ranks context. Local dark contrast favours bands over broad dark compartments.
    local = ndi.gaussian_filter(plane.astype("f"),(60/y,60/x))-plane
    rank = scores/max(float(scores.std()),1e-5)+local/max(float(local.std()),1)
    smooth = ndi.gaussian_filter(rank,(15/y,15/x))
    threshold = float(np.quantile(smooth,.925))
    mask = smooth > threshold
    labels,n = ndi.label(mask,np.ones((3,3)))
    areas = np.bincount(labels.ravel())
    mask &= areas[labels]*x*y >= 2400
    receipt = dict(input=r["array"],calibration=r["pitch"],operator=OPERATOR,model=MODEL,
                   folds=folds,threshold=threshold,pixels=int(mask.sum()),components=n,
                   product=product(root,mask=mask,score=scores.astype("float16")))
    temp = folder/(str(uuid.uuid4())+".tmp")
    temp.write_text(store.packed(receipt))
    temp.replace(cache)
    return receipt


def cached_mask(root, receipt):
    return load(root,receipt["product"])["mask"]


def drift(root, serial):
    planes = []
    for r in serial:
        image = images.array(root,r["array"])[::3,::3].astype("f")
        planes.append(image-ndi.gaussian_filter(image,4))
    shifts = [np.zeros(2)]
    for a,b in zip(planes,planes[1:]):
        dyx = phase_cross_correlation(a,b,normalization=None)[0]*3
        shifts.append(shifts[-1]+dyx[::-1])
    return np.array(shifts)-shifts[len(shifts)//2]


def windows(mask, pitch):
    traces = []
    for path in geometry.chains(skeletonize(mask)):
        if len(path)*max(pitch)*1.42 < 200:
            continue
        xy = path[:,::-1]*pitch
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
        if arc[-1] >= 200:
            traces.append((arc,xy))
    traces.sort(key=lambda t:-t[0][-1])
    for number,(arc,xy) in enumerate(traces):
        for start in np.arange(0,arc[-1]-199.999,100):
            sample = np.array([np.interp(start+np.arange(0,201,10),arc,axis) for axis in xy.T]).T
            tangent = sample[15]-sample[5]
            if np.linalg.norm(tangent) < 60:
                continue
            tangent /= np.linalg.norm(tangent)
            if tangent[1] < 0:
                tangent *= -1
                sample = sample[::-1]
            normal = np.array([tangent[1],-tangent[0]])
            matrix = np.column_stack((normal,tangent,sample[10]))/np.array(pitch)[:,None]
            yield dict(trace=number, bounds=[float(start),float(start+200)], frame=matrix.tolist(),
                       trace_nm=sample.tolist(),tortuosity=float(200/max(1,np.linalg.norm(sample[-1]-sample[0]))))


def sample(array, frame, x, y, order=0, missing=0):
    u,v = np.asarray(frame) @ np.array([x.ravel(),y.ravel(),np.ones(x.size)])
    return ndi.map_coordinates(array,[v,u],order=order,cval=missing).reshape(x.shape)


def grid(span, pitch):
    return np.arange(-int(np.ceil(span/pitch)),int(np.ceil(span/pitch))+1)*pitch


def crop_ok(frame, shape, half_x, half_y):
    corners = np.array(frame) @ np.array([[-half_x,half_x,half_x,-half_x],
                                           [-half_y,-half_y,half_y,half_y],[1,1,1,1]])
    return bool(np.all(corners>=0) and np.all(corners<np.array(shape[::-1])[:,None]-1))
