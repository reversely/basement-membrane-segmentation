"""Append-only conditional studies in a microscopy project."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from . import acquire, images, interplane_inputs as inputs, records, store, patches
from .nomad_data import PROJECT


def initialize(root):
    records.initialize(root)
    with store.database(root) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS interplane (
          seq INTEGER PRIMARY KEY, workspace TEXT, study TEXT, phase TEXT, name TEXT,
          payload TEXT, hash TEXT, created REAL, UNIQUE(study,phase,name)
        );
        CREATE INDEX IF NOT EXISTS study_index ON interplane(workspace,study,seq);
        CREATE TRIGGER IF NOT EXISTS permanent_study BEFORE UPDATE ON interplane
          BEGIN SELECT RAISE(ABORT,'immutable study'); END;
        CREATE TRIGGER IF NOT EXISTS retain_study BEFORE DELETE ON interplane
          BEGIN SELECT RAISE(ABORT,'immutable study'); END;
        """)


def append(root,key,study,phase,data,name="",actor="numerical worker"):
    stamp = time.time()
    digest = records.digest(data)
    with store.database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT INTO interplane VALUES(NULL,?,?,?,?,?,?,?)",
                   (key,study,phase,name,store.packed(data),digest,stamp))
        records.event(db,key,"INTERPLANE "+phase,dict(study=study,name=name,digest=digest),actor)


def read(root,key,study,phase,name=""):
    with store.database(root) as db:
        row = db.execute("SELECT * FROM interplane WHERE workspace=? AND study=? AND phase=? AND name=?",
                         (key,study,phase,name)).fetchone()
    if not row or images.digest(row["payload"].encode())!=row["hash"]:
        raise ValueError("Missing or corrupt "+phase+" receipt")
    return json.loads(row["payload"])


def history(root,key,study):
    with store.database(root) as db:
        return [dict(r) for r in db.execute("SELECT seq,phase,name,created,hash FROM interplane "
                               "WHERE workspace=? AND study=? ORDER BY seq",(key,study))]


def audit_faces(root,key,study):
    """Post-reveal check. A drawing used to select a patch is a reference only."""
    read(root,key,study,"completed")
    plan = read(root,key,study,"plan")
    serial = read(root,key,study,"serial")
    rows = {}
    x,y = np.meshgrid(acquire.grid(500,5),acquire.grid(300,5))
    for r in store.catalog(root,key)["records"]:
        if r["kind"]!="SBF-SEM" or not r.get("drawing"):
            continue
        mark = images.array(root,r["drawing"])
        if images.digest(mark)!=r["drawing"].split("-")[0]:
            raise ValueError("Invalid drawing")
        checks = []
        for s in serial["sources"]:
            idx = next(i for i,f in enumerate(s["faces"]) if f["name"]==r["name"])
            face = s["faces"][idx]
            drawing = acquire.sample(mark,face["frame"],x,y)>0
            mask = acquire.load(root,s["product"])["masks"][idx]
            overlap = drawing & mask
            checks.append(dict(name=s["name"],tracked=face["supported"],marked=int(drawing.sum()),
                               predicted=int(mask.sum()),overlap=int(overlap.sum()),
                               central_contacts=int(overlap[40:81:2,80:121].any(axis=1).sum())))
        rows[r["name"]] = dict(used_for_selection=plan.get("reference_face")==r["name"],patches=checks)
    append(root,key,study,"serial_audit",rows)
    return rows


