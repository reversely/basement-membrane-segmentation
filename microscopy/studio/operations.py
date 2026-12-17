"""Review-only instrument. Public, released crops are the complete input scope."""
import base64
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d

from . import preloaded
from ..validation import bench, sparse, tem

DATA = Path(__file__).resolve().parents[2] / "web/presentation/data"
META = json.loads((DATA / "study.json").read_bytes())
TEM = {k: v for k, v in META["tem"].items() if k != "field"}
FACES = [str(i) for i in range(25, 32)]
STATIONS = len(META["traces"][0])
FIELDS = {**TEM, **{f: dict(field=f.zfill(4), pitch=7, crop=[2160, 0, 1024, 960]) for f in FACES}}
SOURCE = {key: hashlib.sha256((DATA / (key+".png")).read_bytes()).hexdigest()
          for key in [*FIELDS, *(k+"-prediction" for k in TEM), *(k+"-mask" for k in TEM)]}
SOURCE["metadata"] = hashlib.sha256((DATA / "study.json").read_bytes()).hexdigest()
VERSION = hashlib.sha256(b"".join(Path(f).read_bytes().replace(b"\r\n", b"\n")
                                 for f in (__file__, preloaded.__file__, bench.__file__,
                                           sparse.__file__, tem.__file__)) +
                         (preloaded.acquire.MODEL+preloaded.acquire.OPERATOR).encode()).hexdigest()


def choice(values):
    return dict(type="string", enum=list(values))


def number(low, high):
    return dict(type="integer", minimum=low, maximum=high)


def tool(title, description, **fields):
    return dict(title=title, description=description,
                input_schema=dict(type="object", properties=fields, required=list(fields),
                                  additionalProperties=False))


# New operators implement execute() below. Both callers use these exact constraints.
TOOLS = {
    "simulate_tem": tool("Simulate TEM", "Project a 70 nm slab through stained material. Compare direct vs "
                         "seven planes, or two spacing assumptions for NOMAD. Phase shifts the sampling grid "
                         "by a percentage of one step (0 for NOMAD). Diameter applies to perforated only.",
                         specimen=choice(["perforated", "NOMAD", *[s for s in sparse.SHAPES if s != "perforated"]]),
                         spacing=choice(["50","70"]), beam=choice(bench.BEAMS), tilt=number(-30,30),
                         diameter_nm=number(20,120), phase_pct=number(0,99)),
    "inspect": tool("Inspect image", "Open a stored raw crop. Return intensity range and calibration.",
                    view=choice(FIELDS)),
    "infer": tool("Run inference", "Run native W on a square centred at crop x,y. Use an interior point. "
                  "TEM uses the excluded-group head. Serial uses exploratory majority transfer.",
                  view=choice(FIELDS), x=number(0,1023), y=number(0,959), size=number(64,256)),
    "overlap": tool("Compare masks", "Measure archived prediction against drawing in one TEM crop.",
                    view=choice(TEM)),
    "profile": tool("Sample profile", "Sample a 101-pixel horizontal intensity line at crop x,y. "
                    "Report apparent width only with opposing gradients.", view=choice(FIELDS),
                    x=number(50, 973), y=number(0, 959)),
    "track": tool("Follow trace", "Measure displacement at one corresponding contour station across faces.",
                  station=number(0, STATIONS-1)),
    "section": tool("Cut surface", "Cut the contour surface at a tilt in degrees around Y through 0028. "
                    "Compare with all faces. Step in nm is assumed. Drop one face or none.",
                    angle=number(-60, 60), step_nm=number(10, 200), omit=choice(["none", *FACES])),
    "revise": tool("Edit contour", "Move one serial station in crop pixels. Researcher only.",
                   view=choice(FACES), station=number(0, STATIONS-1), x=number(0, 1023), y=number(0, 959)),
    "finish": tool("Record finding", "End agent run with an evidence-based assessment and remaining uncertainty.",
                   verdict=choice(["Supported", "Contradicted", "Unresolved"])),
}
AGENT = {op: dict(name=op, description=spec["description"], input_schema=dict(
    spec["input_schema"], properties={**spec["input_schema"]["properties"],
                                      "reason": dict(type="string", description="Brief public purpose or finding.")},
    required=[*spec["input_schema"]["required"], "reason"]))
         for op, spec in TOOLS.items() if op != "revise"}


def validate(op, args):
    if not isinstance(op, str) or op not in TOOLS or type(args) is not dict:
        raise ValueError("Unknown operation")
    fields = TOOLS[op]["input_schema"]["properties"]
    if args.keys() != fields.keys():
        raise ValueError("Unexpected or missing parameters")
    for name, spec in fields.items():
        v = args[name]
        if spec["type"] == "string":
            if type(v) is not str or v not in spec["enum"]:
                raise ValueError("Unknown "+name)
        elif type(v) is not int or not spec["minimum"] <= v <= spec["maximum"]:
            raise ValueError("Out of range "+name)
    if op == "simulate_tem" and args["specimen"] == "NOMAD" and args["phase_pct"]:
        raise ValueError("NOMAD uses the recorded planes. Set phase to 0.")
    if op == "profile":
        w, h = FIELDS[args["view"]]["crop"][2:]
        if args["x"]+50 >= w or args["y"] >= h:
            raise ValueError("Profile extends outside this crop")


