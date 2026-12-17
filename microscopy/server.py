"""Same-origin instrument API. Serve behind an authenticated proxy for remote use."""
import json

from flask import Flask, abort, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from . import images, legacy, store
from .nomad_data import PROJECT
from .join_api import register_join
from . import interplane_api
from .surfaces import surface


def create_app(root):
    app = Flask(__name__, static_folder="web", static_url_path="/assets")
    app.config.update(MAX_CONTENT_LENGTH=256*1024**2, MAX_FORM_PARTS=110)

    register_join(app, root)
    interplane_api.register(app, root)

    @app.get("/api/<key>/join/surface/<identifier>")
    def geometry(key, identifier):
        return jsonify(surface(root, key, identifier))

    @app.before_request
    def check_request():
        if request.method == "POST" and (request.headers.get("X-NOMAD") != "microscopy"
                                          or request.headers.get("Sec-Fetch-Site") == "cross-site"):
            abort(403)

    @app.after_request
    def headers(response):
        if response.mimetype != "image/png":
            response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'")
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(ValueError)
    def invalid(error):
        return jsonify(error=str(error)), 400

    @app.errorhandler(FileNotFoundError)
    def missing(error):
        return jsonify(error="Missing image artifact. Restore the workspace or reimport the source."), 409

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/favicon.ico")
    def favicon():
        return "", 204

    @app.get("/instrument-sans.woff2")
    def font():
        return send_from_directory(PROJECT / "web", "instrument-sans.woff2")

    @app.get("/api/collections")
    def collections():
        with store.database(root) as db:
            rows = db.execute("SELECT id, json_extract(manifest,'$.title') AS title FROM collections ORDER BY rowid DESC")
            return jsonify([dict(row) for row in rows])

    @app.post("/api/collections")
    def upload():
        form = request.form
        title = form.get("title", "").strip()
        if not title or len(title) > 100:
            raise ValueError("Name the collection.")
        kind = form.get("kind")
        pitch = [images.spacing(form.get(axis)) for axis in ("x", "y")]
        step = images.spacing(form["step"]) if kind == "SBF-SEM" and form.get("step") else None
        parent = form.get("parent")
        manifest = store.catalog(root, parent) if parent else dict(
            records=[], step_nm=None, repeats=[], origin="Browser import", depth_note="Unknown")
        if parent:
            manifest["parent"] = parent
            if kind == "SBF-SEM" and any(r["kind"] == kind for r in manifest["records"]):
                raise ValueError("Start a new collection for a second stack.")
        if kind == "SBF-SEM":
            manifest.update(step_nm=step, depth_note="User supplied" if step else "Unknown")
        manifest["title"] = title
        names = {r["name"] for r in manifest["records"]}
        for item in images.uploaded(root, request.files.getlist("files"), kind, pitch):
            if kind != "SBF-SEM":
                index = 1
                while f"{kind[0]}{index:02}" in names:
                    index += 1
                item["name"] = f"{kind[0]}{index:02}"
                names.add(item["name"])
            manifest["records"].append(item)
        key = store.register(root, manifest)
        return jsonify(id=key)

    @app.get("/api/<key>")
    def snapshot(key):
        manifest = store.catalog(root, key)
        with store.database(root) as db:
            rows = db.execute("SELECT revision,created,json_extract(state,'$.authored') AS authored "
                              "FROM revisions WHERE collection=? ORDER BY revision DESC", (key,))
            history = [dict(row) for row in rows]
            draft = db.execute("SELECT * FROM drafts WHERE collection=? AND client=?",
                               (key, request.args.get("client"))).fetchone()
            return jsonify(manifest=manifest, history=history, base=store.latest_revision(db, key), draft=(
                dict(state=json.loads(draft["state"]), stamp=draft["stamp"], base=draft["base"])
                if draft else None))

    @app.post("/api/<key>/upgrade")
    def upgrade(key):
        manifest = store.catalog(root, key)
        payload = request.get_json()
        try:
            clean = legacy.convert(manifest, payload["state"])
            if clean:
                store.validate(manifest, clean)
        except (KeyError, TypeError, AttributeError, ValueError):
            clean = None
        with store.database(root) as db:
            legacy.archive(db, key, "browser", payload)
        return jsonify(state=clean)

    def record(key, name):
        for item in store.catalog(root, key)["records"]:
            if item["name"] == name:
                return item
        abort(404)

    @app.get("/api/<key>/tile/<name>/<layer>/<int:level>/<int:x>/<int:y>")
    def tile(key, name, layer, level, x, y):
        data = images.tile(root, record(key, name), layer, level, x, y)
        return data, 200, {"Content-Type": "image/png", "Cache-Control": "private,max-age=86400,immutable"}

    @app.get("/api/<key>/profile/<name>")
    def sample(key, name):
        line = [int(x) for x in request.args["line"].split(",")]
        return jsonify(images.profile(root, record(key, name), line))

    @app.post("/api/<key>/verify")
    def validate_files(key):
        manifest = store.catalog(root, key)
        for item in manifest["records"]:
            images.verify(root, item)
        return jsonify(count=len(manifest["records"]))

    @app.post("/api/<key>/<action>")
    def save(key, action):
        manifest = store.catalog(root, key)
        payload = request.get_json()
        try:
            store.validate(manifest, payload["state"])
            client, stamp, base = payload["client"], payload["stamp"], payload["base"]
            if (not isinstance(client, str) or len(client) != 36 or type(stamp) is not int
                    or not 0 < stamp < 2**53 or type(base) is not int or not 0 <= base < 2**31):
                raise ValueError("Invalid draft identity.")
            if action == "save":
                return jsonify(revision=store.commit(root, key, payload))
            if action != "draft":
                abort(404)
            with store.database(root) as db:
                db.execute("""INSERT INTO drafts SELECT ?,?,?,?,? WHERE NOT EXISTS
                    (SELECT 1 FROM checkpoints WHERE collection=? AND client=? AND stamp>=?)
                    ON CONFLICT(collection,client) DO UPDATE SET
                    stamp=excluded.stamp,base=excluded.base,state=excluded.state
                    WHERE excluded.stamp>drafts.stamp""",
                           (key, client, stamp, base, store.packed(payload["state"]), key, client, stamp))
            return jsonify(stamp=stamp)
        except FileExistsError as exc:
            return jsonify(error=str(exc)), 409
        except (KeyError, TypeError, OverflowError):
            raise ValueError("Incomplete or invalid workspace.") from None

    @app.get("/api/<key>/revision/<int:number>")
    def revision(key, number):
        manifest = store.catalog(root, key)
        with store.database(root) as db:
            row = db.execute("SELECT * FROM revisions WHERE collection=? AND revision=?",
                             (key, number)).fetchone()
        if not row:
            abort(404)
        state = json.loads(row["state"])
        result = dict(collection=key, revision=number, created=row["created"], state=state)
        if "export" in request.args:
            result.update(manifest=manifest, coordinates="zero-based pixel centres, x right, y down",
                          profiles={r["name"]: images.profile(root, r, state["views"][r["name"]]["line"])
                                    for r in manifest["records"] if "line" in state["views"].get(r["name"], {})})
            return jsonify(result), 200, {"Content-Disposition": f"attachment; filename={key}-r{number}.json"}
        return jsonify(result)

    return app
