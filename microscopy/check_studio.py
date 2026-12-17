"""Exercise the desk with real committed crops and no paid calls."""
import json
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest

from .studio import Studio, create_app, ownership, PROTOCOL, MODEL, verify
from .studio import operations as ops, agent
from .studio.ledger import Conflict


@pytest.fixture
def desk(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    return Studio(tmp_path)


def submit(s, action, ident=None, rev=0, **kwargs):
    return s.command(dict(action=action, id=ident, revision=rev, actor="Reviewer",
                          request_id=str(uuid.uuid4()), **kwargs))["id"]


def new(s):
    return submit(s,"create",objective="What changes if we omit a face?",view="bend")


def remote(s):
    ident = new(s)
    s.key = "fake-credential-for-testing"
    submit(s,"start",ident,limit=4,backend="claude",model=MODEL,consent=True)
    return ident


def response(op, **args):
    return dict(id="msg_test", usage=dict(input_tokens=120,output_tokens=30),
                stop_reason="tool_use",content=[dict(type="tool_use", name=op,
                input=dict(reason="Check a control", **args))])


def test_real_study_and_replay(desk,tmp_path):
    ident = new(desk)
    submit(desk,"start",ident,limit=9,backend="local")
    for _ in range(10):
        desk.tick(ident)
    doc = Studio(tmp_path).snapshot(ident)
    assert doc["plan"]["status"] == "completed"
    results = [e for e in doc["events"] if e["kind"] == "operation"]
    assert [x["op"] for x in results] == ["inspect","infer","overlap","profile","track","section","section","finish"]
    assert results[-2]["result"]["count"] < results[-3]["result"]["count"]
    assert results[2]["result"]["shared"] == 26860
    assert verify(doc,True) == doc["events"][-1]["hash"]
    doc["events"][1]["reason"] = "changed"
    with pytest.raises(ValueError,match="chain"):
        verify(doc)


def test_claude_scoped_turns_and_manual_evidence(desk,monkeypatch):
    ident = remote(desk)
    calls = []
    def fake(key, data):
        assert key == desk.key
        calls.append(data)
        if len(calls) == 1:
            return response("profile",view="bend",x=501,y=344)
        return response("finish",verdict="Unresolved")
    monkeypatch.setattr(agent,"request",fake)
    desk.tick(ident)
    submit(desk,"guidance",ident,reason="Use a second angle")
    desk.tick(ident)
    assert len(calls)==2
    doc = desk.snapshot(ident)
    assert doc["plan"]["status"]=="completed" and doc["plan"]["input_tokens"]==240
    assert doc["plan"]["output_tokens"]==60
    assert "Use a second angle" in json.dumps(calls[1])
    assert calls[0]["messages"][0]["content"][1]["source"]["data"]
    assert "revise" not in [t["name"] for t in calls[0]["tools"]]
    assert desk.key not in json.dumps(doc) and desk.key not in json.dumps(calls)
    assert desk.key.encode() not in desk.path.read_bytes()
    verify(doc,True)
    assert len(calls)==2


@pytest.mark.parametrize("op,args", [("revise",{}),("inspect",{"view":"../../private"}),
                                      ("profile",{"view":"bend","x":1,"y":20}),
                                      ("finish",{"verdict":"Supported","result":999})])
def test_restricted_actions(desk,monkeypatch,op,args):
    ident = remote(desk)
    monkeypatch.setattr(agent,"request",lambda *a:response(op,**args))
    desk.tick(ident)
    doc = desk.snapshot(ident)
    assert doc["plan"]["status"] == "failed" and not doc["plan"]["edits"]
    assert doc["events"][-1]["kind"]=="failed"


@pytest.mark.parametrize("control",["pause","cancel","guidance","operation"])
def test_control_during_request(desk,monkeypatch,control):
    ident = remote(desk)
    def fake(key, data):
        submit(desk,control,ident,reason="New evidence",op="revise",args=dict(view="27",station=5,x=709,y=70))
        return response("finish",verdict="Supported")
    monkeypatch.setattr(agent,"request",fake)
    desk.tick(ident)
    doc = desk.snapshot(ident)
    assert doc["events"][-1]["kind"] == "discarded"
    assert doc["plan"]["status"] == dict(pause="paused",cancel="cancelled").get(control,"queued")
    assert doc["plan"]["used"] == 1 and doc["plan"]["input_tokens"] == 120
    if control=="operation":
        assert doc["plan"]["edits"] == {"27/5":[709,70]}


def test_duplicate_conflict_and_branch(desk):
    ident = new(desk)
    args = dict(view="28",station=100,x=610,y=710)
    payload = dict(id=ident,revision=0,actor="Eve",action="operation",request_id="one",
                   op="revise",args=args,reason="Contour drift")
    with ThreadPoolExecutor(2) as pool:
        a,b = pool.map(desk.command,[payload,payload])
    assert a == b and a["cursor"]==2
    with pytest.raises(Conflict):
        desk.command(dict(payload,request_id="two"))
    with pytest.raises(Conflict):
        desk.command(dict(payload,reason="Changed"))
    for through in [1,2]:
        other = submit(desk,"create",parent=ident,through=through,objective="Check drift",view="28")
        snap = desk.snapshot(other)
        verify(snap, True)
        assert snap["plan"]["revision"]==through-1
    assert desk.snapshot(ident)["plan"]["cursor"]==2


def test_recovery_ownership_and_budget(tmp_path,desk):
    with ownership(tmp_path):
        with pytest.raises(RuntimeError):
            with ownership(tmp_path):
                pass
        ident = new(desk)
        submit(desk,"start",ident,backend="local",limit=2)
        desk.claim(ident)
    with ownership(tmp_path):
        reopened = Studio(tmp_path)
        reopened.recover()
        assert reopened.snapshot(ident)["plan"]["status"]=="paused"
        submit(reopened,"resume",ident)
        reopened.tick(ident)
        assert reopened.snapshot(ident)["plan"]["status"]=="exhausted"
        with pytest.raises(Conflict):
            submit(reopened,"resume",ident)


def test_local_api_and_missing_key(desk):
    client = create_app(desk).test_client()
    headers = {"X-Interplane":PROTOCOL}
    key = "synthetic-key-never-use"
    assert client.post("/api/connection",json=dict(key=key)).status_code==403
    assert client.post("/api/connection",json=dict(key=key),headers=dict(headers, Origin="https://bad.example")).status_code==403
    assert client.get("/api/runs",base_url="http://bad.example").status_code==403
    ident = new(desk)
    with pytest.raises(ValueError, match="Connect"):
        submit(desk,"start",ident,backend="claude",limit=4,model=MODEL,consent=True)
    assert client.post("/api/connection",json=dict(key=key),headers=headers).json=={"connected":True}
    with pytest.raises(ValueError,match="Connect"):
        submit(desk,"start",ident,backend="claude",limit=4,model=MODEL)
    assert client.get("/api/contract").json["tools"]==ops.TOOLS
    assert client.get("/api/runs/"+ident+"?after=1").json["events"]==[]
    assert client.get("/api/runs/"+ident+"/verify").json["operations"]==0
    assert client.get("/api/image/bad").status_code==400
    assert key not in client.get("/api/runs").text


@pytest.mark.parametrize("view", ["bend","gap","contrast","adjacent","28"])
def test_preloaded_roi_matches_native_model(view):
    import numpy as np
    from . import acquire
    args = dict(view=view, x=500, y=380, size=192)
    r = ops.execute("infer",args,{})
    raw = np.asarray(ops.image(view))
    votes = []
    for f, t in r["thresholds"].items():
        scores = acquire.predict(raw, r["pitch_nm"], [f])
        votes.append(scores[284:476,404:596]>=t)
    assert list(r["thresholds"]) == ([acquire.MANIFEST["fields"][r["field"]]["group"]]
                                      if view in ops.TEM else sorted(acquire.HEADS))
    mask = np.zeros((192,192),bool)
    for j,row in enumerate(r["mask_runs"]):
        for a,b in zip(row[::2], row[1::2], strict=True):
            mask[j,a:b] = True
    np.testing.assert_array_equal(mask,np.sum(votes,axis=0)>len(votes)//2)
    assert r["pixels"] == mask.sum()
    assert r["native_xy"]==[r["origin"][0]+404,r["origin"][1]+284]
    assert ops.preview(view,{},r) != ops.preview(view,{})
    with pytest.raises(ValueError,match="outside"):
        ops.execute("infer",dict(args,x=0),{})

def test_tem_workflow(desk,monkeypatch):
    client = create_app(desk).test_client()
    assert len(client.get("/api/validation/tilt").json["axes"]["BBa"]["views"]) == 5
    assert client.get("/api/validation/secret").status_code == 404
    args = dict(specimen="perforated",spacing="50",beam="helical",tilt=0,diameter_nm=40,phase_pct=50)
    with pytest.raises(ValueError, match="phase"):
        ops.validate("simulate_tem",dict(args,specimen="NOMAD"))
    ident = new(desk)
    submit(desk,"operation",ident,op="simulate_tem",args=args,reason="Test a 40 nm hole.")
    submit(desk,"start",ident,limit=4,backend="local")
    for _ in range(4):
        desk.tick(ident)
    doc = desk.snapshot(ident)
    steps = [e for e in doc["events"] if e["kind"]=="operation"]
    assert doc["plan"]["status"]=="completed"
    assert [e["args"]["spacing"] for e in steps[1:3]]==["50","70"]
    assert steps[3]["args"]["beam"]=="straight"
    assert steps[0]["result"]["centre"][0] > steps[0]["result"]["centre"][1]+.18
    assert verify(doc,True)==doc["events"][-1]["hash"]
    ident = remote(desk)
    monkeypatch.setattr(agent,"request",lambda *a:response("simulate_tem",**args))
    desk.tick(ident)
    doc = desk.snapshot(ident)
    assert doc["events"][-1]["op"]=="simulate_tem"
    packet = agent.packet(doc["plan"], doc["events"], {})
    assert "rasters" not in packet["messages"][0]["content"][0]["text"]
