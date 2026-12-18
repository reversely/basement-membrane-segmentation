"""Anti-leakage, abstention, provenance and native refinement checks."""
import sqlite3
import json

import numpy as np
import pytest

from . import conditional as method, interplane as lab, interplane_inputs as inputs
from . import interplane_eval as evaluation, store, acquire


def context():
    return [[-25,25] if i in method.C else None for i in range(21)]


def test_hidden_pixels_cannot_change_site_selection_or_estimation():
    raw = np.random.default_rng(8).integers(0,256,(512,600),dtype=np.uint8)
    for pitch,fold in [([5,5],"T01"),([7,12],None),([15.61,15.61],"T40")]:
        _,hidden = inputs.design(raw.shape,pitch)
        altered = raw.copy()
        altered[hidden] = 255-raw[hidden]
        sites,receipt = inputs.contexts(raw,pitch,fold,100)
        assert sites and (sites,receipt)==inputs.contexts(altered,pitch,fold,100)
        for site in sites:
            assert not any(hidden[site["rows"][i]] for i in site["stations"])
            assert all(hidden[site["rows"][i]] for i in method.U)
            assert len(set(site["rows"][i] for i in site["stations"]))==len(site["stations"])


def test_reference_centres_cannot_select_poses_or_change_weights(tmp_path):
    bank = np.zeros((5,21,161),"f")
    bank[:,:,75:86] = 1
    refs = [dict(kind="geometry",parent=k) for k in "AABCD"]
    before = method.predict([context()],refs,bank)[0]
    bank[0,8:13] = 0
    after = method.predict([context()],refs,bank)[0]
    assert before["geometry"]["agreement"]!=after["geometry"]["agreement"]
    ranks = before["geometry"]["ranking"]
    assert ranks==after["geometry"]["ranking"]
    assert [r["parent"] for r in ranks]==list("ABCD")
    assert ranks[0]["ties"]==[1] and sum(r["weight"] for r in ranks)==pytest.approx(1)
    assert ranks[0]["weight"]==ranks[1]["weight"] and ranks[-1]["weight"]==0
    stored = lab.packet(tmp_path,[context()],[dict(r,image=image) for r,image in zip(refs,bank)])
    assert lab.match(tmp_path,stored)==[after]
    bank[0,10] = np.nan
    missing = method.predict([context()],refs,bank)[0]
    assert missing["geometry"]["ranking"]==ranks
    assert missing["geometry"]["agreement"] is None and missing["tem"]["agreement"] is None
    bad = context()
    bad[10]=[0,50]
    with pytest.raises(ValueError):
        method.predict([bad],refs,bank)


def test_insufficient_context_and_preserved_gaps():
    result = method.predict([[None]*21],[],[])[0]
    assert result["geometry"]["reason"] and result["linear"] is None
    x = np.arange(-200,201,5)
    raw = np.where(abs(x)<25,10,200)[None]
    empty = np.zeros_like(raw,bool)
    forecast = (abs(x)<25)[None]
    mask,reasons = evaluation.guidance(raw,empty,x,5,forecast)
    assert not mask.any() and reasons==["Gap preserved"]
    assert evaluation.counts(empty,empty)["dice"] is None
    assert inputs.contexts(raw,[5,5],None,100)[0]==[]


def test_append_only_lock_and_wrong_workspace(tmp_path):
    lab.initialize(tmp_path)
    lab.append(tmp_path,"first","run","locked",{"T":"digest"})
    with pytest.raises(ValueError):
        lab.read(tmp_path,"second","run","locked")
    with pytest.raises(sqlite3.IntegrityError):
        lab.append(tmp_path,"first","run","locked",{})
    with store.database(tmp_path) as db,pytest.raises(sqlite3.IntegrityError):
        db.execute("DELETE FROM interplane")
    assert lab.read(tmp_path,"first","run","locked")=={"T":"digest"}


def test_packet_omits_all_target_information(tmp_path):
    product = lab.packet(tmp_path,[context()],[])
    data = acquire.load(tmp_path,product)
    assert set(data)=={"contexts","metadata","images"}
    assert json.loads(str(data["contexts"]))==[context()]
    assert data["images"].shape==(0,21,161)
