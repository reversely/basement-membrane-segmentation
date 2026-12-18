"""Serialized writes, revision-checked operations and a browser-independent worker."""
import hashlib
import json
import logging
import os
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager

from . import agent, operations as ops

MODEL = "claude-sonnet-4-6"
ACTIVE = {"queued", "running"}
PROTOCOL = "interplane.studio.v1"


class Conflict(ValueError):
    pass


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def short(value, size=1000):
    if not isinstance(value, str) or not 0 < len(value.strip()) <= size:
        raise ValueError(f"Enter 1–{size} characters")
    return value.strip()


def public(plan):
    return {k:v for k,v in plan.items() if k not in ("ticket", "edits")}


def elapsed(start):
    return round((time.monotonic()-start)*1000, 2)


def record(plan, events, kind, actor, **fields):
    item = dict(seq=len(events)+1, at=time.time(), kind=kind, actor=actor, revision=plan["revision"],
                previous=events[-1]["hash"] if events else plan["source"], **fields)
    item["hash"] = digest(item)
    events.append(item)
    plan["updated"] = item["at"]
    plan["cursor"] = item["seq"]


def verify(doc, recompute=False):
    plan = doc["plan"]
    if plan["source"] != digest(doc["manifest"]):
        raise ValueError("Manifest mismatch")
    if (plan["objective"], plan["view"], plan["owner"]) != (
            doc["events"][0]["reason"], doc["events"][0]["view"], doc["events"][0]["actor"]):
        raise ValueError("Plan differs from the initial request")
    if recompute and (doc["manifest"]["operator"] != ops.VERSION or doc["manifest"]["inputs"] != ops.SOURCE):
        raise ValueError("Operator or input version changed")
    edits = {}
    previous = plan["source"]
    for index, e in enumerate(doc["events"], 1):
        if e["seq"] != index or e["previous"] != previous or digest({k:v for k,v in e.items() if k!="hash"}) != e["hash"]:
            raise ValueError("Invalid journal chain")
        if e["kind"] == "operation":
            if recompute and ops.execute(e["op"], e["args"], edits) != e["result"]:
                raise ValueError(f"Replay mismatch at {index}")
            if e["op"] == "revise":
                edits[e["result"]["key"]] = e["result"]["point"]
        previous = e["hash"]
    if edits != plan["edits"] or len(doc["events"]) != plan["cursor"]:
        raise ValueError("Invalid revision")
    return previous


def operation(plan, events, actor, op, args, reason, **metadata):
    start = time.monotonic()
    reason = short(reason)
    result = ops.execute(op, args, plan["edits"])
    if op == "revise":
        plan["edits"][result["key"]] = result["point"]
        plan["revision"] += 1
    record(plan, events, "operation", actor, op=op, args=args, reason=reason, result=result,
           duration_ms=elapsed(start), **metadata)


