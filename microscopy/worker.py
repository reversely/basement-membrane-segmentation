"""Commissioned microscopy analyses. One fenced worker per analysis."""
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import psutil

from . import acquire, patches, ranker, records, search, sectioning, store, virtual_section
from .nomad_data import PROJECT
from .records import analysis, append, event, uid


def protocol(key,agent):
    files = ("acquire","patches","virtual_section","sectioning","search","ranker","worker","investigate")
    code = {f:acquire.images.digest(Path(__file__).with_name(f+".py").read_bytes()) for f in files}
    return dict(workspace=key,protocol="join-1",operator=records.digest(code),files=code,
                pose=sectioning.pose(),limits=dict(angle=[-90,90],slab=[0,200],pixel=[1,40],
                    depth=[-5000,5000],tilt=[-90,90],shift=[-350,350],along=[-250,250]),
                stations=sectioning.STATIONS.tolist(),crop_pixel=patches.STEP,
                model=acquire.MODEL,agent=agent,interval_nm=200,stride_nm=100,spacing_nm=10,
                transverse_nm=800,angles=list(range(-60,61,5)),slabs_nm=[0,50,80],assumed_slabs=True,
                threshold=.5,integration_step_nm=2,seed=107,review_fraction=.2,
                eligibility="17 measured widths or 17 supported gap rows with 4 flanking widths on both sides",
                max_sources=6,windows_per_field="first eligible width and gap from 800 longest-trace windows",
                max_calls=1,max_extra_cuts=12,stop="one discriminating follow-up or abstain",
                segmentation="Held-region W or ensemble transfer with local dark contrast. Top 7.5% smoothed response. Exploratory mask widths.",
                cost="local CPU, external price unavailable")


