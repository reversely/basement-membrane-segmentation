"""Kill only a dedicated synthetic worker while its uncommitted file is open."""
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import acquire, evidence, images, records, store, worker
from .nomad_data import PROJECT


def interrupt(root, key, batch):
    import psutil

    def fail(stream, **arrays):
        stream.write(b"incomplete archive")
        stream.flush()
        psutil.Process().kill()

    np.savez_compressed = fail
    worker.run(root,key,batch)


def test_process_crash_and_resume(tmp_path):
    records.initialize(tmp_path)
    raw = np.random.default_rng(42).integers(0,255,(192,224),dtype="uint8")
    raw[:,100:112] = 0
    plane = images.add_image(tmp_path,raw,name="A",kind="TEM",pitch=[7,7],
                             source="generated",source_hash=images.digest(raw))
    key = store.register(tmp_path,dict(title="Crash test",records=[plane],step_nm=None))
    batch = worker.commission(tmp_path,key,dict(agent="offline",portable=True))
    base = [sys.executable,"-m"]
    args = [str(tmp_path),key,batch]
    result = subprocess.run(base+["microscopy.check_recovery",*args],cwd=PROJECT,timeout=60)
    assert result.returncode!=0
    assert any(f.read_bytes()==b"incomplete archive" for f in (tmp_path/"products").glob("*.tmp"))
    assert not list((tmp_path/"products").glob("*.npz"))
    with store.database(tmp_path) as db:
        job = records.analysis(db,key,batch)
        assert job["state"]=="running" and not job["result"]["predictions"]
    # Start the normal worker in the foreground so the test waits for its exit.
    from unittest.mock import patch
    with patch.object(worker,"spawn",lambda *args:subprocess.run(
            base+["microscopy.worker",*map(str,args)],cwd=PROJECT,timeout=90,check=True)):
        worker.control(tmp_path,key,batch,"resume")
    with store.database(tmp_path) as db:
        job = records.analysis(db,key,batch)
        assert job["state"]=="completed" and list(job["result"]["predictions"])==["A"]
        assert db.execute("SELECT COUNT(*) FROM workspace_event WHERE kind='started'").fetchone()[0]==2
        assert len(records.items(db,"search_run",batch))==len(job["result"]["targets"])
    assert acquire.cached_mask(tmp_path,job["result"]["predictions"]["A"]).shape==raw.shape
    assert evidence.verify(tmp_path,key,batch)["trials"]==0


if __name__=="__main__":
    interrupt(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
