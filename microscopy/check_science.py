"""Regression tests for real instrument code with small, known local fields."""
import numpy as np
import pytest

from . import records, search, sectioning as op, store, virtual_section, worker


def sheet():
    z,y,x = np.mgrid[-210:211:70,-150:151:5,-500:501:5]
    return virtual_section.reconstruct(np.abs(x-.18*z-.1*y)<48,[70,5,5]).astype("f")


def test_reference_geometry():
    field = sheet()
    p = op.pose(angle=15,pixel=5,slab=50)
    section = op.render(field,[70,5,5],p)
    reference,_ = virtual_section.section(field,[70,5,5],[210,150,500],15,5,50,(41,161))
    np.testing.assert_allclose(section,reference[::2],atol=1e-6)
    assert (op.transform(p)[:3,:3].T @ op.transform(p)[:3,:3] == pytest.approx(np.eye(3)))
    tilted = op.render(field,[70,5,5],op.pose(angle=-25,pixel=5,slab=50))
    assert search.projection_hash(tilted)!=search.projection_hash(section)
    assert op.measure(section,5)["widths"] != op.measure(tilted,5)["widths"]
    field[4] = np.nan
    assert np.isnan(op.render(field,[70,5,5],op.pose(depth=35))).all()
    assert np.isfinite(op.render(field,[70,5,5],op.pose())).all()
    with pytest.raises(ValueError):
        op.pose(slab=-1)


def test_gap_and_width_gates():
    arr = np.zeros((21,161))
    arr[:,70:91] = 1
    arr[6:14] = 0
    profile = op.measure(arr,5)
    assert profile["gaps"] == list(range(6,14))
    assert op.compare(profile,profile)["exclusion"]
    assert op.compare(profile,profile,"gap")["iou"] == 1
    other = arr.copy()
    other[:6] = np.nan
    assert op.compare(profile,op.measure(other,5),"gap")["exclusion"]
    arr[0,11] = arr[1,0] = 1
    arr[2] = np.nan
    assert op.measure(arr,5)["flags"][:3] == ["multiple","boundary","unsupported"]


def test_ties_and_withholding():
    field = sheet()
    profile = op.measure(op.render(field,[70,5,5],op.pose()),5)
    pool = dict(B=[profile],A=[profile,profile])
    ranking = op.retrieve(profile,pool,"width")
    assert ranking[0]["source"]=="A" and ranking[0]["ties"]==[0,1]
    del pool["A"]
    assert op.retrieve(profile,pool,"width")[0]["source"]=="B"
    assert op.retrieve(profile,{},"width")==[]
    blank = op.measure(np.full((21,161),np.nan),5)
    assert op.retrieve(profile,{"B":[blank]},"width")[0]["best"]["exclusion"]


def test_fencing_and_no_second_owner(tmp_path):
    records.initialize(tmp_path)
    key = store.register(tmp_path,dict(title="Synthetic",records=[],step_nm=70))
    command = records.uid()
    batch = worker.commission(tmp_path,key,dict(agent="offline",command=command))
    assert worker.commission(tmp_path,key,dict(agent="offline",command=command))==batch
    with pytest.raises(ValueError,match="reused"):
        worker.commission(tmp_path,key,dict(command=command))
    with pytest.raises(ValueError):
        worker.control(tmp_path,key,None,"cancel")
    first = worker.Worker(tmp_path,key,batch)
    with pytest.raises(worker.Stopped):
        worker.Worker(tmp_path,key,batch)
    worker.control(tmp_path,key,batch,"pause")
    with pytest.raises(worker.Stopped):
        first.save("checkpoint")
    with store.database(tmp_path) as db:
        assert records.analysis(db,key,batch)["state"]=="paused"
        db.execute("UPDATE analysis SET state='queued' WHERE id=?",(batch,))
    second = worker.Worker(tmp_path,key,batch)
    with pytest.raises(worker.Stopped):
        first.save("stale worker")
    second.save("replacement")
    assert worker.control(tmp_path,key,batch,"cancel")=="cancelled"
    with pytest.raises(worker.Stopped):
        second.save("late result")


def test_review_is_stable_and_budgeted():
    cases = [dict(name=str(i),kind="gap",eligible=3,separation=i*10,
                  votes={m:{"continuous":int(i==1)} for m in ("baseline","learned","refined")})
             for i in range(6)]
    first = search.order_review(cases)
    assert first["budget"]==2
    assert first["orders"]["baseline"]==["1","5","4","3","2","0"]
    assert first==search.order_review(cases)


def test_even_stack_uses_actual_anchor_and_adjacent_support():
    field = sheet()[1:]
    p = op.pose(pixel=5)
    plane = op.render(field,[70,5,5],p)
    np.testing.assert_array_equal(plane>=.5,field[3,10:51:2,20:-20]<=0)
    mask = np.zeros((121,201),bool)
    mask[:,99:102] = True
    plane[7:14] = 0
    profile = op.measure(plane,5)
    source = dict(faces=[dict(z=z,name=str(z),supported=True) for z in (-70,0,70)],spacing=[70,5,5])
    result = search.support(source,[mask]*3,profile,p)
    assert result["status"]=="continuous"
    for path in result["paths"]:
        assert np.max(abs(np.diff(path["path"],axis=0)))<=1
    source["faces"][1]["supported"] = False
    assert search.support(source,[mask]*3,profile,p)["status"]=="unknown"
    mask[60] = False
    mask[50:71,120] = True
    mask[[50,70],100:121] = True
    assert not search.trace_path(mask,np.array([[100,50],[100,70]]))


def test_missing_agent(monkeypatch):
    def unavailable(*args,**kwargs):
        raise OSError("model unavailable")
    monkeypatch.setattr(search.investigate,"request",unavailable)
    monkeypatch.setattr(search.acquire,"load",lambda *args:dict(raw=np.zeros((121,201))))
    trials = {k:dict(name=k,index=0,metric=dict(error=2,measured=20),pose=op.pose()) for k in "AB"}
    links = [dict(name=k,baseline=i,best=k) for i,k in enumerate("AB",1)]
    banks = {k:dict(stack=np.zeros((1,21,161))) for k in "AB"}
    decision = search.propose(None,dict(product="temporary"),links,trials,banks,"test")
    assert decision["status"]=="unavailable" and "choice" not in decision
