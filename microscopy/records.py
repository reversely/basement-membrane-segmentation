"""Immutable scientific ledger in the existing workspace, plus rebuildable run indexes."""
import json
import time
import uuid

from . import store, images

TABLES = ("observation_revision","search_run","trial","link_revision","judgment","effect","proposal")


def uid():
    return str(uuid.uuid4())


def digest(data):
    return images.digest(store.packed(data).encode())


def initialize(root):
    store.initialize(root)
    with store.database(root) as db:
        db.executescript("""
          CREATE TABLE IF NOT EXISTS analysis (
            id TEXT PRIMARY KEY, workspace TEXT, state TEXT, stage TEXT, created REAL,
            updated REAL, pid INTEGER, token TEXT, plan TEXT, result TEXT, parent TEXT
          );
          CREATE TABLE IF NOT EXISTS workspace_event (
            sequence INTEGER PRIMARY KEY, workspace TEXT, command TEXT UNIQUE, actor TEXT,
            kind TEXT, payload TEXT, hash TEXT, previous INTEGER, created REAL
          );
          CREATE TRIGGER IF NOT EXISTS freeze_event BEFORE UPDATE ON workspace_event
            BEGIN SELECT RAISE(ABORT,'immutable event'); END;
          CREATE TRIGGER IF NOT EXISTS retain_event BEFORE DELETE ON workspace_event
            BEGIN SELECT RAISE(ABORT,'immutable event'); END;
        """)
        for table in TABLES:
            db.executescript(f"""
              CREATE TABLE IF NOT EXISTS {table} (
                id TEXT PRIMARY KEY, batch TEXT, search TEXT, payload TEXT, hash TEXT, created REAL
              );
              CREATE INDEX IF NOT EXISTS {table}_lookup ON {table}(batch,search);
              CREATE TRIGGER IF NOT EXISTS freeze_{table} BEFORE UPDATE ON {table}
                 BEGIN SELECT RAISE(ABORT,'immutable evidence'); END;
              CREATE TRIGGER IF NOT EXISTS retain_{table} BEFORE DELETE ON {table}
                 BEGIN SELECT RAISE(ABORT,'immutable evidence'); END;
            """)


def append(db,table,batch,search,data):
    assert table in TABLES
    data.setdefault("id",uid())
    db.execute(f"INSERT INTO {table} VALUES (?,?,?,?,?,?)",
               (data["id"],batch,search,store.packed(data),digest(data),time.time()))
    return data["id"]


def read(db,table,key,batch=None):
    assert table in TABLES
    row = db.execute(f"SELECT * FROM {table} WHERE id=?",(key,)).fetchone()
    if not row or batch and row["batch"]!=batch:
        raise ValueError("Unknown or incompatible evidence")
    data = json.loads(row["payload"])
    if digest(data)!=row["hash"]:
        raise ValueError("Scientific receipt mismatch")
    return data


def items(db,table,batch,search=None):
    assert table in TABLES
    sql = f"SELECT payload,hash FROM {table} WHERE batch=?"
    args = [batch]
    if search:
        sql+=" AND search=?"
        args.append(search)
    result = []
    for row in db.execute(sql+" ORDER BY rowid",args):
        if images.digest(row["payload"].encode())!=row["hash"]:
            raise ValueError("Scientific receipt mismatch")
        result.append(json.loads(row["payload"]))
    return result


def event(db,key,kind,data,actor="worker",command=None):
    prior = db.execute("SELECT max(sequence) FROM workspace_event WHERE workspace=?",(key,)).fetchone()[0]
    db.execute("INSERT INTO workspace_event VALUES (NULL,?,?,?,?,?,?,?,?)",
               (key,command or uid(),actor,kind,store.packed(data),digest(data),prior,time.time()))


def analysis(db,key,batch=None):
    args = [key]
    query = "SELECT * FROM analysis WHERE workspace=?"
    if batch:
        query += " AND id=?"
        args.append(batch)
    row = db.execute(query+" ORDER BY created DESC LIMIT 1",args).fetchone()
    if not row:
        if batch:
            raise ValueError("Unknown analysis")
        return None
    result = dict(row)
    for name in ("plan","result"):
        result[name] = json.loads(result[name])
    return result
