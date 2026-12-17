"""Orthogonal audits of analytic geometry and sparse morphology recovery."""
import csv
import json

import numpy as np
import pytest
from scipy.ndimage import map_coordinates

from microscopy import sectioning, virtual_section
from microscopy.validation import sparse


def test_closed_form_projection_and_tolerances():
    table = sparse.analytical()
    assert len(table)==12 and all(row["passed"] for row in table)
    thin = [r["expected_nm"] for r in table if not r["slab_nm"]]
    assert np.round(thin,1).tolist() == [50.,51.8,57.7,70.7,100.,193.2]
    slab = table[-1]
    assert slab["extent_nm"] > 2*slab["majority_width_nm"]


@pytest.mark.parametrize("diameter,step,count,bounds",[
    (40,50,200,[0,65]), (40,70,428,[0,75]), (80,50,0,[62.2,97.1]),
    (80,70,0,[56.6,100]), (120,50,0,[91.1,100]), (120,70,0,[73,100])])
def test_user_reference_and_piecewise_integration(diameter,step,count,bounds):
    offsets, missed, measured = sparse.phase_reference(diameter,step)
    assert missed.sum()==count
    assert np.round(np.array(sparse.interval(measured))*100,1).tolist()==bounds
    for shift, predicted in zip(offsets, measured, strict=True):
        faces = np.arange(-3,4)*step-shift
        knots = np.r_[-35,faces[abs(faces)<35],35]
        line = np.interp(knots,faces,abs(faces)<diameter/2)
        assert np.trapezoid(line,knots)/70 == pytest.approx(predicted,abs=1e-12)


@pytest.mark.parametrize("depth",[10,10.5])
def test_shared_reconstruction_and_instrument_agree(depth):
    z,y,x = np.ogrid[-3:4,-20:21,-64:65]
    spacing = (70,7,7)
    field = virtual_section.reconstruct(sparse.phantom("perforated",70*z-depth,7*y,7*x),spacing)
    actual = sectioning.render(field,spacing,sectioning.pose(angle=0,slab=70,pixel=5,depth=depth))
    expected, valid = virtual_section.section(field,spacing,(210+depth,140,448),0,5,70,(41,161))
    assert valid.all()
    np.testing.assert_array_equal(actual>=.5, expected[::2]>=.5)
    if depth==10.5:
        np.testing.assert_allclose(actual,expected[::2],atol=1e-6)
    # Adding the origin before or after unit conversion can move an exact
    # zero crossing by one ULP. Explain every discrepant sample independently.
    for i,j in np.argwhere(abs(actual-expected[::2])>1e-6):
        y_nm, x_nm = (i-10)*10, (j-80)*5
        ties = 0
        for w in ((np.arange(35)+.5)/35-.5)*70:
            a = [(depth+w)/70+3,y_nm/7+20,x_nm/7+64]
            b = [(210+depth+w)/70,(y_nm+140)/7,(x_nm+448)/7]
            u,v = map_coordinates(field,np.stack([a,b],axis=1),order=1)
            if (u<=0)!=(v<=0):
                assert max(abs(u),abs(v))<1e-12
                ties += 1
        assert abs(actual[i,j]-expected[2*i,j])<=ties/35+1e-6


@pytest.mark.parametrize("shift",[True,False])
def test_occupancy_and_connectivity_control(shift):
    n = 24 if shift else 25
    z = np.arange(-3,4)*50-17.3
    coords = (np.arange(n)-(n-1)/2)*7
    samples = sparse.phantom("perforated",z[:,None,None],coords[None,:,None],coords[None,None,:])
    control = sparse.occupancy_control(samples,z,50,shift)
    w,y,x = np.mgrid[-34:35:2,-70:71:7,-70:71:7]
    expected = map_coordinates(samples.astype(float),[(w-z[0])/50,(y-coords[0])/7,
                                                     (x-coords[0])/7],order=1)
    np.testing.assert_allclose(expected.mean(axis=0),control,atol=1e-12)
    assert sparse.bridges(np.eye(5))
    assert not sparse.bridges(np.array([[1,0,0],[1,0,0],[0,0,1]]))


def test_generated_truth_and_projection_coverage():
    z,y,x = np.ogrid[-2:3,-3:4,-90:91]
    for name in sparse.SHAPES:
        mask = sparse.phantom(name,z,y,x)
        assert mask.shape == (5,7,181) and mask.dtype==np.bool_
    rows = sparse.morphology()
    assert len(rows)==56 and all(r["supported_rows"]==121 for r in rows)
    centre = {r["phantom"]:r for r in rows if not r["angle_deg"] and not r["slab_nm"]}
    assert centre["flat"]["direct_center_width_nm"]==50
    assert centre["thickened"]["direct_center_width_nm"]==90
    assert centre["perforated"]["direct_center_runs"]==0
    assert centre["folded"]["direct_center_runs"]==centre["adjacent"]["direct_center_runs"]==2
    assert centre["adjacent"]["width_pairs"]==0 and centre["adjacent"]["width_mae_nm"] is None
    assert [r["resolved"] for r in sparse.separation()]==[8,16,24,28,28,28,28]


def test_receipt_matches_all_phases():
    data = json.loads((sparse.OUT/"sparse.json").read_bytes())
    for name, checksum in data["source_sha256_lf"].items():
        assert sparse.digest(sparse.ROOT/name)==checksum
    tables = data["apertures"]+data["lateral_shift_control"]
    assert len(tables)==12
    for record in tables:
        path = sparse.OUT/record["evidence"]
        assert sparse.digest(path)==record["sha256_lf"]
        with path.open() as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==record["phases"]==1000
        assert sum(row["false_bridge"]=="True" for row in rows)==record["sdf_false_bridges"]
        assert sum(row["occupancy_false_bridge"]=="True" for row in rows)==record["occupancy_false_bridges"]
        assert sum(row["missed_raster"]=="True" for row in rows)==record["missed_raster_count"]
        assert sum(row["missed_ray"]=="True" for row in rows)==record["missed_count"]
        np.testing.assert_allclose([float(row["sdf_missing"]) for row in rows],
                                   [float(row["sdf_missing"]) for row in rows[::-1]],atol=1e-8)
