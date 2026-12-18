"""Exercise installed acquisitions and a completed run in an isolated SQLite backup."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from . import evidence, records, store
from .nomad_data import PROJECT
from .server import create_app


def check(source,root):
    with store.database(source) as db,store.database(root) as backup:
        db.backup(backup)
        row = backup.execute("""SELECT workspace,id FROM analysis WHERE state='completed'
            AND json_array_length(result,'$.sources')>0 AND json_array_length(result,'$.targets')>0
            ORDER BY created DESC LIMIT 1""").fetchone()
        if row is None:
            raise ValueError("Commission a mixed project first")
        key,batch = row
        job = records.analysis(backup,key,batch)
    for directory,pattern in [("arrays","*/*.npy"),("products","*.npz")]:
        for file in (source/directory).glob(pattern):
            dest = root/file.relative_to(source)
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.hardlink_to(file)
    client = create_app(root).test_client()
    base = f"/api/{key}/join/"
    def post(path,data,status=200):
        response = client.post(base+path,json=data,headers={"X-NOMAD":"microscopy"})
        assert response.status_code==status,response.get_data(as_text=True)[:240]
        return response.get_json()
    trial = next(s["trial"] for s in job["result"]["summaries"] if s["trial"])
    saved = client.get(base+"trial/"+trial).get_json()
    pose = dict(saved["trial"]["pose"],angle=12.5)
    cut = dict(trial=trial,pose=pose,command=records.uid())
    new = post("save",cut)
    assert new["trial"]["id"]==post("save",cut)["trial"]["id"]
    assert new["trial"]["parent"]==trial
    assert new["trial"]["projection"]!=saved["trial"]["projection"]
    post("save",dict(cut,reason="different"),400)
    post("preview",dict(cut,trial=records.uid()),400)
    post("preview",dict(cut,pose=dict(pose,pixel=0)),400)
    post("preview",dict(source=saved["target"]["id"],pose=pose),400)
    source_id = saved["source"]["id"]
    alone = post("preview",dict(source=source_id,pose=pose))
    assert alone["projection"]==new["projection"] and alone["target"] is None
    reverse = post("reverse",dict(batch=batch,source=source_id,pose=pose,command=records.uid()))
    assert len(reverse["results"])==len(job["result"]["summaries"])
    first = dict(command=records.uid(),trial=trial,disposition="rejected",reason="Test disagreement")
    second = dict(first,command=records.uid(),disposition="unresolved",reason="Test stale write")
    post("judge",dict(first,disposition="accepted"),400)
    a = post("judge",first)
    b = post("judge",second)
    assert a["id"]!=b["id"] and b["branch"]
    assert a==post("judge",first)
    events = client.get(base+"events").get_json()
    after = events[-2]["sequence"]
    replica = create_app(root).test_client()
    assert replica.get(base+f"events?after={after}").get_json()[0]==events[-1]
    assert replica.get(base+"trial/"+trial).get_json()==saved
    branch = replica.get(base+"trial/"+new["trial"]["id"]).get_json()
    assert branch["trial"]==new["trial"]
    print(evidence.verify(root,key,batch))


if __name__=="__main__":
    source = Path(os.getenv("MICROSCOPY_ROOT",PROJECT/".nomad/microscopy"))
    with TemporaryDirectory(dir=source) as temp:
        check(source,Path(temp))
