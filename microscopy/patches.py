"""Native intervals and locally tracked serial components."""
from collections import Counter
import numpy as np
from scipy import ndimage as ndi

from .acquire import cached_mask, crop_ok, drift, grid, images, product, sample, windows
from .sectioning import STATIONS, measure, runs
from .virtual_section import reconstruct

STEP = 5
CENTRE = 100
EXTENT = 60


def view(root, r, mask, frame):
    axis = grid(500,STEP)
    x,y = np.meshgrid(axis,grid(300,STEP))
    raw = images.array(root,r["array"])
    intensities = sample(raw,frame,x,y,1)
    if r["bits"]==16:
        intensities = (intensities>>8).astype("uint8")
    return intensities,sample(mask,frame,x,y)


def component(mask, previous=None):
    labels,_ = ndi.label(mask,np.ones((3,3)))
    if previous is None:
        label = labels[EXTENT,CENTRE]
        if not label:
            return None
        return labels==label
    # Constrain identity to the best overlapping elongated component near the previous path.
    nearby = ndi.maximum_filter(previous,size=21)
    indices,counts = np.unique(labels[nearby & mask],return_counts=True)
    options = []
    for label,count in zip(indices,counts):
        if count < 70:
            continue
        candidate = labels==label
        rows = candidate[EXTENT-20:EXTENT+21].any(axis=1)
        if rows.sum()<15:
            continue
        reach = np.count_nonzero(ndi.maximum_filter(candidate,size=21)&previous)/previous.sum()
        precision = count/candidate.sum()
        if reach >= .22 and precision>=.16:
            options.append((reach+precision,label))
    options.sort(reverse=True)
    if not options or len(options)>1 and options[0][0]-options[1][0]<.05:
        return None
    return labels==options[0][1]


def sources(root, serial, receipts, z, limit=6, reference=None):
    failures = Counter()
    if len(serial)<3:
        return [],{"insufficient_depth":1}
    if len({tuple(r["pitch"]) for r in serial})>1:
        return [],{"inconsistent_calibration":1}
    shifts = drift(root,serial)
    masks = [cached_mask(root,receipts[r["name"]]) for r in serial]
    mid = len(serial)//2
    anchor = serial[mid]
    accepted = []
    for i,window in enumerate(windows(masks[mid],anchor["pitch"])):
        if i>=2500 or len(accepted)>=limit:
            break
        frame = np.array(window["frame"])
        if any(a["trace"]==window["trace"] or np.linalg.norm(
                (np.array(a["frame"])[:,2]-frame[:,2])*anchor["pitch"]) < 500 for a in accepted):
            failures["overlapping neighbourhood"]+=1
            continue
        if reference is not None:
            index,mark = reference
            point = np.rint(frame[:,2]-shifts[index]).astype(int)
            rx,ry = np.ceil(600/np.array(anchor["pitch"])).astype(int)
            x,y = point
            if x<0 or y<0 or not mark[max(0,y-ry):y+ry+1,max(0,x-rx):x+rx+1].any():
                failures["no nearby reference"]+=1
                continue
        faces = []
        for r,mask,shift in zip(serial,masks,shifts):
            local = frame.copy()
            local[:,2] -= shift
            if not crop_ok(local,mask.shape,505,305):
                break
            faces.append(view(root,r,mask,local))
        if len(faces)!=len(serial):
            failures["crop boundary"]+=1
            continue
        tracked = np.zeros_like([m for _,m in faces],bool)
        center = component(faces[mid][1])
        if center is None:
            failures["off trace"]+=1
            continue
        tracked[mid] = center
        for direction in (-1,1):
            for j in range(mid+direction,len(serial) if direction>0 else -1,direction):
                other = component(faces[j][1],tracked[j-direction])
                if other is None:
                    break
                tracked[j] = other
        support = tracked.any(axis=(1,2))
        if support.sum()<3:
            failures["fewer than three tracked contours"]+=1
            continue
        metric = measure(center[EXTENT-20:EXTENT+21:2,20:-20],STEP)
        if metric["flags"].count("measured")<17:
            failures["ambiguous anchor"]+=1
            continue
        if reference is not None:
            local = frame.copy()
            local[:,2] -= shifts[index]
            x,y = np.meshgrid(grid(500,STEP),grid(300,STEP))
            contact = sample(mark,local,x,y)&tracked[index]
            if contact[40:81:2,80:121].any(axis=1).sum()<4:
                failures["insufficient contact with reference"]+=1
                continue
        spacing = [z,STEP,STEP]
        field = reconstruct(tracked,spacing).astype("f")
        payload = product(root,field=field,masks=tracked,raw=np.array([r for r,_ in faces]))
        faces_info = []
        for j,(r,shift) in enumerate(zip(serial,shifts)):
            transform = frame.copy()
            transform[:,2] -= shift
            polygon = transform @ np.array([[-500,500,500,-500],[-300,-300,300,300],[1]*4])
            faces_info.append(dict(name=r["name"],input=r["array"],frame=transform.tolist(),
                                   shift=shift.tolist(),polygon=polygon.T.tolist(),z=(j-mid)*z,
                                   mask=receipts[r["name"]]["product"],supported=bool(support[j])))
        accepted.append(dict(**window,name=f"S{len(accepted)+1:02}",volume=anchor["array"],
                             modality="SBF-SEM",faces=faces_info,product=payload,spacing=spacing))
    return accepted,dict(failures)


