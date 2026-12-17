"""Run with the microscopy project's locked pytest environment."""
from io import BytesIO
from uuid import uuid4

import numpy as np
from PIL import Image

from .server import create_app

HEADERS = {"X-NOMAD": "microscopy"}


def image(pixels, kind="PNG", extras=()):
    output = BytesIO()
    options = {}
    if extras:
        options.update(save_all=True, append_images=[Image.fromarray(p) for p in extras])
    Image.fromarray(pixels).save(output, kind, **options)
    output.seek(0)
    return output, "sample." + kind.lower()


def upload(client, files, **changes):
    form = dict(x="2", y="3", kind="SEM", files=files, title="Collection")
    return client.post("/api/collections", data=form | changes, headers=HEADERS)


def test_native_measurement_and_pyramid(tmp_path):
    client = create_app(tmp_path).test_client()
    raw = np.arange(601*513, dtype=np.uint16).reshape(601,513)
    key = upload(client, [image(raw, "TIFF")]).json["id"]
    url = "/api/" + key
    record = client.get(url).json["manifest"]["records"][0]
    assert record["pitch"] == [2,3] and record["bits"] == 16
    assert client.post(url+"/verify",headers=HEADERS).json == {"count":1}
    result = client.get(url+"/profile/S01?line=0,0,3,4").json
    assert result["length_nm"] == np.hypot(6,12)
    assert result["values"] == raw[[0,1,2,3,4],[0,1,2,2,3]].tolist()
    assert client.get(url+"/profile/S01?line=0,0,513,4").status_code == 400
    tile = client.get(url+"/tile/S01/array/0/1/1")
    assert Image.open(BytesIO(tile.data)).size == (1,89)
    path = tmp_path/"arrays"/record["array"]/"0.npy"
    with path.open("r+b") as file:
        file.seek(-1,2)
        file.write(b"\x00")
    assert client.post(url+"/verify",headers=HEADERS).status_code == 400
    assert upload(client, [image(raw, "TIFF")]).json["id"] == key
    assert client.post(url+"/verify",headers=HEADERS).status_code == 200


def test_stack_and_independent_calibrations(tmp_path):
    client = create_app(tmp_path).test_client()
    pixels = np.zeros((16,20),dtype=np.uint8)
    key = upload(client,[image(pixels,"TIFF",[pixels+42])],kind="SBF-SEM",step="66").json["id"]
    new = upload(client,[image(pixels)],parent=key,kind="TEM",x="9",y="10").json["id"]
    result = client.get("/api/"+new).json["manifest"]
    assert result["step_nm"] == 66
    assert [r["pitch"] for r in result["records"]] == [[2,3],[2,3],[9,10]]
    assert len(client.get("/api/"+key).json["manifest"]["records"]) == 2
    assert client.get("/api/"+new+"/profile/0002?line=0,0,1,1").json["values"] == [42,42]
    assert upload(client,[image(pixels)],x="nan").status_code == 400
    assert upload(client,[image(pixels),image(pixels.T)],kind="SBF-SEM").status_code == 400
    assert upload(client,[image(np.zeros((16,20,3),np.uint8))]).status_code == 400
    assert len(client.get("/api/collections").json) == 2


def test_drafts_revision_races_and_restart(tmp_path):
    client = create_app(tmp_path).test_client()
    key = upload(client,[image(np.arange(16,dtype=np.uint8).reshape(4,4))]).json["id"]
    url = "/api/"+key
    view = dict(x=1,y=1,zoom=1,brightness=1,contrast=1,line=[0,0,3,3])
    state = dict(version=3,notes="",pair=["S01"],plane=None,active="S01",
                 views={"S01":view},overlay=False)
    data = dict(client=str(uuid4()),token=str(uuid4()),stamp=100,base=0,state=state)

    def send(action, **changes):
        return client.post(url+"/"+action,json=data|changes,headers=HEADERS)

    assert client.post(url+"/save",json=data).status_code == 403
    assert send("draft").status_code == 200
    assert send("draft",stamp=99).status_code == 200
    query = url+"?client="+data["client"]
    assert client.get(query).json["draft"]["stamp"] == 100
    assert send("save").json == {"revision":1}
    client = create_app(tmp_path).test_client()
    assert send("save").json == {"revision":1}
    assert send("save",token=str(uuid4())).status_code == 409
    assert send("draft",stamp=99).status_code == 200
    assert client.get(query).json["draft"] is None
    assert send("save",token=str(uuid4()),base=1,stamp=101,state=state|{"notes":"New"}).status_code == 200
    assert client.get(url+"/revision/1?export").json["profiles"]["S01"]["values"] == [0,5,10,15]
    assert client.get(url+"/revision/1").json["state"] == state
    assert len(client.get(query).json["history"]) == 2


