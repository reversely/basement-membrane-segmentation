import argparse
import json
import os
import sys
import webbrowser
import uuid
from pathlib import Path

from waitress import create_server

from . import images, store, evidence, records, report, worker, interplane, interplane_api
from .nomad_data import PROJECT, lung
from .server import create_app


def verify(root):
    with store.database(root) as db:
        keys = [row[0] for row in db.execute("SELECT id FROM collections")]
    if not keys:
        raise SystemExit("Import a collection first.")
    for key in keys:
        manifest = store.catalog(root, key)
        for record in manifest["records"]:
            images.verify(root, record)
        print(key, len(manifest["records"]), "acquisitions verified")


def main():
    parser = argparse.ArgumentParser(prog="nomad microscopy")
    parser.add_argument("action", choices=["import-lung", "desk", "studio", "verify", "submit", "status",
                                            "pause", "resume", "cancel", "replay", "export", "report",
                                            "predict", "audit-prediction", "export-prediction"])
    parser.add_argument("--study")
    parser.add_argument("--reference-study",help="Exploratory serial drawing selection on the same frozen sites")
    parser.add_argument("--extent",type=int,choices=[80,90,100],default=100)
    parser.add_argument("--collection")
    parser.add_argument("--batch")
    parser.add_argument("--offline", action="store_true", help="Deterministic retrieval without VLM calls")
    parser.add_argument("--portable", action="store_true", help="Use W and local contrast for all input fields")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--root", type=Path, default=os.getenv("MICROSCOPY_ROOT", PROJECT/".nomad/microscopy"))
    parser.add_argument("--port", type=int)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(sys.argv[2:] if sys.argv[1:2] == ["microscopy"] else None)
    root = args.root.resolve()
    if args.action == "studio":
        from .studio import serve
        serve(root / "studio", 8767 if args.port is None else args.port, args.open)
        return
    if args.port is None:
        args.port = 8766
    app = create_app(root)
    if args.action == "import-lung":
        print("Human lung collection", store.register(root, lung(root)))
    elif args.action == "verify":
        verify(root)
    elif args.action=="desk":
        server = create_server(app, host=args.host, port=args.port, threads=6,
                               max_request_body_size=256*1024**2)
        url = f"http://{args.host}:{server.effective_port}/"
        print("Microscopy workspace", url, root, flush=True)
        if args.open:
            webbrowser.open(url)
        server.run()
    else:
        if not args.collection:
            parser.error("Pass --collection with the ID returned by import-lung or verify")
        key = args.collection
        if args.action=="predict":
            study = interplane.commission(root,key,args.batch,args.extent,args.reference_study)
            print(study,flush=True)
            interplane.run(root,key,study)
            return
        if args.action in ("audit-prediction","export-prediction"):
            if not args.study:
                parser.error("Pass --study with the ID returned by predict")
            if args.action=="audit-prediction":
                print(json.dumps(interplane.verify(root,key,args.study)))
            else:
                target = args.output or root/("interplane-"+str(uuid.UUID(args.study))+".zip")
                with target.open("xb") as out:
                    interplane_api.archive(root,key,args.study,out)
                print(target)
            return
        if args.action=="submit":
            batch = worker.commission(root,key,dict(agent="offline" if args.offline else "qwen3-vl:2b",
                                                    portable=args.portable))
            worker.spawn(root,key,batch)
            print(batch)
            return
        with store.database(root) as db:
            job = records.analysis(db,key,args.batch)
        if not job:
            parser.error("No matching analysis")
        batch = job["id"]
        if args.action=="replay":
            print(json.dumps(evidence.verify(root,key,batch)))
        elif args.action=="report":
            data = json.dumps(report.summary(root,key,batch),indent=2,allow_nan=False)
            if args.output:
                with args.output.open("x",encoding="utf8") as out:
                    print(data,file=out)
                print(args.output)
            else:
                print(data)
        elif args.action=="export":
            target = args.output or root/(batch+".zip")
            with target.open("xb") as output:
                print(json.dumps(evidence.bundle(root,key,batch,output)))
            print(target)
        elif args.action=="status":
            result = job.pop("result")
            print(json.dumps(dict(job,targets=len(result["targets"]),patches=len(result["sources"]),
                                  compared=len(result["summaries"]),usage=result.get("usage")),indent=2))
        else:
            print(worker.control(root,key,batch,args.action))


if __name__ == "__main__":
    main()