def morphology(features,kind):
    widths = np.array(features["widths"],float)
    centres = np.array(features["centres"],float)
    parts = runs(np.isfinite(widths))
    lengths,curvature = [],[]
    for a,b in parts:
        slope = np.diff(centres[a:b])/10
        lengths.append(float(np.hypot(10,np.diff(centres[a:b])).sum()))
        curvature.extend((np.diff(np.arctan(slope))/10).tolist())
    metrics = dict(measured_stations=int(np.isfinite(widths).sum()),
                   observed_centreline_nm=sum(lengths),longest_measured_stretch_nm=max(lengths,default=None),
                   width_sd_nm=float(np.nanstd(widths)) if lengths else None,
                   max_abs_turn_per_nm=max(map(abs,curvature),default=None),
                   uncertainty=None,reason="No independent boundary localisation estimate")
    if kind!="gap":
        return dict(morphology=metrics,separation=None)
    # Anchor indices must refer to the final 21 stations, not the wider search grid.
    gap = next(((int(a),int(b)) for a,b in runs(np.array(features["flags"])=="empty")
                if a<=10<b and a and b<len(centres) and np.isfinite(centres[a-1]+centres[b])),None)
    if not gap:
        return dict(morphology=metrics,separation=None,flanks=[],anchors_nm=[])
    a,b = gap
    anchors = [[float(centres[i]),int(STATIONS[i])] for i in (a-1,b)]
    metrics["empty_extent_nm"] = (b-a)*10
    return dict(morphology=metrics,flanks=[a-1,b],anchors_nm=anchors,
                separation=float(np.linalg.norm(np.subtract(*anchors))))


def targets(root, record, receipt):
    mask = cached_mask(root,receipt)
    pixel = record["pitch"][0]
    x,y = np.meshgrid(grid(400,pixel),STATIONS)
    found = {}
    failures = Counter()
    for i,window in enumerate(windows(mask,record["pitch"])):
        if i>=800 or len(found)==2:
            break
        frame = np.array(window["frame"])
        if not crop_ok(frame,mask.shape,510,310):
            failures["crop boundary"]+=1
            continue
        raw,full = view(root,record,mask,frame)
        trace = component(full)
        if trace is None:
            failures["missing trace"]+=1
            continue
        # Use the entire native mask for eligibility, including nearby profiles.
        sampled = sample(mask,frame,x,y)
        features = measure(sampled,pixel)
        if "width" not in found and features["flags"].count("measured")>=17:
            kind = "width"
        else:
            # Search just beyond the two trace tips for flanks on a fixed tangent.
            if "gap" in found:
                continue
            wide_x,wide_y = np.meshgrid(grid(400,pixel),np.arange(-200,201,10))
            wide = measure(sample(mask,frame,wide_x,wide_y),pixel)
            possible = []
            for a,b in runs(np.array(wide["flags"])=="empty"):
                if a and b<41 and wide["flags"][a-1]==wide["flags"][b]=="measured":
                    possible.append((int(a),int(b)))
            if not possible:
                failures["no bounded empty run"]+=1
                continue
            a,b = possible[0]
            if b-a>17:
                failures["flanks outside window"]+=1
                continue
            centre = (a+b-1)*5-200
            frame[:,2] += centre*frame[:,1]
            if not crop_ok(frame,mask.shape,510,310):
                failures["gap crop boundary"]+=1
                continue
            sampled = sample(mask,frame,x,y)
            features = measure(sampled,pixel)
            gaps = features["gaps"]
            if (not gaps or 10 not in gaps or features["flags"].count("measured")<4 or
                sum(k in ("measured","empty") for k in features["flags"])<17):
                failures["incomplete gap support"]+=1
                continue
            kind = "gap"
            raw,full = view(root,record,mask,frame)
            window.update(frame=frame.tolist(),bounds=[n+centre for n in window["bounds"]],
                          path="estimated tangent, gap centred")
        label = record["name"]+"-"+kind
        found[kind] = dict(**window,name=label,field=record["name"],input=record["array"],
                           mask=receipt["product"],modality="TEM",kind=kind,pixel=pixel,
                           calibration=record["pitch"],features=features,
                           **morphology(features,kind),
                           product=product(root,raw=raw,mask=full,samples=sampled))
    return list(found.values()),dict(failures)
