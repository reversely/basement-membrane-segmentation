"""Leave one real serial acquisition out. Prediction never reads a held image or drawing.

Each forecast runs in its own interpreter. The evaluator opens raw targets only
after the six prediction artifacts and their joint receipt have been sealed.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
import scipy
from scipy import ndimage
from scipy.interpolate import PchipInterpolator
from skimage.registration import phase_cross_correlation

from microscopy import interplane_inputs as inputs, nomad_data, virtual_section

ROOT = nomad_data.PROJECT
FACES = tuple(range(25, 32))
TARGETS = FACES[1:]
PITCH = 7
SIDE = 512
PAD = 48
ORIGINS = [(x-SIDE//2, y-SIDE//2) for y in (678,2034,3390) for x in (773,2319,3865)]
ARMS = ("cubic", "linear", "nearest")
ALL = (*ARMS, "image_only")
STORE = ROOT/".nomad/microscopy-validation/withheld"
REPORT = ROOT/"docs/progress/validation/planes.json"
STEP_PX = 7
HALF_LINE = 28


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False, indent=2)+"\n").encode()


def image(face, marked=False):
    key = f"{face:04d}"+("_Basalamina" if marked else "")
    relative = "SEM_nxs_files/03_Image_sequence_sorted_Hackathon"+key+".nxs"
    root = ROOT/".nomad/microscopy"
    if not (root/"source"/Path(relative).name).exists() and not (ROOT/".nomad/inputs/nomad"/relative).exists():
        raise FileNotFoundError("Import the pinned NeXus files with interplane microscopy import-lung")
    return nomad_data.read(root,relative,key,marked=marked)[0]


def drift(reference, moving, gap):
    """Estimate integer translation in y,x to align two *retained* planes."""
    a, b = [x[::4,::4].astype("f") for x in (reference,moving)]
    a -= ndimage.gaussian_filter(a,4)
    b -= ndimage.gaussian_filter(b,4)
    shift = phase_cross_correlation(a,b,normalization=None)[0]*4
    if not np.isfinite(shift).all() or np.max(abs(shift)) > 48*gap:
        raise ValueError("Ambiguous source registration")
    return shift.astype(int)


def offsets(sources, target):
    if sorted(sources) != [i for i in FACES if i!=target]:
        raise ValueError("Expected exactly six sources and no held pixels")
    ids = sorted(sources)
    shifts = {ids[0]:np.zeros(2,dtype=int)}
    for i,j in zip(ids,ids[1:]):
        shifts[j] = shifts[i]+drift(sources[i],sources[j],j-i)
    centre = (2*shifts[30]-shifts[29] if target==31
              else (shifts[target-1]+shifts[target+1])/2)
    return {i:np.rint(centre-shift).astype(int) for i,shift in shifts.items()}


def segment(raw,x,y):
    patch = raw[y-PAD:y+SIDE+PAD,x-PAD:x+SIDE+PAD]
    if patch.shape != (SIDE+2*PAD,)*2:
        raise ValueError("Registration outside acquired support")
    return inputs.dark_mask(patch,[PITCH,PITCH])[0]


def forecast(ids, masks, target):
    """Evaluate signed distances at an interior index or extend the endpoint tangent."""
    if ids != [i for i in FACES if i!=target]:
        raise ValueError("Source order mismatch")
    field = virtual_section.reconstruct(masks,[1,PITCH,PITCH])
    if not np.isfinite(field).all():
        raise ValueError("Empty or unsupported source tile")
    interp = PchipInterpolator(ids,field,extrapolate=False)
    prev = ids.index(target-1)
    if target==31:
        candidate = field[-1]+interp.derivative()(30)
        linear = 2*field[-1]-field[-2]
    else:
        candidate = interp(target)
        linear = (field[prev]+field[prev+1])/2
    return dict(cubic=candidate<=0,linear=linear<=0,nearest=field[prev]<=0)


def publish(folder, data, ext):
    """Return an immutable content address. Existing files must match."""
    name = digest(data)+"."+ext
    path = folder/name
    if path.exists():
        if digest(path.read_bytes())!=digest(data):
            raise ValueError("Corrupt prior artifact")
        return name
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())
    Path(out.name).replace(path)
    return name


def packed(folder,masks):
    data = io.BytesIO()
    np.savez_compressed(data,**{key:np.packbits(arr,axis=-1) for key,arr in masks.items()})
    return publish(folder,data.getvalue(),"npz")


def read_verified(folder,name):
    raw = (folder/name).read_bytes()
    if digest(raw) != name.split(".")[0]:
        raise ValueError("Invalid lock digest")
    return raw


def predict(folder,target):
    if target not in TARGETS:
        raise ValueError("Unknown target")
    ids = [i for i in FACES if i!=target]
    sources = {i:image(i) for i in ids}
    dyx = offsets(sources,target)
    outputs = {k:[] for k in ARMS}
    for x,y in ORIGINS:
        masks = [segment(sources[i],x+dyx[i][1],y+dyx[i][0]) for i in ids]
        for key,pred in forecast(ids,masks,target).items():
            outputs[key].append(pred[PAD:-PAD,PAD:-PAD])
    plan = dict(target=target,source_faces=ids,
                source_offsets_yx_px={str(k):v.tolist() for k,v in dyx.items()},
                mode="extrapolation" if target==31 else "interpolation",
                mask_artifact=packed(folder,outputs))
    return publish(folder,encode(plan),"json")


def freeze(folder):
    folder.mkdir(parents=True,exist_ok=True)
    names = []
    for target in TARGETS:
        command = [sys.executable,"-m","microscopy.validation.planes","--worker",str(target),
                   "--artifacts",str(folder.resolve())]
        name = subprocess.check_output(command,cwd=ROOT,text=True).strip()
        names.append(name)
        print(f"Sealed S{target}  {name}",flush=True)
    source_hashes = {Path(file).name:digest(Path(file).read_bytes().replace(b"\r\n",b"\n"))
                     for file in (__file__, virtual_section.__file__, inputs.__file__, nomad_data.__file__)}
    lock = dict(predictions=names, files=nomad_data.SEM_HASHES, code=source_hashes,
                origins_xy_px=ORIGINS, side_px=SIDE, pitch_nm=PITCH,
                numpy=np.__version__, scipy=scipy.__version__)
    return publish(folder,encode(lock),"json")


def load_predictions(folder,name):
    lock = json.loads(read_verified(folder,name))
    result = []
    for target,receipt in zip(TARGETS,lock["predictions"],strict=True):
        plan = json.loads(read_verified(folder,receipt))
        if plan["target"]!=target or plan["source_faces"]!=[i for i in FACES if i!=target]:
            raise ValueError("Invalid held role")
        with np.load(io.BytesIO(read_verified(folder,plan["mask_artifact"])),allow_pickle=False) as file:
            masks = {k:np.unpackbits(file[k],axis=-1).astype(bool) for k in ARMS}
            if any(m.shape!=(len(ORIGINS),SIDE,SIDE) for m in masks.values()):
                raise ValueError("Invalid mask shape")
        result.append((plan,masks))
    return lock,result


def line_pair(line):
    """A unique interior band near the station, or explicit missing support."""
    changes = np.flatnonzero(np.diff(np.pad(line.astype(int),1))).reshape(-1,2)
    candidates = [(int(a),int(b)) for a,b in changes if abs((a+b-1)/2-HALF_LINE)*PITCH<=60]
    if len(candidates)!=1:
        return None
    a,b = candidates[0]
    if a==0 or b==len(line):
        return None
    return ((a-HALF_LINE-.5)*PITCH,(b-HALF_LINE-.5)*PITCH)


def profiles(raw, masks):
    """A fixed lattice in both orientations. Output shape series by station by edge."""
    lines = []
    for arr in (raw,raw.transpose(0,2,1)):
        for tile in arr:
            for x in range(32,SIDE,64):
                lines.append(tile[28:SIDE-28:STEP_PX,x-HALF_LINE:x+HALF_LINE+1])
    fn = line_pair if masks else lambda line: inputs.edge(line,PITCH)
    return np.array([[fn(r) or (np.nan,np.nan) for r in lane] for lane in lines],float)


def metrics(ref,pred,common=None):
    ok_ref = np.isfinite(ref[:,:,0])
    ok_pred = np.isfinite(pred[:,:,0])
    both = ok_ref & ok_pred
    if common is not None:
        both &= common
    def median(a):
        return round(float(np.median(a)),6) if a.size else None
    def shape(pairs):
        x = pairs.mean(axis=-1)
        dy = STEP_PX*PITCH
        slope = (x[:,2:]-x[:,:-2])/(2*dy)
        return np.arctan(slope), np.diff(x,n=2,axis=1)/dy**2/(1+slope**2)**1.5
    def flanks(a):
        return a[:,2:] & a[:,:-2]
    triplet = flanks(both) & both[:,1:-1]
    angle,curve = shape(pred)
    a0,k0 = shape(ref)
    diff = np.abs((angle-a0+np.pi/2)%np.pi-np.pi/2)
    missing = flanks(ok_ref) & ~ok_ref[:,1:-1]
    bounded = missing & flanks(ok_pred)
    return dict(stations=both.size, image_pairs=int(ok_ref.sum()), predicted_pairs=int(ok_pred.sum()),
                paired=int(both.sum()), coverage=round(float(both.sum()/ok_ref.sum()),6) if ok_ref.any() else None,
                median_abs_edge_nm=median(abs(pred-ref)[both]),
                median_abs_intercept_nm=median(abs(np.diff(pred-ref,axis=-1))[both]),
                triplets=int(triplet.sum()), median_abs_angle_deg=median(np.rad2deg(diff[triplet])),
                median_abs_curvature_per_nm=median(abs(curve-k0)[triplet]),
                image_dropouts=int(missing.sum()), dropout_flanks_reached=int(bounded.sum()),
                dropout_concordant=int((bounded & ~ok_pred[:,1:-1]).sum()),
                dropout_spanned=int((bounded & ok_pred[:,1:-1]).sum()))


def overlap(mask,drawing):
    p, t, h = int(mask.sum()),int(drawing.sum()),int((mask & drawing).sum())
    return dict(predicted=p,marked=t,intersection=h,dice=2*h/(p+t) if p+t else None,
                precision=h/p if p else None,recall=h/t if t else None)


def tiles(raw):
    return np.stack([raw[y:y+SIDE,x:x+SIDE] for x,y in ORIGINS])


def evaluate(folder,name):
    lock,inputs_by_plane = load_predictions(folder,name)
    folds = []
    for plan,masks in inputs_by_plane:
        target = plan["target"]
        raw = image(target)
        masks["image_only"] = np.stack([segment(raw,x,y)[PAD:-PAD,PAD:-PAD] for x,y in ORIGINS])
        plan["image_only_artifact"] = packed(folder,dict(image_only=masks["image_only"]))
        ref = profiles(tiles(raw),False)
        pred = {k:profiles(v,True) for k,v in masks.items()}
        common = np.all([np.isfinite(a[:,:,0]) for a in pred.values()],axis=0)
        drawing = tiles(image(31,True))>0 if target==31 else None
        plan["methods"] = {k:dict(**metrics(ref,pred[k]),common=metrics(ref,pred[k],common),
                                  drawing=overlap(masks[k],drawing) if drawing is not None else None)
                           for k in ALL}
        folds.append(plan)
        print(f"Evaluated S{target}",flush=True)
    return dict(experiment="Withheld SBF-SEM faces",status="completed",lock=name,manifest=lock,folds=folds,
                reference="Native opposing gradients, plus the 0031 drawing within the fixed tiles",
                limitations=["Unpaired modalities","Single exposed drawing","Unknown axial step",
                             "No ground truth for anatomical edges, interruptions or bridges"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker",type=int,help=argparse.SUPPRESS)
    parser.add_argument("--artifacts",type=Path,default=STORE)
    parser.add_argument("--output",type=Path,default=REPORT)
    args = parser.parse_args()
    if args.worker is not None:
        print(predict(args.artifacts,args.worker))
        return
    name = freeze(args.artifacts)
    print("Joint lock",name,flush=True)
    report = evaluate(args.artifacts,name)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(encode(report))
    print(args.output)


if __name__=="__main__":
    main()
