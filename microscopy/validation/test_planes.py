"""Controls for independent withholding, sealing and native measurement support."""
import json

import numpy as np
import pytest

from microscopy.validation import planes


def test_no_held_image_in_prediction_and_no_reveal_on_tampering(tmp_path,monkeypatch):
    monkeypatch.setattr(planes,"SIDE",64)
    monkeypatch.setattr(planes,"ORIGINS",[(64,64)])
    raw = np.random.default_rng(345).integers(256,size=(192,192),dtype=np.uint8)
    seen = []

    def image(face,marked=False):
        seen.append((face,marked))
        return raw

    monkeypatch.setattr(planes,"image",image)
    receipts = []
    for target in planes.TARGETS:
        receipts.append(planes.predict(tmp_path,target))
        assert seen == [(i,False) for i in planes.FACES if i!=target]
        seen.clear()
    lock = planes.publish(tmp_path,planes.encode(dict(predictions=receipts)),"json")
    data = planes.evaluate(tmp_path,lock)
    assert seen == [(i,False) for i in planes.TARGETS]+[(31,True)]
    for fold in data["folds"]:
        assert all((arm["drawing"] is None)==(fold["target"]!=31)
                   for arm in fold["methods"].values())
    seen.clear()
    last = json.loads((tmp_path/receipts[-1]).read_bytes())
    (tmp_path/last["mask_artifact"]).write_bytes(b"invalid")
    with pytest.raises(ValueError,match="digest"):
        planes.evaluate(tmp_path,lock)
    assert not seen


@pytest.mark.parametrize("target",[27,31])
def test_alignment_sign_interior_and_endpoint(target):
    rng = np.random.default_rng(211)
    raw = rng.integers(256,size=(256,256),dtype=np.uint8)
    sources = {i:np.roll(raw,4*(i-target),axis=1) for i in planes.FACES if i!=target}
    for i,dyx in planes.offsets(sources,target).items():
        assert dyx.tolist() == [0,4*(i-target)]
    with pytest.raises(ValueError,match="six sources"):
        planes.offsets({**sources,target:raw},target)


def test_stationary_band_and_ambiguous_profiles():
    line = np.abs(np.arange(57)-28)<=3
    band = np.tile(line,(6,10,1))
    for target in planes.TARGETS:
        preds = planes.forecast([i for i in planes.FACES if i!=target],band,target)
        for mask in preds.values():
            np.testing.assert_array_equal(mask,band[0])
    assert planes.line_pair(line) == (-24.5,24.5)
    line[28] = False
    assert planes.line_pair(line) is None
    assert planes.line_pair(np.ones(57,bool)) is None


def test_metrics_count_missing_support_and_keep_dropouts_separate():
    ref = np.tile([-14.,14.],(2,5,1))
    pred = ref+[7.,14.]
    ref[:,1] = np.nan
    pred[1,1] = np.nan
    pred[1,3] = np.nan
    report = planes.metrics(ref,pred)
    assert report["coverage"] == 7/8
    assert report["image_dropouts"] == 2
    assert report["dropout_concordant"] == report["dropout_spanned"] == 1
    assert report["median_abs_edge_nm"] == 10.5
    assert report["median_abs_intercept_nm"] == 7
    assert report["triplets"] == 1
    assert report["median_abs_angle_deg"] == report["median_abs_curvature_per_nm"] == 0
    empty = planes.metrics(ref,pred,np.zeros((2,5),bool))
    assert empty["paired"] == 0 and empty["median_abs_edge_nm"] is None