def test_upgrade_preserves_edits_and_retains_legacy_outside_active_views(tmp_path):
    import json
    from . import store
    client = create_app(tmp_path).test_client()
    key = upload(client, [image(np.ones((40, 40), dtype=np.uint8))], kind="TEM").json["id"]
    manifest = store.catalog(tmp_path, key)
    manifest["origin"] = "https://nomad.test/"
    manifest["records"][0]["name"] = "T11"
    key = store.register(tmp_path, manifest)
    url = "/api/"+key
    view = dict(x=12, y=12, zoom=1, brightness=1, contrast=1,
                example=True, line=[1468,781,1632,945])
    old = dict(question="Does apparent widening persist across views?", notes="", pair=["T11"],
               active="T11", plane=None, views={"T11":view}, overlay=False)
    edited = old | {"notes":"Observed here", "views":{"T11":dict(view,line=[2,3,9,7])}}
    with store.database(tmp_path) as db:
        for i, state in enumerate([old, edited, old], 1):
            db.execute("INSERT INTO revisions VALUES (?,?,?,?,?)",
                       (key,i,str(uuid4()),"original",json.dumps(state)))
        db.execute("INSERT INTO drafts VALUES (?,?,?,?,?)",
                   (key,"test",100,3,json.dumps(old|{"question":"Authored text"})))
    for _ in range(2):
        client = create_app(tmp_path).test_client()
        data = client.get(url+"?client=test").json
        assert data["base"] == 3 and [r["revision"] for r in data["history"]] == [2]
        assert data["draft"]["state"]["authored"] == "Authored text"
        assert not data["draft"]["state"]["views"]
        assert client.get(url+"/revision/1?export").status_code == 404
        exported = client.get(url+"/revision/2?export").json
        assert exported["state"]["notes"] == "Observed here"
        assert exported["profiles"]["T11"]["line"] == [2,3,9,7]
        assert "example" not in json.dumps(exported)
        assert old["question"] not in json.dumps([data,exported])
        with store.database(tmp_path) as db:
            assert db.execute("SELECT count(*) FROM legacy_archive").fetchone()[0] == 4
    assert client.post(url+"/draft",json={"state":old},headers=HEADERS).status_code == 400
    payload = dict(client=str(uuid4()),token=str(uuid4()),stamp=123,base=3,state=exported["state"])
    assert client.post(url+"/save",json=payload,headers=HEADERS).json == {"revision":4}


def test_surface_spacing_and_missing_sections():
    from .surfaces import geometry
    field = np.tile(np.arange(9,dtype=float)-3.5, (6,5,1))
    field[2] = np.nan
    mesh = geometry(field, [37,3,2])
    a = np.asarray(mesh["vertices"])
    assert np.allclose(a[:,0], -1)
    assert np.ptp(a[:,1]) == 12
    assert a[:,2].min() == -111 and a[:,2].max() == 74
    assert mesh["contours"][2] == []
    assert max(np.ptp(a[t,2]) for t in mesh["triangles"]) == 37


def test_empty_and_content_replacement(tmp_path):
    client = create_app(tmp_path).test_client()
    assert client.get("/api/collections").json == []
    for kind in ("TEM", "SBF-SEM"):
        keys = []
        for value in (17, 22):
            pixels = np.full((22, 44), value, dtype=np.uint8)
            key = upload(client, [image(pixels)], kind=kind, title=str(uuid4())).json["id"]
            data = client.get("/api/"+key).json
            assert not data["history"] and not data["draft"]
            assert client.get("/api/"+key+"/join").json == {}
            keys.append(data["manifest"]["records"][0]["array"])
        assert len(set(keys)) == 2