def commission(root,key,batch,extent=100,parent=None):
    if type(extent) is not int or extent not in (80,90,100):
        raise ValueError("Choose a flank extent of 80, 90 or 100 nm")
    with store.database(root) as db:
        job = records.analysis(db,key,batch)
    if not job or job["state"]!="completed":
        raise ValueError("Complete segmentation first")
    manifest = store.catalog(root,key)
    fields = [r for r in manifest["records"] if r["kind"]=="TEM"]
    if not fields:
        raise ValueError("A TEM acquisition is required")
    code = {name:images.digest(Path(__file__).with_name(name+".py").read_bytes()) for name in
            ("interplane","conditional","interplane_inputs","interplane_eval","patches","sectioning","acquire")}
    plan = dict(version="INTERPLANE 1",batch=job["id"],extent=extent,code=code,
                step=manifest.get("step_nm") or 70,assumed_step=not manifest.get("step_nm"),
                group={r["name"]:inputs.group(r) for r in fields},
                input_arrays={r["name"]:r["array"] for r in manifest["records"]},
                W=acquire.MODEL,sites="Up to 16 horizontal bands per field, strongest 4 with bilateral support",
                sampling="Native rows within 30 nm censored before W or local contrast, prediction at -20 to +20 nm",
                context="Two or more distinct native rows on each flank from 50 nm to extent",
                references="Unfitted dark contrast, 12 and 60 nm smoothing, upper 7.5 percent. Exclude same TEM group",
                search="Median transverse shift up to 150 nm. Mean absolute edge residual + 50 nm times missing fraction",
                weighting="Top 3 distinct parents, exp(-distance/35 nm), fixed before reading projected centre",
                grid=dict(angles=list(range(-60,61,5)),slabs=[0,50,80],assumed=True,pixel=5,stations=inputs.Y.tolist()),
                outcome="Drawing overlap in central 400 nm on unique native target rows. Empty union undefined",
                refinement="One native gradient pair per row, 35 nm tolerance. Preserve empty and ambiguous rows")
    study = records.uid()
    if parent:
        previous = read(root,key,parent,"plan")
        read(root,key,parent,"completed")
        if previous.get("parent") or previous["batch"]!=job["id"] or previous["extent"]!=extent:
            raise ValueError("Use the original segmentation and flank extent")
        marked = [r for r in manifest["records"] if r["kind"]=="SBF-SEM" and r.get("drawing")]
        if len(marked)!=1:
            raise ValueError("Requires one drawn serial face")
        plan.update(parent=parent,reference_face=marked[0]["name"],reference_drawing=marked[0]["drawing"],
                    purpose="Exploratory after reveal. Require contact with serial drawing at four of 21 stations within 100 nm of axis. Drawing used for selection.")
    append(root,key,study,"plan",plan,actor="researcher")
    return study


def spawn(root,key,study):
    with (root/(study+".log")).open("ab") as log:
        subprocess.Popen([sys.executable,"-m","microscopy.interplane",str(root),key,study],cwd=PROJECT,
                         stdin=subprocess.DEVNULL,stdout=log,stderr=log,
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0,
                         start_new_session=os.name!="nt")


def packet(root,contexts,refs):
    metadata = [{k:v for k,v in r.items() if k!="image"} for r in refs]
    images_in = np.stack([r["image"] for r in refs]) if refs else np.empty((0,21,161),"f")
    return acquire.product(root,contexts=np.array(store.packed(contexts)),
                           metadata=np.array(store.packed(metadata)),images=images_in)


def match(root,product):
    # Launch the pure NumPy implementation with no workspace, model or image arguments.
    payload = (root/"products"/(product+".npz")).read_bytes()
    if images.digest(payload)!=product:
        raise ValueError("Prediction input changed")
    proc = subprocess.run([sys.executable,"-I",str(Path(__file__).with_name("conditional.py"))],
                          input=payload,stdout=subprocess.PIPE,check=True,timeout=120)
    return json.loads(proc.stdout)


