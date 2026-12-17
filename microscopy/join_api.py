"""Scientific operations shared by the browser and local programmatic clients."""
import io
import json
import tempfile
import time

import numpy as np
from flask import jsonify, request, send_file
from PIL import Image

from . import acquire, discovery, evidence, records, report, search, sectioning as op, store, worker

BASE = "/api/<key>/join"


def body():
    data = request.get_json()
    if not isinstance(data,dict):
        raise ValueError("Expected an operation object")
    return data


def parameters(data):
    try:
        return op.pose(**data["pose"])
    except (KeyError,TypeError):
        raise ValueError("Invalid sampling transform") from None


def response(trial,target,source,array):
    return dict(trial=trial,target=target,source=source,projection=evidence.pixels(array),
                stations=op.STATIONS.tolist(),crop_pixel=5)


def repeat(db,key,kind,data):
    command = data.get("command")
    if not isinstance(command,str) or not 1<=len(command)<=120:
        raise ValueError("Supply a unique command ID")
    row = db.execute("SELECT * FROM workspace_event WHERE command=?",(command,)).fetchone()
    if row:
        item = json.loads(row["payload"])
        if row["workspace"]!=key or row["kind"]!=kind or item.get("request")!=records.digest(data):
            raise ValueError("Command ID reused for a different operation")
        return item


def action(db,key,kind,data,batch,result):
    records.event(db,key,kind,dict(batch=batch,request=records.digest(data),**result),
                  "researcher",data["command"])


def execute_cut(root,key,data,save=False):
    p = parameters(data)
    with store.database(root) as db:
        if not data.get("trial") and not save:
            job,source = evidence.resolve(db,key,"observation_revision",data.get("source"))
            if source["modality"]!="SBF-SEM":
                raise ValueError("Serial surface required")
            field = acquire.load(root,source["product"])["field"]
            image = op.render(field,source["spacing"],p)
            profile = op.measure(image,p["pixel"])
            return response(dict(id=None,pose=p,source=source["id"],matrix=op.transform(p).tolist(),
                                 projection=search.projection_hash(image),profile=profile,metric=None),
                            None,source,image)
        job,parent,target,source = evidence.cut(db,key,data.get("trial"))
    reason = data.get("reason") or "Researcher cut"
    model = job["result"]["simulation"]["model"]
    t,image = search.extra(root,target,source,parent,p,model,"researcher",reason,persist=save)
    if save:
        with store.database(root) as db:
            db.execute("BEGIN IMMEDIATE")
            prior = repeat(db,key,"save trial",data)
            if prior:
                t = records.read(db,"trial",prior["trial"])
                image = evidence.projection(root,t)
            else:
                records.append(db,"trial",job["id"],t["run"],t)
                action(db,key,"save trial",data,job["id"],dict(trial=t["id"],parent=parent["id"]))
    else:
        t["id"] = None
    return response(t,target,source,image)


def judge(root,key,data):
    disposition = data.get("disposition")
    if disposition not in ("accepted","rejected","unresolved","investigate","alternative"):
        raise ValueError("Unknown disposition")
    if not str(data.get("reason","")).strip() or (disposition=="accepted" and not data.get("use")):
        raise ValueError("A reason and named use for acceptance are required")
    with store.database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        prior = repeat(db,key,"judgment",data)
        if prior:
            return records.read(db,"judgment",prior["judgment"])
        job,t,target,source = evidence.cut(db,key,data.get("trial"))
        if disposition=="accepted" and t["metric"]["exclusion"]:
            raise ValueError("Excluded cut cannot be accepted")
        batch,run = job["id"],t["run"]
        links = records.items(db,"link_revision",batch,run)
        earlier = [j for j in records.items(db,"judgment",batch,run) if j["actor"]=="researcher"]
        head = earlier[-1]["id"] if earlier else None
        expected = data.get("supersedes")
        if expected and expected not in {r["id"] for r in earlier}:
            raise ValueError("Unknown human revision")
        judgment = dict(id=records.uid(),target=target["id"],run=run,actor="researcher",
                        links=[l["id"] for l in links],trials=[t["id"]],disposition=disposition,
                        use=data.get("use"),reason=data["reason"],created=time.time(),
                        supersedes=expected,branch=head!=expected,alternative=[l["best"] for l in links
                        if l["source"]!=source["id"] and l["baseline"]])
        records.append(db,"judgment",batch,run,judgment)
        pos = next((s.get("positions",{}) for s in job["result"]["summaries"] if s["search"]==run),{})
        effect = dict(judgment=judgment["id"],endpoint="review position",before=pos.get("TEM"),
                      after=pos.get("refined"),difference=pos["refined"]-pos["TEM"] if pos else None,
                      trial=t["id"],units="ordinal",reference=None)
        records.append(db,"effect",batch,run,effect)
        action(db,key,"judgment",data,batch,dict(judgment=judgment["id"],trial=t["id"],
               links=judgment["links"],effect=effect["id"],positions=pos))
    return judgment


