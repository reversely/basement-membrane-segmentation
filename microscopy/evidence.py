"""Resolve immutable scientific receipts. No fitting or model calls during replay."""
import csv
import io
import json
import zipfile

import numpy as np

from . import acquire, discovery, records, search, store


def resolve(db,key,table,identifier):
    if table not in records.TABLES:
        raise ValueError("Invalid scientific object")
    row = db.execute(f"SELECT batch FROM {table} WHERE id=?",(identifier,)).fetchone()
    if not row:
        raise ValueError("Evidence unavailable")
    job = records.analysis(db,key,row["batch"])
    return job,records.read(db,table,identifier)


def cut(db,key,trial):
    job,receipt = resolve(db,key,"trial",trial)
    query = records.read(db,"search_run",receipt["run"],job["id"])
    target = records.read(db,"observation_revision",query["target"])
    source = records.read(db,"observation_revision",receipt["source"])
    if source["id"] not in query["candidates"]:
        raise ValueError("Incompatible source")
    return job,receipt,target,source


def projection(root,receipt):
    p = acquire.load(root,receipt["product"])["projections"][receipt["index"]]
    if search.projection_hash(p)!=receipt["projection"]:
        raise ValueError("Projection checksum mismatch")
    return p


def pixels(data):
    return np.where(np.isfinite(data),data,None).tolist()


def measurements(receipt):
    stream = io.StringIO()
    rows = csv.writer(stream)
    rows.writerow(["trial","search","target_revision","source_revision","station_nm",
                   "observed_width_nm","projected_width_nm","residual_nm","observed_flag",
                   "projected_flag","common_support","jointly_measured"])
    queries = {q["id"]:q["target"] for q in receipt["search_run"]}
    targets = {t["id"]:t for t in receipt["observation_revision"]}
    stations = receipt["analysis"]["plan"]["stations"]
    for t in receipt["trial"]:
        target = queries[t["run"]]
        observed = targets[target]["features"]
        projected,m = t["profile"],t["metric"]
        for i,nm in enumerate(stations):
            rows.writerow([t["id"],t["run"],target,t["source"],nm,observed["widths"][i],
                           projected["widths"][i],m["residual"][i],observed["flags"][i],
                           projected["flags"][i],m["support"][i],m["coverage"][i]])
    return stream.getvalue()


def bundle(root,key,batch,output):
    with store.database(root) as db:
        db.execute("BEGIN")
        job = records.analysis(db,key,batch)
        receipt = dict(analysis=job,manifest=store.catalog(root,key),schema=1)
        ids = set()
        for table in records.TABLES:
            rows = records.items(db,table,batch)
            if table=="observation_revision":
                for obj in job["result"]["targets"]+job["result"]["sources"]:
                    if obj["id"] not in {r["id"] for r in rows}:
                        rows.append(records.read(db,table,obj["id"]))
            receipt[table] = rows
            ids.update(r["product"] for r in rows if r.get("product"))
            if table=="proposal":
                ids.update(r["image"] for r in rows if r.get("image"))
        receipt["events"] = [dict(r) for r in db.execute(
            "SELECT * FROM workspace_event WHERE workspace=? AND json_extract(payload,'$.batch')=? ORDER BY sequence",
            (key,batch))]
        ids.update(r["product"] for r in job["result"]["predictions"].values())
    receipt["products"] = sorted(ids)
    receipt["discovery"] = discovery.discover(root,key,batch)
    with zipfile.ZipFile(output,"w",allowZip64=True) as archive:
        archive.writestr("manifest.json",store.packed(receipt),compress_type=zipfile.ZIP_DEFLATED)
        archive.writestr("measurements.csv",measurements(receipt),compress_type=zipfile.ZIP_DEFLATED)
        for code in sorted(ids):
            path = root/"products"/(code+".npz")
            if acquire.images.digest(path.read_bytes()) != code:
                raise ValueError("Corrupt scientific product "+code)
            archive.write(path,"products/"+path.name)
    return dict(batch=batch,products=len(ids),trials=len(receipt["trial"]))


def verify(root,key,batch):
    with store.database(root) as db:
        db.execute("BEGIN")
        job = records.analysis(db,key,batch)
        for item in store.catalog(root,key)["records"]:
            acquire.images.verify(root,item)
        for prediction in job["result"]["predictions"].values():
            acquire.load(root,prediction["product"])
        for table in records.TABLES:
            if table=="trial":
                continue
            for receipt in records.items(db,table,batch):
                if table=="proposal" and receipt.get("image"):
                    acquire.load(root,receipt["image"])
        trials = records.items(db,"trial",batch)
        hashes = {}
        for t in trials:
            hashes.setdefault(t["product"],[]).append(t)
        for code,group in hashes.items():
            stack = acquire.load(root,code)["projections"]
            for t in group:
                if search.projection_hash(stack[t["index"]]) != t["projection"]:
                    raise ValueError("Replay mismatch "+t["id"])
        for r in job["result"]["targets"]+job["result"]["sources"]:
            saved = records.read(db,"observation_revision",r["id"])
            if saved!=r:
                raise ValueError("Changed input revision")
            acquire.load(root,r["product"])
        prior = None
        for row in db.execute("SELECT * FROM workspace_event WHERE workspace=? ORDER BY sequence",(key,)):
            if row["previous"]!=prior or records.digest(json.loads(row["payload"]))!=row["hash"]:
                raise ValueError("Event mismatch")
            prior = row["sequence"]
    return dict(batch=batch,trials=len(trials),projection_products=len(hashes),state=job["state"])
