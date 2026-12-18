"""Independent loopback investigation desk. No evaluator or study-ledger access."""
import ipaddress
import os
import re
import threading
import webbrowser
from contextlib import contextmanager
from pathlib import Path

from flask import Flask, Response, abort, jsonify, request, send_from_directory
from waitress import create_server

from . import operations as ops
from .ledger import Conflict, MODEL, PROTOCOL, Studio, verify


@contextmanager
def ownership(root):
    root.mkdir(parents=True, exist_ok=True)
    with (root / "controller.lock").open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise RuntimeError("This investigation desk is already running. Open the existing address.") from None
        yield


def create_app(studio):
    app = Flask(__name__, static_folder="web", static_url_path="/ui")
    app.config["MAX_CONTENT_LENGTH"] = 16384

    @app.before_request
    def guard():
        if request.host.split(":")[0] not in ("localhost", "127.0.0.1") or not ipaddress.ip_address(request.remote_addr).is_loopback:
            abort(403)
        if request.method == "POST" and (request.headers.get("X-Interplane") != PROTOCOL or
                request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin" or
                request.headers.get("Origin", request.host_url.rstrip("/")) != request.host_url.rstrip("/") or
                not request.is_json):
            abort(403)

    @app.after_request
    def secure(response):
        response.headers.update({"Cache-Control":"no-store", "X-Content-Type-Options":"nosniff",
            "Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"})
        return response

    @app.errorhandler(Conflict)
    def conflict(error):
        return jsonify(error=str(error), code="conflict"), 409

    @app.errorhandler(ValueError)
    def invalid(error):
        return jsonify(error=str(error), code="invalid_request"), 400

    @app.errorhandler(KeyError)
    @app.errorhandler(TypeError)
    def missing(error):
        return jsonify(error="Check the request fields", code="invalid_request"), 400

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/font")
    def font():
        return send_from_directory(ops.DATA.parents[1], "instrument-sans.woff2")

    @app.get("/api/validation/<name>")
    def validation(name):
        if name not in ("bench", "sparse", "planes", "dense", "tilt", "aperture"):
            abort(404)
        return send_from_directory(ops.sparse.OUT, name+".json")

    @app.get("/api/contract")
    def contract():
        return jsonify(version=PROTOCOL, tools=ops.TOOLS, agent_tools=list(ops.AGENT), views=ops.FIELDS,
                       traces=ops.META["traces"][::-1], model=MODEL, operator=ops.VERSION,
                       transport={"method":"POST", "path":"/api/command",
                                  "headers":{"X-Interplane":PROTOCOL, "Content-Type":"application/json"}},
                       common={"request_id":"unique string, reuse on transport retry", "actor":"researcher name",
                               "action":"command name", "id":"run id except create",
                               "revision":"current plan.revision except create"},
                       commands={"create":{"objective":"1–500 characters", "view":"view id",
                                           "parent":"optional run id", "through":"event number required with parent"},
                                 "start":{"backend":["local","claude"],"limit":"1–30 turns",
                                          "model":"Claude model id for claude", "consent":"true for claude"},
                                 "pause":{}, "cancel":{}, "resume":{"consent":"true for claude"},
                                 "note":{"reason":"1–1000 characters","evidence":"optional event number"},
                                 "guidance":{"reason":"1–1000 characters","evidence":"optional event number"},
                                 "operation":{"op":"tool name","args":"tool input_schema","reason":"1–1000 characters"}},
                       read=["/api/runs","/api/runs/{id}?after={cursor}","/api/runs/{id}/verify",
                             "/api/runs/{id}?download=1","/api/image/{view}",
                             "/api/validation/{bench|sparse|planes|dense|tilt|aperture}"])

    @app.get("/api/runs")
    def runs():
        return jsonify(runs=studio.list(), connected=bool(studio.key))

    @app.get("/api/runs/<ident>")
    def run(ident):
        doc = studio.snapshot(ident)
        if "after" in request.args:
            after = int(request.args["after"])
            doc["events"] = [e for e in doc["events"] if e["seq"]>after]
        response = jsonify(doc)
        if request.args.get("download"):
            response.headers["Content-Disposition"] = f'attachment; filename="investigation-{doc["plan"]["id"]}.json"'
        return response

    @app.get("/api/runs/<ident>/verify")
    def replay(ident):
        doc = studio.snapshot(ident)
        return jsonify(head=verify(doc, True), operations=sum(e["kind"]=="operation" for e in doc["events"]))

    @app.get("/api/image/<name>")
    def image(name):
        return Response(ops.png(name), mimetype="image/png")

    @app.post("/api/connection")
    def connect():
        key = request.get_json()["key"]
        if key != "" and (not isinstance(key, str) or not re.fullmatch(r"[!-~]{15,512}", key)):
            raise ValueError("Check the API key")
        studio.key = key
        return jsonify(connected=bool(key))

    @app.post("/api/command")
    def command():
        return jsonify(studio.command(request.get_json()))

    return app


def serve(root, port, launch):
    with ownership(root):
        studio = Studio(root)
        server = create_server(create_app(studio), host="127.0.0.1", port=port, threads=6)
        url = f"http://127.0.0.1:{server.effective_port}/"
        studio.recover()
        thread = threading.Thread(target=studio.work, daemon=True)
        thread.start()
        print("Investigation desk", url, root, flush=True)
        if launch:
            webbrowser.open(url)
        try:
            server.run()
        finally:
            studio.stop.set()
            server.close()
