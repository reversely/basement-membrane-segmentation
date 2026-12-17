"""SQLite collection registry, private browser drafts and append-only revisions."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .images import checked_line, digest


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


@contextmanager
def database(root):
    db = sqlite3.connect(root / "workspace.sqlite", timeout=15)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize(root):
    root.mkdir(parents=True, exist_ok=True)
    with database(root) as db:
        db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS collections (
                id TEXT PRIMARY KEY, manifest TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS revisions (
                collection TEXT, revision INTEGER, token TEXT UNIQUE, created TEXT, state TEXT,
                PRIMARY KEY(collection,revision)
            );
            CREATE TABLE IF NOT EXISTS drafts (
                collection TEXT, client TEXT, stamp INTEGER, base INTEGER, state TEXT,
                PRIMARY KEY(collection,client)
            );
            CREATE TABLE IF NOT EXISTS checkpoints (
                collection TEXT, client TEXT, stamp INTEGER,
                PRIMARY KEY(collection,client)
            );
        """)


def register(root, manifest):
    data = packed(dict(manifest, schema=1))
    key = digest(data.encode())[:24]
    with database(root) as db:
        db.execute("INSERT OR IGNORE INTO collections VALUES (?,?)", (key, data))
    return key


def catalog(root, key):
    with database(root) as db:
        row = db.execute("SELECT manifest FROM collections WHERE id=?", (key,)).fetchone()
    if not row:
        raise ValueError("Collection unavailable.")
    return json.loads(row[0])


def validate(manifest, state):
    records = {r["name"]: r for r in manifest["records"]}
    fields = [r for r in records if records[r]["kind"] != "SBF-SEM"]
    planes = [r for r in records if r not in fields]
    pair = state["pair"]
    if (not isinstance(pair, list) or len(pair) != min(2, len(fields)) or
            len(set(pair)) != len(pair) or any(r not in fields for r in pair)):
        raise ValueError("Select distinct fields in this collection.")
    if state["plane"] not in (planes or [None]) or state["active"] not in pair + planes:
        raise ValueError("Invalid acquisition.")
    if state["active"] in planes and state["active"] != state["plane"]:
        raise ValueError("Active plane differs from the displayed plane.")
    if (not isinstance(state["question"], str) or not state["question"].strip()
            or len(state["question"]) > 200 or not isinstance(state["notes"], str)
            or len(state["notes"]) > 4000):
        raise ValueError("Check question and notes.")
    if (not isinstance(state["views"], dict) or type(state["overlay"]) is not bool or
            any(name not in state["views"] for name in pair + ([state["plane"]] if planes else []))):
        raise ValueError("Invalid viewport.")
    for name, view in state["views"].items():
        record = records[name]
        if "line" in view:
            line = checked_line(record, view["line"])
            if max(abs(line[0]-line[2]), abs(line[1]-line[3])) > 65535:
                raise ValueError("Profile too long.")
        for prop, low, high in (("x", 0, record["width"]), ("y", 0, record["height"]),
                                ("zoom", 0.00001, 32), ("contrast", 0.25, 4),
                                ("brightness", 0.25, 3)):
            value = view[prop]
            if type(value) not in (float, int) or not low <= value <= high:
                raise ValueError("Invalid viewport limits.")


def commit(root, key, payload):
    base = payload["base"]
    token = payload["token"]
    state = packed(payload["state"])
    if not isinstance(token, str) or len(token) != 36 or type(base) is not int:
        raise ValueError("Missing revision identity.")
    with database(root) as db:
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT * FROM revisions WHERE token=?", (token,)).fetchone()
        if prior:
            if prior["state"] != state or prior["collection"] != key:
                raise ValueError("Request ID already used.")
            return prior["revision"]
        latest = db.execute("SELECT coalesce(max(revision),0) FROM revisions WHERE collection=?",
                            (key,)).fetchone()[0]
        if base != latest:
            raise FileExistsError("A newer revision exists. Review history before saving.")
        db.execute("INSERT INTO revisions VALUES (?,?,?,?,?)",
                   (key, base+1, token, datetime.now(timezone.utc).isoformat(), state))
        db.execute("DELETE FROM drafts WHERE collection=? AND client=? AND stamp<=?",
                   (key, payload["client"], payload["stamp"]))
        db.execute("""INSERT INTO checkpoints VALUES (?,?,?)
                      ON CONFLICT(collection,client) DO UPDATE SET stamp=max(stamp,excluded.stamp)""",
                   (key, payload["client"], payload["stamp"]))
        return base+1
