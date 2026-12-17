"""Resolve immutable scientific receipts. No fitting or model calls during replay."""
import io
import json
import zipfile

import numpy as np

from . import acquire, records, search, store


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
    with zipfile.ZipFile(output,"w",allowZip64=True) as archive:
        archive.writestr("manifest.json",store.packed(receipt),compress_type=zipfile.ZIP_DEFLATED)
        for code in sorted(ids):
            path = root/"products"/(code+".npz")
            if acquire.images.digest(path.read_bytes()) != code:
                raise ValueError("Corrupt scientific product "+code)
            archive.write(path,"products/"+path.name)
    return dict(batch=batch,products=len(ids),trials=len(receipt["trial"]))


def verify(root,key,batch):
    with store.database(root) as db:
        job = records.analysis(db,key,batch)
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
        for row in db.execute("SELECT * FROM workspace_event WHERE workspace=? ORDER BY sequence",(key,)):
            if records.digest(json.loads(row["payload"]))!=row["hash"]:
                raise ValueError("Event mismatch")
    return dict(batch=batch,trials=len(trials),projection_products=len(hashes),state=job["state"])