def png(name):
    if name not in SOURCE or name == "metadata":
        raise ValueError("Unknown image")
    data = (DATA / (name+".png")).read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE[name]:
        raise ValueError("Source changed. Restart and check version.")
    return data


def image(name):
    return Image.open(io.BytesIO(png(name))).convert("L")


def traces(edits):
    # Source export starts at 0031 and follows optical flow backwards.
    arr = np.array(META["traces"][::-1], float)
    for key, point in edits.items():
        face, station = key.split("/")
        arr[FACES.index(face), int(station)] = point
    return arr


def cut(arr, angle, step_nm, omit):
    # Piecewise linear loft in depth at each homologous station.
    z = (np.arange(7)-3)[:, None]*step_nm
    d = z - (arr[:, :, 0]-512)*7*math.tan(math.radians(angle))
    paths = [[] for _ in range(STATIONS)]
    for i in range(6):
        if omit in FACES[i:i+2]:
            continue
        for j in np.flatnonzero(d[i]*d[i+1] <= 0):
            denom = d[i, j]-d[i+1, j]
            if denom == 0:
                continue
            t = d[i, j]/denom
            xy = ((1-t)*arr[i, j]+t*arr[i+1, j]).round(3).tolist()
            if not paths[j] or paths[j][-1] != xy:
                paths[j].append(xy)
    return [p[0] if len(p) == 1 else None for p in paths]


def measure(line, pitch):
    gradients = np.diff(gaussian_filter1d(line.astype(float), max(.65, 8/pitch)))
    left = int(np.argmin(gradients[:50]))
    right = 50+int(np.argmax(gradients[50:]))
    width = (right-left)*pitch
    if min(-gradients[left], gradients[right]) < max(1.5, np.median(abs(gradients))*1.25) or not 15 <= width <= 200:
        return None, []
    return round(width, 2), [left+.5, right+.5]


def execute(op, args, edits):
    validate(op, args)
    if op == "simulate_tem":
        frames = tuple(image(f).tobytes() for f in FACES) if args["specimen"] == "NOMAD" else None
        return bench.simulate(**args, frames=frames)
    view = args.get("view")
    result = {}
    if view:
        info = FIELDS[view]
        result.update(view=view, field=info["field"], origin=info["crop"][:2], pitch_nm=info["pitch"])
    if op == "infer":
        observation = preloaded.Observation(np.asarray(image(view)), info["field"],
                                            tuple(info["crop"][:2]), info["pitch"])
        result.update(preloaded.infer(observation,args["x"],args["y"],args["size"]))
        return result
    if op == "inspect":
        low, high = image(view).getextrema()
        title = f'{info["field"]} · {info["pitch"]:.3f} nm/px · intensity {low}–{high}'
        result.update(minimum=low, maximum=high)
    elif op == "overlap":
        a, b = (np.asarray(image(view+s)) > 0 for s in ["-prediction", "-mask"])
        hit = int((a & b).sum())
        selected, marked = int(a.sum()), int(b.sum())
        dice = 2*hit/(selected+marked) if selected+marked else None
        title = f'{info["field"]} · {dice:.1%} crop Dice · {hit:,} shared pixels' if dice is not None else "Empty masks"
        result.update(predicted=selected, marked=marked, shared=hit, dice=dice,
                      precision=hit/selected if selected else None, recall=hit/marked if marked else None)
    elif op == "profile":
        x, y = args["x"], args["y"]
        line = np.asarray(image(view))[y, x-50:x+51]
        pitch = info["pitch"]
        width, edges = measure(line, pitch)
        title = f'{width} nm apparent width' if width else "No supported edge pair"
        result.update(width_nm=width, edges=edges, values=line.tolist(),
                      native_center=[info["crop"][0]+x, info["crop"][1]+y])
    elif op == "track":
        points = traces(edits)[:, args["station"]]
        distances = np.linalg.norm(np.diff(points, axis=0), axis=1)*7
        title = f'Peak lateral shift {distances.max():.1f} nm · {FACES[distances.argmax()].zfill(4)} → {FACES[distances.argmax()+1].zfill(4)}'
        result.update(view="28", points=points.tolist(), displacement_nm=distances.round(2).tolist())
    elif op == "section":
        arr = traces(edits)
        path = cut(arr, **args)
        control = cut(arr, **dict(args, omit="none"))
        kept = sum(p is not None for p in path)
        total = sum(p is not None for p in control)
        title = f'{kept}/{STATIONS} unique intersections · {total} with all faces'
        result.update(view="28", path=path, control=control, count=kept, baseline=total,
                      assumed_step_nm=args["step_nm"])
    elif op == "revise":
        key = view+"/"+str(args["station"])
        point = [args["x"], args["y"]]
        old = traces(edits)[FACES.index(view), args["station"]].tolist()
        title = f'{view.zfill(4)} · station {args["station"]} moved {math.dist(old, point)*7:.1f} nm'
        result.update(key=key, point=point, previous=old)
    else:
        title = args["verdict"]
    return dict(summary=title, **result)