class Studio:
    def __init__(self, root):
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / "investigations.sqlite"
        self.key = os.getenv("ANTHROPIC_API_KEY", "")
        self.stop = threading.Event()
        with self.db() as db:
            db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, updated REAL, plan TEXT, manifest TEXT);
                CREATE TABLE IF NOT EXISTS history(id TEXT, seq INTEGER, item TEXT, PRIMARY KEY(id, seq));
                CREATE TRIGGER IF NOT EXISTS frozen BEFORE UPDATE ON history BEGIN SELECT RAISE(ABORT,'immutable'); END;
                CREATE TRIGGER IF NOT EXISTS retain BEFORE DELETE ON history BEGIN SELECT RAISE(ABORT,'immutable'); END;
                CREATE TABLE IF NOT EXISTS requests(token TEXT PRIMARY KEY, fingerprint TEXT, id TEXT, cursor INTEGER);
            """)

    @contextmanager
    def db(self, write=False):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
        finally:
            db.close()

    def list(self):
        with self.db() as db:
            return [public(json.loads(row[0])) for row in db.execute("SELECT plan FROM sessions ORDER BY updated DESC")]

    def load(self, db, ident):
        row = db.execute("SELECT plan,manifest FROM sessions WHERE id=?", (ident,)).fetchone()
        if not row:
            raise ValueError("Unknown investigation")
        events = [json.loads(it[0]) for it in db.execute("SELECT item FROM history WHERE id=? ORDER BY seq", (ident,))]
        doc = dict(plan=json.loads(row[0]), manifest=json.loads(row[1]), events=events)
        verify(doc)
        return doc

    def snapshot(self, ident):
        with self.db() as db:
            doc = self.load(db, ident)
        doc["plan"].pop("ticket", None)
        return doc

    def save(self, db, doc, start):
        p = doc["plan"]
        db.execute("INSERT INTO sessions VALUES (?,?,?,?) ON CONFLICT(id) DO UPDATE SET "
                   "updated=excluded.updated, plan=excluded.plan",
                   (p["id"], p["updated"], encode(p), encode(doc["manifest"])))
        db.executemany("INSERT INTO history VALUES (?,?,?)",
                       [(p["id"], e["seq"], encode(e)) for e in doc["events"][start:]])

    def create(self, db, payload, actor):
        view = payload["view"]
        ops.validate("inspect", dict(view=view))
        parent = payload.get("parent")
        original = self.load(db, short(parent, 64)) if parent else None
        source = dict(contract=PROTOCOL, operator=ops.VERSION, inputs=ops.SOURCE, fields=ops.FIELDS,
                      protocol="Exploratory review of released crops. Unpaired modalities. Drawing-seeded serial trace.")
        plan = dict(id=uuid.uuid4().hex, objective=short(payload["objective"], 500), owner=actor,
                    view=view, parent=parent, source=digest(source), status="ready", revision=0, edits={},
                    backend="local", model=None, used=0, limit=0, input_tokens=0, output_tokens=0, cursor=0)
        events = []
        record(plan, events, "created", actor, reason=plan["objective"], view=view)
        if original:
            parent_plan = original["plan"]
            if parent_plan["source"] != plan["source"]:
                raise Conflict("Parent uses a different operator or source")
            upto = payload["through"]
            if type(upto) is not int or not 1 <= upto <= parent_plan["cursor"]:
                raise ValueError("Invalid branch point")
            for e in original["events"][:upto]:
                if e.get("op") == "revise" and e["kind"] == "operation":
                    operation(plan, events, e["actor"], "revise", e["args"], e["reason"], inherited=e["hash"])
            last = original["events"][upto-1]
            findings = [dict(seq=e["seq"], actor=e["actor"], op=e.get("op"),
                             reason=e["reason"], summary=e.get("result",{}).get("summary"))
                        for e in original["events"][:upto] if e["kind"] in ("operation","note","guidance")]
            record(plan, events, "inherited", actor, parent=parent, through=upto, evidence=last["hash"],
                   findings=findings[-6:],
                   reason=(last.get("reason","")+" "+last.get("result",{}).get("summary","")).strip())
        return dict(plan=plan, events=events, manifest=source)

    def command(self, payload):
        token = short(payload["request_id"], 100)
        fingerprint = digest(payload)
        actor = short(payload["actor"], 50)
        if actor.lower() in ("local", "claude", "system"):
            raise ValueError("Choose a researcher name")
        if self.key and self.key in encode(payload):
            raise ValueError("Use Agent settings for credentials")
        with self.db(True) as db:
            prior = db.execute("SELECT fingerprint,id,cursor FROM requests WHERE token=?", (token,)).fetchone()
            if prior:
                if prior[0] != fingerprint:
                    raise Conflict("Request ID already used")
                return dict(id=prior[1], cursor=prior[2])
            if payload["action"] == "create":
                doc = self.create(db, payload, actor)
                start = 0
            else:
                doc = self.load(db, short(payload["id"], 64))
                start = len(doc["events"])
                self.apply(doc, payload, actor)
            for e in doc["events"][start:]:
                e.pop("hash")
                e.update(request_id=token, previous=doc["events"][e["seq"]-2]["hash"] if e["seq"]>1 else doc["plan"]["source"])
                e["hash"] = digest(e)
            self.save(db, doc, start)
            p = doc["plan"]
            db.execute("INSERT INTO requests VALUES (?,?,?,?)", (token, fingerprint, p["id"], p["cursor"]))
            return dict(id=p["id"], cursor=p["cursor"])

    def apply(self, doc, data, actor):
        p, events = doc["plan"], doc["events"]
        action = data["action"]
        if data["revision"] != p["revision"]:
            raise Conflict("A researcher changed this revision. Reload or branch from your earlier step.")
        if action in ("operation", "start", "resume") and (doc["manifest"]["operator"] != ops.VERSION or
                                                             doc["manifest"]["inputs"] != ops.SOURCE):
            raise Conflict("Source version changed. Create a new investigation.")
        if action == "operation":
            operation(p, events, actor, data["op"], data["args"], data["reason"], input_revision=p["revision"])
            return
        if action in ("note", "guidance"):
            target = data.get("evidence", p["cursor"])
            if type(target) is not int or not 1 <= target <= p["cursor"]:
                raise ValueError("Choose a recorded event")
            if action == "guidance":
                p["revision"] += 1
            record(p, events, action, actor, reason=short(data["reason"]), evidence=target)
            return
        status = p["status"]
        if action == "start" and status == "ready":
            backend = data["backend"]
            limit = data["limit"]
            if backend not in ("local", "claude") or type(limit) is not int or not 1 <= limit <= 30:
                raise ValueError("Choose an agent and 1–30 turns")
            p.update(backend=backend, limit=limit, model=agent.model_id(data["model"]) if backend=="claude" else None)
        elif action == "resume" and status in ("paused", "failed") and p["used"] < p["limit"]:
            pass
        elif action == "pause" and status in ACTIVE:
            p.update(status="paused", ticket=None)
            record(p, events, "paused", actor, reason="Paused. Any in-flight reply is discarded and its turn remains charged.")
            return
        elif action == "cancel" and status in ACTIVE | {"paused", "failed"}:
            p.update(status="cancelled", ticket=None)
            record(p, events, "cancelled", actor, reason="Investigation stopped by researcher.")
            return
        else:
            raise Conflict("State changed or budget exhausted. Check the run or start a branch.")
        if p["backend"] == "claude" and (not self.key or data.get("consent") is not True):
            raise ValueError("Connect Claude and confirm sharing this investigation.")
        p.update(status="queued", ticket=None)
        record(p, events, action, actor, backend=p["backend"], model=p["model"], limit=p["limit"],
               reason=f'{p["backend"].title()} · up to {p["limit"]} turns')

    def recover(self):
        # Called only under the process-wide OS lock. Never reissue an ambiguous paid request.
        for item in self.list():
            if item["status"] == "running":
                with self.db(True) as db:
                    doc = self.load(db, item["id"])
                    p, events = doc["plan"], doc["events"]
                    p.update(status="paused", ticket=None)
                    record(p, events, "paused", "system", reason="Interrupted turn charged. Review before resuming.")
                    self.save(db, doc, len(events)-1)

    def claim(self, ident):
        with self.db(True) as db:
            doc = self.load(db, ident)
            p, events = doc["plan"], doc["events"]
            if p["status"] != "queued":
                return None
            if doc["manifest"]["operator"] != ops.VERSION or doc["manifest"]["inputs"] != ops.SOURCE or (
                    p["backend"] == "claude" and not self.key):
                p.update(status="failed")
                record(p, events, "failed", "system", reason="Input, operator or Claude key unavailable.")
                self.save(db, doc, len(events)-1)
                return None
            p.update(status="running", ticket=uuid.uuid4().hex, used=p["used"]+1)
            record(p, events, "turn", p["backend"], reason=f'Deciding next operation · turn {p["used"]}', turn=p["used"])
            self.save(db, doc, len(events)-1)
            return doc

    def tick(self, ident):
        doc = self.claim(ident)
        if doc is None:
            return
        claimed = doc["plan"]
        backend = claimed["backend"]
        start = time.monotonic()
        meta = dict(turn=claimed["used"], input_revision=claimed["revision"], based_on=claimed["cursor"]-1)
        error = None
        try:
            if backend == "claude":
                payload = agent.packet(claimed, doc["events"], claimed["edits"])
                meta.update(input_digest=digest(payload))
                reply = agent.request(self.key, payload)
                for k in ("input_tokens", "output_tokens"):
                    meta[k] = int(reply["usage"][k])
                meta["response_id"] = short(reply["id"], 150)
                op, args, reason = agent.parse(reply)
            else:
                op, args, reason = ops.local(claimed, doc["events"], claimed["edits"])
            if op not in ops.AGENT:
                raise ValueError("Restricted operation")
            ops.validate(op, args)
            short(reason)
        except ValueError as exc:
            error = str(exc) if type(exc) is ValueError and not isinstance(exc, json.JSONDecodeError) else "Invalid response"
        except Exception:
            error = "Agent connection, response or source failed. Check configuration."
        meta["decision_ms"] = elapsed(start)
        with self.db(True) as db:
            doc = self.load(db, ident)
            p, events = doc["plan"], doc["events"]
            first = len(events)
            for k in ("input_tokens", "output_tokens"):
                p[k] += meta.get(k, 0)
            if p.get("ticket") != claimed["ticket"]:
                record(p, events, "discarded", backend, reason="Turn invalidated by run control.", **meta)
            else:
                p.update(ticket=None, status="queued")
                if p["revision"] != claimed["revision"]:
                    record(p, events, "discarded", backend, reason="Input revised. Reassess with current evidence.", **meta)
                elif error:
                    p.update(status="failed")
                    record(p, events, "failed", backend, reason=error, **meta)
                else:
                    try:
                        operation(p, events, backend, op, args, reason, **meta)
                        if op == "finish":
                            p.update(status="completed")
                    except Exception:
                        p.update(status="failed")
                        record(p, events, "failed", backend, op=op, args=args, reason="Tool failed. Check input artifacts.", **meta)
                if p["used"] >= p["limit"] and p["status"] == "queued":
                    p.update(status="exhausted")
                    record(p, events, "exhausted", "system", reason="Turn limit reached. Review results or branch.")
            self.save(db, doc, first)

    def work(self):
        blocked = set()
        while not self.stop.wait(1):
            for p in reversed(self.list()):
                if p["status"] == "queued" and p["id"] not in blocked:
                    try:
                        self.tick(p["id"])
                    except Exception:
                        # A damaged journal cannot be appended to. Keep other runs available.
                        logging.exception("Cannot advance investigation %s", p["id"])
                        blocked.add(p["id"])
                    break