def reverse(root,key,data):
    p = parameters(data)
    with store.database(root) as db:
        initial,source = evidence.resolve(db,key,"observation_revision",data.get("source"))
        job = records.analysis(db,key,data["batch"]) if data.get("batch") else initial
        if source not in job["result"]["sources"]:
            raise ValueError("Source absent from this pool")
        selections = []
        for summary in job["result"]["summaries"]:
            links = records.items(db,"link_revision",job["id"],summary["search"])
            link = next(l for l in links if l["source"]==source["id"])
            selections.append((records.read(db,"observation_revision",summary["target"]),
                               records.read(db,"trial",link["best"])))
    image = op.render(acquire.load(root,source["product"])["field"],source["spacing"],p)
    payload = acquire.product(root,projections=image[None])
    profile = op.measure(image,p["pixel"])
    model = job["result"]["simulation"]["model"]
    with store.database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        prior = repeat(db,key,"reverse",data)
        if prior:
            return prior
        results = []
        for target,parent in selections:
            metric = op.compare(target["features"],profile,target["kind"])
            op.score(metric,model)
            trial = search.trial(parent["run"],source,p,image,profile,metric,payload,0,
                                 parent["id"],"researcher","SBF-SEM → TEM")
            records.append(db,"trial",job["id"],parent["run"],trial)
            results.append(dict(target=target["id"],search=parent["run"],trial=trial["id"],
                                kind=target["kind"],metric=metric))
        results.sort(key=lambda r:(bool(r["metric"]["exclusion"]),r["kind"],
                                   op.order(r["metric"],r["kind"]),r["target"]))
        result = dict(id=records.uid(),direction="SBF-SEM → TEM",source=source["id"],results=results)
        action(db,key,"reverse",data,job["id"],result)
        return result


def register_join(app,root):
    records.initialize(root)

    @app.get(BASE)
    def join_status(key):
        with store.database(root) as db:
            return jsonify(records.analysis(db,key,request.args.get("batch")) or {})

    @app.get(BASE+"/runs")
    def runs(key):
        with store.database(root) as db:
            return jsonify([dict(r) for r in db.execute("SELECT id,state,created,updated,stage,parent FROM analysis "
                           "WHERE workspace=? ORDER BY created DESC",(key,))])

    @app.get(BASE+"/discovery/<batch>")
    def discovery_result(key,batch):
        return jsonify(discovery.discover(root,key,batch))

    @app.post(BASE+"/submit")
    def submit(key):
        data = body()
        batch = worker.commission(root,key,data)
        worker.spawn(root,key,batch)
        return jsonify(id=batch),202

    @app.post(BASE+"/control")
    def control(key):
        data = body()
        return jsonify(state=worker.control(root,key,data.get("batch"),data.get("action")))

    @app.get(BASE+"/events")
    def events(key):
        with store.database(root) as db:
            return jsonify([dict(dict(row),payload=json.loads(row["payload"])) for row in db.execute(
                "SELECT * FROM workspace_event WHERE workspace=? AND sequence>? ORDER BY sequence LIMIT 500",
                (key,int(request.args.get("after",0))))])

    @app.get(BASE+"/object/<identifier>")
    def observation(key,identifier):
        with store.database(root) as db:
            _,r = evidence.resolve(db,key,"observation_revision",identifier)
        content = acquire.load(root,r["product"])
        masks = content["mask"] if "mask" in content else content["masks"]
        return jsonify(record=r,raw=content["raw"].tolist(),mask=masks.astype(int).tolist(),
                       crop_pixel=5,stations=op.STATIONS.tolist())

    @app.get(BASE+"/mask/<batch>/<field>")
    def mask(key,batch,field):
        with store.database(root) as db:
            predictions = records.analysis(db,key,batch)["result"]["predictions"]
        if field not in predictions:
            raise ValueError("No segmentation available")
        pixels = acquire.cached_mask(root,predictions[field])
        layer = Image.new("RGBA",pixels.shape[::-1],(118,229,198))
        layer.putalpha(Image.fromarray(pixels.astype("uint8")*155))
        output = io.BytesIO()
        layer.save(output,"PNG",compress_level=1)
        return output.getvalue(),200,{"Content-Type":"image/png"}

    @app.get(BASE+"/search/<identifier>")
    def search_detail(key,identifier):
        with store.database(root) as db:
            job,query = evidence.resolve(db,key,"search_run",identifier)
            def rows(table):
                return records.items(db,table,job["id"],identifier)
            trials = rows("trial")
            for t in trials:
                t.pop("profile",None)
            return jsonify(query=query,links=rows("link_revision"),judgments=rows("judgment"),
                           trials=trials,effects=rows("effect"),proposals=rows("proposal"))

    @app.get(BASE+"/trial/<identifier>")
    def trial(key,identifier):
        with store.database(root) as db:
            _,t,target,source = evidence.cut(db,key,identifier)
        # Audit only. The ranking and the model never receive the supplied drawings.
        try:
            contact = report.drawing_contact(root,store.catalog(root,key),{"targets":[target]})
            if target["name"] in contact:
                target["drawing_contact"] = contact[target["name"]]
        except (OSError,ValueError):
            target["drawing_unavailable"] = True
        return jsonify(response(t,target,source,evidence.projection(root,t)))

    @app.post(BASE+"/preview")
    def preview(key):
        return jsonify(execute_cut(root,key,body()))

    @app.post(BASE+"/save")
    def save_join_trial(key):
        return jsonify(execute_cut(root,key,body(),True))

    @app.post(BASE+"/judge")
    def judgment(key):
        return jsonify(judge(root,key,body()))

    @app.post(BASE+"/reverse")
    def find_analogues(key):
        return jsonify(reverse(root,key,body()))

    @app.get(BASE+"/export/<batch>")
    def export(key,batch):
        output = tempfile.TemporaryFile()
        try:
            evidence.bundle(root,key,batch,output)
            output.seek(0)
            return send_file(output,mimetype="application/zip",as_attachment=True,
                             download_name=batch+".zip",conditional=False)
        except Exception:
            output.close()
            raise
