"""Known anatomy -> sparse serial masks -> virtual sections, with independent controls.

Run in the microscopy environment with python -m microscopy.validation.sparse.
No acquisition or annotation is read. Axes are z,y,x, distances in nm.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
from scipy.ndimage import label

from microscopy import virtual_section as vs


SHAPES = ("flat", "inclined", "curved", "folded", "perforated", "thickened", "adjacent")
DESCRIPTION = {
    "flat": "50 nm sheet normal to x",
    "inclined": "50 nm sheet with normal rotated 30° in x,z",
    "curved": "50 nm circular wall of 350 nm midline radius in x,z",
    "folded": "Continuous 50 nm U-shaped wall in x,y, bend radius 65 nm, x drift 0.35 z",
    "perforated": "50 nm wall pierced along x by an 80 nm circular aperture",
    "thickened": "Width 50 + 40 exp(−(y/50)² − (z/40)²) nm",
    "adjacent": "Two 50 nm sheets separated by a 21 nm clear gap",
}
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/progress/validation"
PHASES = 1000
STEPS = (50, 70)
SLAB = 70


def phantom(name, z, y, x, diameter_nm=80, gap_nm=21):
    """Sample continuous membership at broadcast-compatible (z, y, x) in nm.

    For a 2 nm isotropic stack centred on the feature, use
    z,y,x = np.ogrid[-210:211:2, -140:141:2, -210:211:2].
    True denotes membrane. x is transverse to a flat course along y.
    z increases through the serial stack. This function supplies neither
    attenuation coefficients nor electron-optical parameters.
    """
    z, y, x = (np.asarray(a, dtype=float) for a in (z, y, x))
    if name == "flat":
        inside = abs(x) < 25
    elif name == "inclined":
        inside = abs(x*math.sqrt(3)/2-z*.5) < 25
    elif name == "curved":
        inside = abs(np.hypot(x-350, z)-350) < 25
    elif name == "folded":
        inside = abs(np.hypot(x-.35*z, np.maximum(0, y))-65) < 25
    elif name == "perforated":
        inside = (abs(x) < 25) & (np.hypot(y, z) >= diameter_nm/2)
    elif name == "thickened":
        inside = abs(x) < 25+20*np.exp(-(y/50)**2-(z/40)**2)
    elif name == "adjacent":
        inside = abs(abs(x)-(gap_nm+50)/2) < 25
    else:
        raise ValueError("Unknown phantom")
    return np.broadcast_to(inside, np.broadcast_shapes(z.shape, y.shape, x.shape))


def analytical():
    """Independently check projected support, separating it from 50% occupancy."""
    # Even number of 1 nm transverse samples puts true faces at half voxels.
    voxels = phantom("flat", np.arange(-500, 501, 100)[:,None,None],
                     np.arange(-1, 2)[None,:,None], np.arange(-499.5, 500)[None,None,:])
    pitch = (100, 1, 1)
    field = vs.reconstruct(voxels, pitch)
    resolution = .25
    records = []
    for angle in (0, 15, 30, 45, 60, 75):
        radians = math.radians(angle)
        thin = 50/math.cos(radians)
        for slab in [0, SLAB]:
            extent = thin+slab*abs(math.tan(radians))
            values, valid = vs.section(field, pitch, (500,1,499.5), angle, resolution,
                                       slab, shape=(1, 2001), step=resolution)
            if not valid.all():
                raise ValueError("Insufficient projection support")
            measured = int(np.count_nonzero(values > 0))*resolution
            # At most one output sample for each width, plus the two half-step
            # losses at the slab extremes in midpoint quadrature.
            tolerance = resolution*(1+(abs(math.tan(radians)) if slab else 0))
            records.append(dict(angle_deg=angle, slab_nm=slab, expected_nm=extent,
                                extent_nm=measured, error_nm=measured-extent,
                                majority_width_nm=float(vs.widths(values,resolution)[0]),
                                tolerance_nm=tolerance, passed=abs(measured-extent) <= tolerance+1e-9))
    return records


def phase_reference(diameter, step, phases=PHASES):
    """Exact central-ray integral of piecewise-linear binary missing fraction."""
    offsets = ((np.arange(phases)+.5)/phases-.5)*step
    z = step*np.arange(-3,4)-offsets[:,None]
    absent = abs(z) < diameter/2

    def integral(x):
        # Integral of max(0, 1 - |x|) from minus infinity to x.
        return np.where(x < 0, np.maximum(0,1+x)**2/2, 1-np.maximum(0,1-x)**2/2)

    weights = (integral((SLAB/2-z)/step)-integral((-SLAB/2-z)/step))*step/SLAB
    if not np.allclose(weights.sum(axis=1), 1):
        raise ValueError("Slab leaves the sample range")
    return offsets, ~absent.any(axis=1), np.clip((weights*absent).sum(axis=1),0,1)


def interval(values):
    return [float(np.min(values)), float(np.max(values))]


def overlap(direct, reconstructed):
    a, b = direct >= .5, reconstructed >= .5
    total = int(a.sum()+b.sum())
    return 2*int((a & b).sum())/total if total else None


def bridges(plane):
    """An 8-connected path crosses the projected aperture from top to bottom."""
    components, _ = label(plane >= .5, structure=np.ones((3,3)))
    return bool(set(components[0]) & set(components[-1]) - {0})


def occupancy_control(sampled, z, step, half_shift):
    """Separable trilinear interpolation of 0/1 masks on the same rays as section()."""
    if half_shift:
        v = sampled[:,1:-1,1:-1].astype(float)
        planes = (v[:,1:,1:]+v[:,1:,:-1]+v[:,:-1,1:]+v[:,:-1,:-1])/4
    else:
        planes = sampled[:,2:-2,2:-2].astype(float)
    w = ((np.arange(35)+.5)/35-.5)*SLAB
    weights = np.maximum(0,1-abs(w[:,None]-z[None,:])/step).mean(axis=0)
    # Keep exact ties foreground despite last-bit errors in matrix products.
    return np.round(np.tensordot(weights,planes,axes=(0,0)),12)


def aperture(diameter, step, half_shift=False, phases=PHASES):
    offsets, missed, linear = phase_reference(diameter, step, phases)
    # Centre the physical aperture in a 21×21 output raster. The input grid
    # either contains its centre or straddles both axes by half a pitch.
    n = 24 if half_shift else 25
    coords = (np.arange(n)-(n-1)/2)*7
    y, x = np.ogrid[-70:71:7, -70:71:7]
    missing = np.minimum(1, 2*np.sqrt(np.maximum(0,(diameter/2)**2-y*y))/SLAB)
    exact = (abs(x)<25)*(1-missing)
    if bridges(exact):
        raise ValueError("Aperture does not interrupt the direct majority mask")
    target = min(1,diameter/SLAB)
    space = (step, 7, 7)
    fields = {}
    rows = []
    for offset, miss, interp in zip(offsets, missed, linear, strict=True):
        z = step*np.arange(-3,4)-offset
        sampled = phantom("perforated", z[:,None,None], coords[None,:,None],
                          coords[None,None,:], diameter_nm=diameter)
        key = np.packbits(sampled).tobytes()
        if key not in fields:
            fields[key] = vs.reconstruct(sampled, space)
        proj, valid = vs.section(fields[key], space, (3*step+offset, -coords[0], -coords[0]),
                                 0, 7, SLAB, shape=exact.shape, step=2)
        if not valid.all():
            raise ValueError("Unsupported aperture comparison")
        control = occupancy_control(sampled,z,step,half_shift)
        rows.append(dict(offset_nm=float(offset), missed_ray=bool(miss),
                         missed_raster=not bool((~sampled.any(axis=2)).any()),
                         linear_missing=float(interp), sdf_missing=float(1-proj[10,10]),
                         false_bridge=bridges(proj), projected_dice=overlap(exact,proj),
                         occupancy_missing=float(1-control[10,10]),
                         occupancy_false_bridge=bridges(control), occupancy_dice=overlap(exact,control),
                         gap_rows=int((~(proj>=.5).any(axis=1)).sum())))
    sdf = np.array([r["sdf_missing"] for r in rows])
    occupancy = np.array([r["occupancy_missing"] for r in rows])
    summary = dict(diameter_nm=diameter, step_nm=step, phases=phases,
                   lateral_offset_xy_nm=[3.5,3.5] if half_shift else [0,0],
                   missed_count=int(missed.sum()), missed_raster_count=sum(r["missed_raster"] for r in rows),
                   continuous_phase_miss=max(0,1-diameter/step), true_missing=target,
                   linear_range=interval(linear), linear_mae=float(abs(linear-target).mean()),
                   occupancy_range=interval(occupancy), occupancy_mae=float(abs(occupancy-target).mean()),
                   occupancy_false_bridges=sum(r["occupancy_false_bridge"] for r in rows),
                   occupancy_mean_dice=float(np.mean([r["occupancy_dice"] for r in rows])),
                   sdf_range=interval(sdf), sdf_mae=float(abs(sdf-target).mean()),
                   true_gap_rows=int((~(exact>=.5).any(axis=1)).sum()),
                   sdf_false_bridges=sum(r["false_bridge"] for r in rows),
                   mean_projected_dice=float(np.mean([r["projected_dice"] for r in rows])))
    return summary, rows


def direct_projection(name, angle, slab, shape, pixel):
    """Evaluate a continuous phantom directly along finely sampled physical rays."""
    y, x = [(np.arange(n)-(n-1)/2)*pixel for n in shape]
    a = math.radians(angle)
    n = max(1, int(slab/.5))
    w = ((np.arange(n)+.5)/n-.5)*slab
    u = x[None,None,:]
    w = w[:,None,None]
    z = u*math.sin(a)+w*math.cos(a)
    xx = u*math.cos(a)-w*math.sin(a)
    return phantom(name,z,y[None,:,None],xx).mean(axis=0)


def runs(plane):
    mask = plane >= .5
    return np.sum(mask & ~np.pad(mask[:,:-1],((0,0),(1,0))),axis=1)


def morphology():
    """Matched output grids at a single centred phase, two poses, two thicknesses."""
    shape = (121,161)
    pixel = 2
    rows = []
    for name in SHAPES:
        for step in STEPS:
            z,y,x = np.ogrid[-3:4, -20:21, -29:30]
            sample = phantom(name,z*step,y*7,x*7)
            space = (step,7,7)
            field = vs.reconstruct(sample,space)
            for angle in (0,30):
                for h in (0,SLAB):
                    observed, valid = vs.section(field,space,(3*step,140,203),angle,
                                                 pixel,h,shape=shape,step=2)
                    expected = direct_projection(name,angle,h,shape,pixel)
                    if not valid.all():
                        raise ValueError("Unexpected missing support")
                    true_runs, test_runs = runs(expected), runs(observed)
                    a, b = vs.widths(expected,pixel), vs.widths(observed,pixel)
                    common = np.isfinite(a+b)
                    widths = abs(a-b)[common]
                    rows.append(dict(phantom=name,step_nm=step,angle_deg=angle,slab_nm=h,
                                     projected_dice=overlap(expected,observed),
                                     occupancy_mae=float(np.mean(abs(expected-observed))),
                                     supported_rows=int(valid.all(axis=1).sum()),
                                     width_pairs=int(common.sum()),
                                     width_mae_nm=float(widths.mean()) if widths.size else None,
                                     direct_center_runs=int(true_runs[60]),
                                     sdf_center_runs=int(test_runs[60]),
                                     direct_center_width_nm=float(a[60]) if np.isfinite(a[60]) else None,
                                     sdf_center_width_nm=float(b[60]) if np.isfinite(b[60]) else None,
                                     false_bridge_rows=int(((true_runs==0)&(test_runs>0)).sum()),
                                     false_gap_rows=int(((true_runs>0)&(test_runs==0)).sum()),
                                     merged_rows=int(((true_runs>1)&(test_runs==1)).sum()),
                                     differing_run_count_rows=int((true_runs!=test_runs).sum())))
    return rows


def separation():
    """Test clear space between sheets across 28 subpixel phases."""
    rows = []
    for gap in (2,4,6,7,10,14,21):
        count = 0
        for offset in ((np.arange(28)+.5)/28-.5)*7:
            z,y,x = np.ogrid[-3:4, -2:3, -20:21]
            sample = phantom("adjacent",z*70,y*7,x*7+offset,gap_nm=gap)
            spacing = (70,7,7)
            field = vs.reconstruct(sample,spacing)
            plane, valid = vs.section(field,spacing,(210,14,140-offset),0,1,shape=(1,201))
            if not valid.all():
                raise ValueError("Unsupported separated sheets")
            count += int(runs(plane)[0]==2)
        rows.append(dict(gap_nm=gap, phases=28, resolved=count))
    return rows


def digest(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n",b"\n")).hexdigest()


def run(output):
    """Write compact summary and every per-phase measurement to a dedicated folder."""
    import scipy
    folder = output/"sparse"
    folder.mkdir(parents=True,exist_ok=True)
    analytical_rows = analytical()
    primary, shifted = [], []
    for diameter in (40,80,120):
        for step in STEPS:
            for control, table in [(False,primary),(True,shifted)]:
                summary, rows = aperture(diameter,step,control)
                stream = io.StringIO()
                writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
                writer.writeheader()
                for row in rows:
                    writer.writerow({k:(round(v,9) if type(v) is float else v) for k,v in row.items()})
                name = f'phase-{diameter}-{step}-{"shifted" if control else "centered"}.csv'
                path = folder/name
                path.write_bytes(stream.getvalue().encode())
                summary.update(evidence="sparse/"+name,sha256_lf=digest(path))
                table.append(summary)
                print(diameter, step, control, summary["missed_raster_count"],summary["sdf_false_bridges"],flush=True)
    data = dict(status="completed",summary=(
        f'{sum(r["passed"] for r in analytical_rows)}/12 geometric extent checks passed. '
        f'For the 40 nm aperture, sparse reconstructions bridged the centre in '
        f'{primary[0]["sdf_false_bridges"]} and {primary[1]["sdf_false_bridges"]} of {PHASES} offsets '
        'under assumed 50 and 70 nm steps on the centred lateral grid.'),
        scope="Synthetic geometry only",versions={"numpy":np.__version__,"scipy":scipy.__version__},
        source_sha256_lf={"microscopy/virtual_section.py":digest(vs.__file__),
                          "microscopy/validation/sparse.py":digest(__file__)},
        structures=DESCRIPTION, analytical=analytical_rows, apertures=primary,
        lateral_shift_control=shifted, morphology=morphology(), separation=separation(),
        sampling=dict(serial_faces=7,lateral_nm=7,step_nm=list(STEPS),phases=PHASES,
                      slab_nm=SLAB,occupancy_threshold=.5,slab_sample_nm=2,
                      aperture_shape_yx=[21,21],aperture_pitch_nm=7,
                      morphology_shape_yx=[121,161],morphology_pitch_nm=2))
    (output/"sparse.json").write_text(json.dumps(data,allow_nan=False,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(data["summary"])
    return data


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=OUT)
    run(parser.parse_args().output)
