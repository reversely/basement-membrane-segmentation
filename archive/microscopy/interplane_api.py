"""Same-origin operations for immutable predictions and post-reveal investigation."""
import csv
import io
import json
import tempfile
import zipfile

import numpy as np
from flask import jsonify, request, send_file

from . import acquire, evidence, interplane as lab, records, sectioning, store, surfaces
from .join_api import body, parameters

BASE = "/api/<key>/interplane"


def studies(root,key,batch):
    with store.database(root) as db:
        rows = db.execute("""SELECT a.study, a.created, a.payload,
            (SELECT phase FROM interplane WHERE study=a.study AND phase NOT IN ('review','exploration','serial_audit')
                ORDER BY seq DESC LIMIT 1) AS phase
            FROM interplane a WHERE workspace=? AND phase='plan'
            AND (? IS NULL OR json_extract(payload,'$.batch')=?) ORDER BY a.seq DESC""",(key,batch,batch))
        result = []
        for r in rows:
            plan = json.loads(r["payload"])
            result.append(dict(id=r["study"],created=r["created"],state=r["phase"],extent=plan["extent"],
                               batch=plan["batch"],exploratory=bool(plan.get("parent")),parent=plan.get("parent")))
        return result


def resolve(root,key,study,case):
    revealed = lab.read(root,key,study,"reveal",case)
    frozen = lab.read(root,key,study,"prediction",revealed["field"])
    if revealed["prediction"]!=records.digest(frozen):
        raise ValueError("Unbound prediction")
    idx = revealed["index"]
    return revealed,frozen,frozen["sites"][idx],frozen["predictions"][idx]


def case_detail(root,key,study,case):
    revealed,frozen,site,pred = resolve(root,key,study,case)
    data = acquire.load(root,revealed["product"])
    packet = acquire.load(root,frozen["packet"])
    metadata = json.loads(str(packet["metadata"]))
    for mode in ("geometry","tem"):
        for row in pred[mode]["ranking"]:
            ref = metadata[row["index"]]
            row["reference"] = ref
            if mode=="geometry":
                row["preview"] = evidence.pixels(packet["images"][row["index"]])
    audit = [dict(event=e,data=lab.read(root,key,study,e["phase"],e["name"]))
             for e in lab.history(root,key,study) if e["phase"] in ("review","exploration")]
    return dict(reveal=revealed,site=site,group=frozen["group"],pitch=frozen["pitch"],prediction=pred,
                footprint=frozen["footprint"],packet=frozen["packet"],
                products={k:a.tolist() for k,a in data.items()},
                actions=[r for r in audit if r["data"]["case"]==case])