def preview(view, edits, overlay=None):
    frame = image(view).convert("RGB")
    if view in FACES:
        ImageDraw.Draw(frame).line([tuple(p) for p in traces(edits)[FACES.index(view)]], "#55ebce", 5)
    if overlay and "mask_runs" in overlay and overlay["view"] == view:
        left, top = overlay["crop_xy"]
        size = overlay["width_px"]
        draw = ImageDraw.Draw(frame,"RGBA")
        for j, row in enumerate(overlay["mask_runs"]):
            for a,b in zip(row[::2], row[1::2], strict=True):
                draw.line([(left+a,top+j),(left+b-1,top+j)], (173,104,255,190))
        draw.rectangle((left,top,left+size-1,top+size-1), outline="#f9cd5b", width=3)
    frame.thumbnail((480, 480))
    stream = io.BytesIO()
    frame.save(stream, format="PNG")
    return base64.b64encode(stream.getvalue()).decode()


def local(plan, events, edits):
    """A small, auditable baseline. Select the next measurement from recorded evidence."""
    actions = [e for e in events if e["kind"] == "operation" and e["actor"] == "local"]
    done = Counter(e["op"] for e in actions)
    view = plan["view"]
    first = next((e for e in events if e.get("op") == "simulate_tem" and e["kind"] == "operation"), None)
    if first and (not actions or actions[0]["op"] == "simulate_tem"):
        base = dict(first["args"], beam="helical")
        if not actions:
            return "simulate_tem", dict(base, spacing="50"), "Measure transmission with the 50 nm assumption."
        if len(actions) == 1:
            return "simulate_tem", dict(base, spacing="70"), "Change only the assumed spacing."
        worst = max(actions[:2], key=lambda e: e["result"]["mae"])
        if len(actions) == 2:
            return "simulate_tem", dict(worst["args"], beam="straight"), "Remove beam curvature at the larger discrepancy."
        delta = actions[2]["result"]["mae"]-worst["result"]["mae"]
        return "finish", dict(verdict="Unresolved"), (
            f"Mean absolute transmission differences at 50 and 70 nm were {actions[0]['result']['mae']:.3%} "
            f"and {actions[1]['result']['mae']:.3%}. Straight rays changed the larger result by "
            f"{delta*100:+.3f} percentage points. Stain calibration and paired TEM are unavailable.")
    if not actions:
        return "inspect", {"view": view}, "Check the source and its calibration."
    if not done["infer"]:
        x,y = (500,380) if view in TEM else (512,480)
        return "infer", dict(view=view,x=x,y=y,size=192), "Compute a fresh W mask on the central native region."
    if view in TEM and not done["overlap"]:
        return "overlap", {"view": view}, "Locate disagreement between the released mask and drawing."
    if not done["profile"]:
        if view in TEM:
            mismatch = np.asarray(image(view+"-prediction")) != np.asarray(image(view+"-mask"))
            ys, xs = np.where(mismatch[:, 50:-50])
            i = len(xs)//2
            x, y = (int(xs[i])+50, int(ys[i])) if len(xs) else (500, 380)
        else:
            x, y = map(round, traces(edits)[FACES.index(view), STATIONS//2])
        return "profile", dict(view=view, x=max(50, min(x, FIELDS[view]["crop"][2]-51)), y=y), "Check opposing gradients at a candidate site."
    last = actions[-1]["result"]
    if not done["track"]:
        why = "The edge pair was unresolved." if last.get("width_nm") is None else "A single profile cannot establish continuity."
        return "track", {"station": STATIONS//2}, why+" Check an independent serial trace."
    if not done["section"]:
        angle = 10 if max(last["displacement_nm"]) > 70 else 20
        return "section", dict(angle=angle, step_nm=70, omit="none"), "Use a shallower tilt for large inter-face shifts (>70 nm)."
    if done["section"] == 1:
        return "section", dict(actions[-1]["args"], omit="28"), "Test sensitivity to the middle contour while holding the plane fixed."
    loss = last["baseline"]-last["count"]
    return "finish", dict(verdict="Unresolved"), f"Removing 0028 changed coverage by {loss} stations. The two acquisitions are unpaired."
