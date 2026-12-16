"""Single-writer SQLite ledger and content-checked artifact store."""

import hashlib
import json
import sqlite3
import time
from pathlib import Path


SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS study (
  id TEXT PRIMARY KEY, manifest_hash TEXT NOT NULL, manifest TEXT NOT NULL,
  state TEXT NOT NULL, reason TEXT, started REAL NOT NULL, updated REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS jobs (
  key TEXT PRIMARY KEY, phase TEXT NOT NULL, search TEXT NOT NULL,
  fold TEXT NOT NULL, method TEXT NOT NULL, seed_offset INTEGER NOT NULL,
  state TEXT NOT NULL, attempt INTEGER NOT NULL DEFAULT 0,
  token TEXT, leased_at REAL, artifact_hash TEXT, receipt TEXT
);
CREATE TABLE IF NOT EXISTS decisions (
  search TEXT PRIMARY KEY, selected TEXT NOT NULL, reason TEXT NOT NULL,
  receipt TEXT NOT NULL, locked_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL,
  kind TEXT NOT NULL, detail TEXT NOT NULL
);
"""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest_bytes(value: bytes):
    return hashlib.sha256(value).hexdigest()


class Ledger:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def event(self, kind: str, detail: dict):
        self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,?,?)",
                        (time.time(), kind, canonical(detail)))
        self.db.commit()

    def init(self, study_id: str, manifest: dict):
        packed = canonical(manifest)
        key = digest_bytes(packed.encode())
        with self.db:
            row = self.db.execute("SELECT manifest_hash FROM study WHERE id=?", (study_id,)).fetchone()
            if row and row[0] != key:
                raise ValueError("Study ID already has an incompatible manifest")
            if not row:
                now = time.time()
                self.db.execute("INSERT INTO study VALUES(?,?,?,?,?,?,?)",
                                (study_id, key, packed, "ready", None, now, now))
        return key

    def set_state(self, state: str, reason: str | None = None):
        with self.db:
            self.db.execute("UPDATE study SET state=?,reason=?,updated=?",
                            (state, reason, time.time()))

    def state(self):
        row = self.db.execute("SELECT state,reason FROM study LIMIT 1").fetchone()
        return dict(row) if row else None

    def enqueue(self, phase: str, search: str, fold: str, method: str, seed_offset=0):
        key = f"{phase}/{search}/{fold}/{method}/{seed_offset}"
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO jobs(key,phase,search,fold,method,seed_offset,state) "
                            "VALUES(?,?,?,?,?,?, 'queued')",
                            (key, phase, search, fold, method, seed_offset))
        return key

    def next_job(self, phase: str):
        return self.db.execute("SELECT * FROM jobs WHERE phase=? AND state='queued' "
                               "ORDER BY search,fold,method,seed_offset LIMIT 1", (phase,)).fetchone()

    def lease(self, key: str, token: str):
        with self.db:
            row = self.db.execute("SELECT state,attempt FROM jobs WHERE key=?", (key,)).fetchone()
            if not row or row["state"] != "queued":
                return False
            self.db.execute("UPDATE jobs SET state='leased',attempt=attempt+1,token=?,leased_at=? WHERE key=?",
                            (token, time.time(), key))
        return True

    def commit(self, key: str, token: str, artifact: Path, receipt: dict):
        """Reject stale tokens and atomically bind one immutable artifact to a job."""
        artifact_hash = digest_bytes(artifact.read_bytes())
        with self.db:
            row = self.db.execute("SELECT state,token FROM jobs WHERE key=?", (key,)).fetchone()
            if not row or row["state"] != "leased" or row["token"] != token:
                self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,?,?)",
                                (time.time(), "stale_result", canonical({"key": key, "token": token})))
                return False
            self.db.execute("UPDATE jobs SET state='committed',artifact_hash=?,receipt=? WHERE key=?",
                            (artifact_hash, canonical(receipt), key))
            self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,?,?)",
                            (time.time(), "committed", canonical({"key": key, "hash": artifact_hash, "receipt_hash": digest_bytes(canonical(receipt).encode())})))
        return True

    def fail(self, key: str, token: str, reason: str, max_attempts: int):
        with self.db:
            row = self.db.execute("SELECT attempt,token,state FROM jobs WHERE key=?", (key,)).fetchone()
            if not row or row["token"] != token or row["state"] != "leased":
                return
            state = "queued" if row["attempt"] < max_attempts else "blocked"
            self.db.execute("UPDATE jobs SET state=?,token=NULL,leased_at=NULL WHERE key=?", (state, key))
            self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,?,?)",
                            (time.time(), "job_failure", canonical({"key": key, "reason": reason, "next": state})))

    def recover(self, timeout: int, max_attempts: int):
        rows = self.db.execute("SELECT key,token,leased_at FROM jobs WHERE state='leased'").fetchall()
        for row in rows:
            if time.time() - row["leased_at"] >= timeout:
                self.fail(row["key"], row["token"], "lease expired", max_attempts)

    def rows(self, phase: str | None = None):
        if phase:
            return self.db.execute("SELECT * FROM jobs WHERE phase=? ORDER BY key", (phase,)).fetchall()
        return self.db.execute("SELECT * FROM jobs ORDER BY key").fetchall()

    def counts(self):
        return {row[0]: row[1] for row in self.db.execute(
            "SELECT state,COUNT(*) FROM jobs GROUP BY state")}

    def decisions(self):
        return self.db.execute("SELECT * FROM decisions ORDER BY search").fetchall()

    def lock_decision(self, search: str, selected: str, reason: str, receipt: dict):
        with self.db:
            existing = self.db.execute("SELECT selected,reason,receipt FROM decisions WHERE search=?", (search,)).fetchone()
            if existing:
                if tuple(existing) != (selected, reason, canonical(receipt)):
                    raise ValueError("Cannot change a locked decision")
                return
            self.db.execute("INSERT INTO decisions VALUES(?,?,?,?,?)",
                            (search, selected, reason, canonical(receipt), time.time()))
            self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,?,?)",
                            (time.time(), "decision", canonical({"search": search, "selected": selected,
                                                                "reason": reason, "receipt": receipt})))