def lock(root,key,study,plan):
    manifest = store.catalog(root,key)
    fields = [r for r in manifest["records"] if r["kind"]=="TEM"]
    serial = [r for r in manifest["records"] if r["kind"]=="SBF-SEM"]
    if any(r["array"] in {t["array"] for t in fields} for r in serial):
        raise ValueError("Duplicate TEM acquisition in serial bank")
    if any(not 1<=min(r["pitch"])<=max(r["pitch"])<=40 for r in serial):
        raise ValueError("Serial reference sampling outside 1–40 nm/px")
    parent = plan.get("parent")
    if parent:
        meta = read(root,key,parent,"serial")
        j = next(i for i,r in enumerate(serial) if r["name"]==plan["reference_face"])
        guide = images.array(root,plan["reference_drawing"])>0
        sources,excluded = patches.sources(root,serial,meta["masks"],plan["step"],reference=(j,guide))
        geometry = inputs.projections(root,sources)
        meta.update(sources=sources,exclusions=excluded)
    else:
        meta,geometry = inputs.serial_bank(root,serial,plan["step"])
    append(root,key,study,"serial",meta)
    library = []
    for r in fields:
        if not parent and inputs.group(r) and 1<=min(r["pitch"])<=max(r["pitch"])<=20:
            library.extend(inputs.tem_bank(root,r))
    for ref in geometry:
        ref["kind"]="geometry"
    for ref in library:
        ref["kind"]="tem"
    packets = {}
    for r in fields:
        group = inputs.group(r)
        if parent:
            prior = read(root,key,parent,"prediction",r["name"])
            sites,footprint = prior["sites"],prior["footprint"]
            previous = acquire.load(root,prior["packet"])
            refs = geometry+[dict(ref,image=image) for ref,image in
                zip(json.loads(str(previous["metadata"])),previous["images"],strict=True) if ref["kind"]=="tem"]
        else:
            sites,footprint = inputs.contexts(inputs.plane(root,r),r["pitch"],group,plan["extent"])
            refs = geometry+[ref for ref in library if group and ref["group"]!=group]
        payload = packet(root,[s["context"] for s in sites],refs)
        predictions = match(root,payload)
        frozen = dict(field=r["name"],group=group,pitch=r["pitch"],sites=sites,footprint=footprint,
                      packet=payload,predictions=predictions)
        append(root,key,study,"prediction",frozen,r["name"])
        packets[r["name"]] = records.digest(frozen)
    append(root,key,study,"locked",packets)


def verify(root,key,study):
    plan = read(root,key,study,"plan")
    locked = read(root,key,study,"locked")
    if set(locked)!=set(plan["group"]):
        raise ValueError("Incomplete prediction set")
    total = 0
    fields = {r["name"]:r for r in store.catalog(root,key)["records"]}
    events = history(root,key,study)
    barrier = next(e["seq"] for e in events if e["phase"]=="locked")
    if any((e["phase"]=="prediction" and e["seq"]>=barrier) or
           (e["phase"]=="reveal" and e["seq"]<=barrier) for e in events):
        raise ValueError("Reveal order mismatch")
    for name,digest in locked.items():
        frozen = read(root,key,study,"prediction",name)
        packet_data = acquire.load(root,frozen["packet"])
        refs = json.loads(str(packet_data["metadata"]))
        if any(r["kind"]=="tem" and (not frozen["group"] or r["group"]==frozen["group"] or
               inputs.group(fields[r["name"]])!=r["group"]) for r in refs):
            raise ValueError("Held tissue in TEM library")
        if json.loads(str(packet_data["contexts"]))!=[s["context"] for s in frozen["sites"]]:
            raise ValueError("Packet context mismatch")
        # Stress the entire upstream selection path, including normalization,
        # with all target intensity values inverted at fixed split membership.
        raw = inputs.plane(root,fields[name]).copy()
        _,hidden = inputs.design(raw.shape,frozen["pitch"])
        raw[hidden] = 255-raw[hidden]
        sites,footprint = inputs.contexts(raw,frozen["pitch"],frozen["group"],plan["extent"])
        if sites!=frozen["sites"] or footprint!=frozen["footprint"]:
            raise ValueError("Target-dependent site selection on "+name)
        if (records.digest(frozen)!=digest or
                match(root,frozen["packet"])!=frozen["predictions"]):
            raise ValueError("Replay mismatch on "+name)
        total += len(frozen["sites"])
    return dict(study=study,replayed=total,fields=len(locked),lock=records.digest(locked),
                inverted_target_rows=True,held_groups_excluded=True,locked_before_reveal=True)


def run(root,key,study):
    from . import interplane_eval
    plan = read(root,key,study,"plan")
    try:
        lock(root,key,study,plan)
        report = interplane_eval.evaluate(root,key,study,plan)
        append(root,key,study,"completed",report)
        audit_faces(root,key,study)
    except Exception as exc:
        append(root,key,study,"failed",dict(reason=str(exc)))
        raise


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