def commission(root,key,params):
    manifest = store.catalog(root,key)
    plan = protocol(key,params.get("agent","qwen3-vl:2b"))
    if plan["agent"] not in ("qwen3-vl:2b",None,"offline"):
        raise ValueError("Unsupported agent backend")
    plan.update(step=manifest["step_nm"] or 70,assumed_step=not bool(manifest["step_nm"]),
                edit=params.get("edit"),withhold=params.get("withhold"))
    parent = params.get("parent")
    command = params.get("command") or uid()
    with store.database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT payload FROM workspace_event WHERE command=? AND workspace=? AND kind='commission'",
                           (command,key)).fetchone()
        if prior:
            return json.loads(prior[0])["batch"]
        if parent:
            previous = analysis(db,key,parent)
            if previous["state"]!="completed":
                raise ValueError("Only completed runs can be forked")
            valid = {r["id"] for r in previous["result"]["sources"]}
            if plan["withhold"] and plan["withhold"] not in valid:
                raise ValueError("Unknown source")
            if plan["edit"] and plan["edit"]["source"] not in valid:
                raise ValueError("Unknown contour revision")
        elif plan["edit"] or plan["withhold"]:
            raise ValueError("A parent run is required")
        current = analysis(db,key)
        if current and current["state"] in ("queued","running","pausing","paused"):
            if current["plan"]==plan and current["parent"]==parent:
                return current["id"]
            raise ValueError("An analysis is already active")
        batch = uid()
        now = time.time()
        initial = dict(targets=[],sources=[],summaries=[],failures={},predictions={})
        db.execute("INSERT INTO analysis VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                   (batch,key,"queued","Waiting for worker",now,now,None,uid(),store.packed(plan),store.packed(initial),parent))
        event(db,key,"commission",dict(batch=batch,plan=plan,parent=parent),"operator",command)
    return batch


def spawn(root,key,batch):
    flags = subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0
    with (root/(batch+".log")).open("ab") as log:
        subprocess.Popen([sys.executable,"-m","microscopy.worker",str(root),key,batch],cwd=PROJECT,
                         stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=flags,start_new_session=os.name!="nt")


def control(root,key,batch,action):
    with store.database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        job = analysis(db,key,batch)
        state = job["state"]
        if action=="pause" and state=="running":
            state = "pausing"
        elif action=="resume" and state in ("paused","failed","running","queued"):
            if state=="running" and psutil.pid_exists(job["pid"]):
                raise ValueError("Worker active")
            state = "queued"
        elif action=="cancel" and state not in ("completed","cancelled"):
            state = "cancelled"
        else:
            raise ValueError("Action unavailable")
        db.execute("UPDATE analysis SET state=?, updated=? WHERE id=?",(state,time.time(),batch))
        event(db,key,action,dict(batch=batch),"operator")
    if action=="resume":
        spawn(root,key,batch)
    return state


def correct(root,source,edit):
    data = acquire.load(root,source["product"])
    index = next(i for i,f in enumerate(source["faces"]) if f["name"]==edit["face"])
    delta = edit["delta"]
    if type(delta) not in (int,float) or abs(delta)>50:
        raise ValueError("Contour displacement outside ±50 nm")
    before = source["id"]
    mask = data["masks"][index]
    if not mask.any():
        raise ValueError("No measured contour")
    mask[:] = data["field"][index]<=delta if delta else False
    data["field"] = virtual_section.reconstruct(data["masks"],source["spacing"]).astype("f")
    source["faces"][index]["supported"] = bool(mask.any())
    source.update(id=uid(),previous=before,edit=edit,product=acquire.product(root,**data))


class Stopped(Exception):
    pass


class Worker:
    def __init__(self,root,key,batch):
        self.root,self.key,self.batch = root,key,batch
        self.token = uid()
        self.start = time.monotonic()
        self.process = psutil.Process()
        with store.database(root) as db:
            db.execute("BEGIN IMMEDIATE")
            job = analysis(db,key,batch)
            if job["state"]!="queued":
                raise Stopped
            self.result,self.plan,self.parent = job["result"],job["plan"],job["parent"]
            db.execute("UPDATE analysis SET state='running',pid=?,token=?,updated=? WHERE id=?",
                       (os.getpid(),self.token,time.time(),batch))
            event(db,key,"started",dict(batch=batch,attempt=self.token,pid=os.getpid(),birth=self.process.create_time()))

    def save(self,stage,objects=(),state="running",detail=None):
        self.result["usage"] = dict(elapsed_s=time.monotonic()-self.start,rss=self.process.memory_info().rss,
                                    cpu_s=time.process_time(),device="CPU",price=None)
        with store.database(self.root) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT state,token FROM analysis WHERE id=?",(self.batch,)).fetchone()
            if row["token"]!=self.token or row["state"] not in ("running","pausing"):
                raise Stopped
            if row["state"]=="pausing" and state=="running":
                state = "paused"
            for table,run,data in objects:
                append(db,table,self.batch,run,data)
            db.execute("UPDATE analysis SET state=?,stage=?,result=?,updated=? WHERE id=?",
                       (state,stage,store.packed(self.result),time.time(),self.batch))
            event(db,self.key,stage,dict(batch=self.batch,attempt=self.token,state=state,detail=detail,
                                         objects=[obj["id"] for _,_,obj in objects]))
        if state=="paused":
            raise Stopped

    def extract(self):
        root,key,result = self.root,self.key,self.result
        if result.get("frozen"):
            return
        if self.parent:
            with store.database(root) as db:
                old = analysis(db,key,self.parent)["result"]
            for k in ("targets","sources","predictions","failures","simulation"):
                result[k] = old[k]
            result["sources"] = [s for s in result["sources"] if s["id"]!=self.plan["withhold"]]
            edit = self.plan["edit"]
            if edit:
                source = next(s for s in result["sources"] if s["id"]==edit["source"])
                correct(root,source,edit)
        else:
            acquisitions = store.catalog(root,key)["records"]
            serial = [r for r in acquisitions if r["kind"]=="SBF-SEM"]
            receipts = result["predictions"]
            for r in acquisitions:
                if r["name"] in receipts:
                    continue
                try:
                    receipts[r["name"]] = acquire.segment(root,r)
                except (ValueError,OSError) as exc:
                    result["failures"][r["name"]] = str(exc)
                self.save("Segmented "+r["name"] if r["name"] in receipts else "Excluded "+r["name"])
            if all(r["name"] in receipts for r in serial):
                result["sources"],result["failures"]["tracking"] = patches.sources(root,serial,receipts,self.plan["step"])
            for s in result["sources"]:
                s["id"] = uid()
            self.save("Reconstructed serial patches")
            for r in acquisitions:
                if r["kind"]!="TEM" or r["name"] not in receipts or r["name"] in result["failures"]:
                    continue
                targets,failures = patches.targets(root,r,receipts[r["name"]])
                for t in targets:
                    t["id"] = uid()
                result["targets"].extend(targets)
                result["failures"][r["name"]] = failures
                self.save("Measured "+r["name"])
            result["simulation"] = ranker.experiment()
        result["frozen"] = records.digest(result["sources"])
        objects = [("observation_revision",None,r) for r in result["targets"]+result["sources"]
                   if not self.parent or self.plan["edit"] and r.get("previous")==self.plan["edit"]["source"]]
        self.save("Frozen candidate pool",objects)

    def run(self):
        self.extract()
        root,result,plan = self.root,self.result,self.plan
        pool = result["sources"]
        model = result["simulation"]["model"]
        completed = {r["target"] for r in result["summaries"]}
        banks = {}
        for t in result["targets"]:
            if t["id"] in completed:
                continue
            pixel = t["pixel"]
            if pixel not in banks:
                self.save(f"Rendering {pixel:.4f} nm/px")
                banks[pixel] = {s["name"]:search.bank_for(root,s,pixel) for s in pool}
            query,links,cuts = search.search(root,self.batch,t,pool,banks[pixel],model,plan)
            run = query["id"]
            objects = [("search_run",run,query)]+[("trial",run,c) for c in cuts]+[("link_revision",run,l) for l in links]
            trials = {c["id"]:c for c in cuts}
            if self.parent:
                with store.database(root) as db:
                    old = analysis(db,self.key,self.parent)["result"]
                    prev = next(a for a in old["summaries"] if a["target"]==t["id"])
                    earlier = records.items(db,"link_revision",self.parent,prev["search"])
                for link in links:
                    former = next(l for l in earlier if l["stable"]==link["stable"])
                    link.update(previous=former["id"],previous_rank=former["baseline"])
            self.save("Ranked "+t["name"],objects)
            decision = (search.propose(root,t,links,trials,banks[pixel],plan["agent"])
                        if plan["agent"] and plan["agent"]!="offline" else dict(id=uid(),status="offline"))
            self.save("Observation policy · "+t["name"],[("proposal",run,decision)],detail=decision["status"])
            followup = None
            objects = []
            if decision["status"]=="requested":
                parent = trials[decision["parent"]]
                source = next(s for s in pool if s["id"]==parent["source"])
                followup,_ = search.extra(root,t,source,parent,decision["pose"],model,plan["agent"],decision["distinction"])
                objects.append(("trial",run,followup))
            summary = search.summarize(t,query,links,trials,decision,followup)
            summary["judgment"] = uid()
            result["summaries"].append(summary)
            judgment = dict(id=summary["judgment"],target=t["id"],run=run,
                            actor="deterministic policy",disposition="candidate" if summary["trial"] else "unresolved",
                            links=[l["id"] for l in links],trials=[l["best"] for l in links]+([followup["id"]] if followup else []),
                            reason="Mask-derived morphological compatibility only",created=time.time(),supersedes=None)
            objects.append(("judgment",run,judgment))
            self.save("Compared "+t["name"],objects)
        result["review"] = search.order_review(result["summaries"])
        result["review_order"] = sorted(result["summaries"],key=lambda r:(not bool(r["trial"]),r["kind"]=="gap",
                                            r.get("positions",{}).get("refined",0),r["name"]))
        result["review_order"] = [s["search"] for s in result["review_order"]]
        effects = []
        for row in result["summaries"]:
            pos = row.get("positions",{})
            effects.append(("effect",row["search"],dict(judgment=row["judgment"],endpoint="interruption review",
                units="ordinal",before=pos.get("TEM"),after=pos.get("refined"),reference=None,
                difference=pos["refined"]-pos["TEM"] if pos else None,trial=row["trial"],orders=row["orders"])))
        self.save("Analysis complete",effects,"completed")


def run(root,key,batch):
    try:
        worker = Worker(root,key,batch)
        try:
            worker.run()
        except Stopped:
            pass
        except Exception as exc:
            worker.save(str(exc),state="failed")
            raise
    except Stopped:
        pass


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