def archive(root,key,study,output):
    ledger = lab.history(root,key,study)
    if not any(r["phase"]=="completed" for r in ledger):
        raise ValueError("Study incomplete")
    ids = set()
    stream = io.StringIO()
    csv_out = csv.writer(stream)
    csv_out.writerow(["case","field","group","x_px","y_px","distance_nm","role","native_left_nm","native_right_nm",
                      "native_width_nm","geometry_action","prediction_digest"])
    for event in ledger:
        phase = event["phase"]
        data = lab.read(root,key,study,phase,event["name"])
        event["data"] = data
        if phase=="prediction":
            ids.add(data["packet"])
        elif phase=="serial":
            ids.update(s["product"] for s in data["sources"]+list(data["masks"].values()))
        elif phase=="reveal":
            ids.update([data["product"],data["original"]])
            _,frozen,site,_ = resolve(root,key,study,event["name"])
            actions = dict(zip(data["native_rows"],data["decisions"].get("geometry",[])))
            for i,pair in enumerate(data["edges"]):
                role = "target" if i in data["native_rows"] else "context" if i in site["stations"] else "unused"
                csv_out.writerow([data["id"],data["field"],data["group"],site["x"],site["rows"][i],
                                  (i-10)*10,role,*(pair or [None,None]),pair[1]-pair[0] if pair else None,
                                  actions.get(i),data["prediction"]])
        elif phase=="exploration":
            ids.add(data["product"])
    with zipfile.ZipFile(output,"w",allowZip64=True) as z:
        z.writestr("manifest.json",store.packed(dict(study=study,workspace=key,ledger=ledger,
                   manifest=store.catalog(root,key))),compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("intercepts.csv",stream.getvalue(),compress_type=zipfile.ZIP_DEFLATED)
        for code in sorted(ids):
            path = root/"products"/(code+".npz")
            if acquire.images.digest(path.read_bytes())!=code:
                raise ValueError("Corrupt product")
            z.write(path,"products/"+path.name)


def register(app,root):
    lab.initialize(root)

    @app.get(BASE)
    def list_studies(key):
        return jsonify(studies(root,key,request.args.get("batch")))

    @app.post(BASE)
    def start_study(key):
        data = body()
        if not data.get("batch"):
            raise ValueError("Select a completed segmentation run")
        study = lab.commission(root,key,data["batch"],data.get("extent",100),data.get("parent"))
        lab.spawn(root,key,study)
        return jsonify(id=study),202

    @app.get(BASE+"/<study>")
    def inspect_study(key,study):
        plan = lab.read(root,key,study,"plan")
        events = lab.history(root,key,study)
        phases = {e["phase"] for e in events}
        data = {k:lab.read(root,key,study,k) for k in ("completed","failed","serial","locked","serial_audit") if k in phases}
        return jsonify(plan=plan,events=events,**data)

    @app.get(BASE+"/<study>/case/<case>")
    def inspect_case(key,study,case):
        return jsonify(case_detail(root,key,study,case))

    def source_for(key,study,identifier):
        source = next((s for s in lab.read(root,key,study,"serial")["sources"] if s["id"]==identifier),None)
        if not source:
            raise ValueError("Unknown serial reference")
        return source,acquire.load(root,source["product"])

    @app.get(BASE+"/<study>/surface/<identifier>")
    def inspect_surface(key,study,identifier):
        source,data = source_for(key,study,identifier)
        return jsonify(mesh=surfaces.geometry(data["field"],source["spacing"]),raw=data["raw"].tolist(),
                       masks=data["masks"].astype(int).tolist())

    @app.post(BASE+"/<study>/case/<case>/cut")
    def explore_cut(key,study,case):
        data = body()
        revealed,_,_,pred = resolve(root,key,study,case)
        if data.get("parent") not in {r["parent"] for r in pred["geometry"]["ranking"]}:
            raise ValueError("Patch outside this search")
        source,arrays = source_for(key,study,data["parent"])
        pose = parameters(data)
        if pose["pixel"]!=5:
            raise ValueError("Use the study grid")
        result = sectioning.render(arrays["field"],source["spacing"],pose)
        item = dict(case=case,parent=source["id"],pose=pose,matrix=sectioning.transform(pose).tolist(),
                    prediction=revealed["prediction"],stage="post-reveal",actor="researcher")
        if data.get("save") is True:
            item["product"] = acquire.product(root,projection=result)
            lab.append(root,key,study,"exploration",item,records.uid(),"researcher")
        return jsonify(cut=item,projection=evidence.pixels(result))

    @app.post(BASE+"/<study>/case/<case>/review")
    def review_prediction(key,study,case):
        data = body()
        revealed,_,_,_ = resolve(root,key,study,case)
        if (data.get("decision") not in ("Unresolved","Inspect localization","Inspect geometry","Retain original")
                or not isinstance(data.get("reason"),str) or not 1<=len(data["reason"].strip())<=2000):
            raise ValueError("Choose a disposition and give a reason")
        item = dict(case=case,prediction=revealed["prediction"],actor="researcher",decision=data["decision"],
                    reason=data["reason"],evidence=revealed["product"])
        lab.append(root,key,study,"review",item,records.uid(),"researcher")
        return jsonify(item)

    @app.get(BASE+"/<study>/export")
    def export_prediction(key,study):
        output = tempfile.TemporaryFile()
        try:
            archive(root,key,study,output)
            output.seek(0)
            return send_file(output,mimetype="application/zip",as_attachment=True,
                             download_name="interplane-"+study+".zip",conditional=False)
        except Exception:
            output.close()
            raise
