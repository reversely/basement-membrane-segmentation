"""Spike: one autonomous 2D -> 3D -> 2D loop over existing pipeline outputs.

TEM side: held-out overlap01 score maps from the existing segmentation pipeline (each field
predicted by a model whose training excluded its region) on the nine marked fields.
SBF-SEM side: the seven released serial crops S25-S31 with their drawing-seeded traces
(station identity across faces comes from optical-flow tracking of the 0031 drawing).

Fixed policy, closed vocabularies, bounded steps. No fitting, no LLM. Exploratory only.
Run with the microscopy environment:
  microscopy/.venv/Scripts/python -I spikes/loop2d3d/spike.py <repo> <port-repo>
"""
import base64
import hashlib
import html
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REPO, PORT = Path(sys.argv[1]), Path(sys.argv[2])
OUT = Path(__file__).with_name("out")
sys.path.insert(0, str(REPO / "src"))
from nomad_harness.data import study_field  # noqa: E402
from nomad_harness.geometry import chains, thin  # noqa: E402
from nomad_harness.grid_inference import verified_score  # noqa: E402

# ---- closed vocabularies and bounds (visible in the case file and UI) ----
CLASSES = ("single", "double", "wide", "faint")
AMBIGUOUS = ("double", "wide", "faint")
OUTCOMES = ("persists", "splits", "broadens", "narrows", "fades")
ACTIONS = {
    "persists": "trace_continuous",
    "splits": "separate_bands",
    "broadens": "keep_course_flag_width",
    "narrows": "keep_course_flag_width",
    "fades": "end_out_of_plane",
}
PARAMS = dict(half_nm=250, step_nm=2, site_spacing_nm=300, min_chain_nm=1000, center_nm=60,
              second_within_nm=150, second_min_sep_nm=25, second_ratio=0.4, faint_contrast=0.5,
              wide_fwhm_nm=80, broaden_ratio=1.4, narrow_ratio=0.7, smooth_nm=6, k_counterparts=3,
              min_station_gap=12, strip_half_nm=150, max_loops=3, plane_step_nm=70)
FACES = ["25", "26", "27", "28", "29", "30", "31"]
REF_FACE = 3  # S28, middle of the stack: three planes either side


# ---- ledger: ordered events, stage machine, budget ----
class Case:
    ORDER = ("observe", "triage", "handoff", "step", "verdict", "apply")

    def __init__(self, cls, budget):
        self.cls, self.events, self.stage, self.budget, self.used = cls, [], None, budget, {}

    def log(self, stage, op, args, result):
        if self.stage is not None and self.ORDER.index(stage) < self.ORDER.index(self.stage):
            raise ValueError(f"illegal transition {self.stage} -> {stage}")
        self.stage = stage
        self.used[op] = self.used.get(op, 0) + 1
        if self.used[op] > self.budget.get(op, 10**9):
            raise ValueError(f"budget exceeded for {op}")
        body = json.dumps(dict(stage=stage, op=op, args=args, result=result), sort_keys=True, default=float)
        prev = self.events[-1]["hash"] if self.events else ""
        e = dict(seq=len(self.events), stage=stage, op=op, args=args, result=result,
                 hash=hashlib.sha256((prev + body).encode()).hexdigest()[:16])
        self.events.append(e)
        return e["seq"]


# ---- shared operator: native profile across the membrane ----
def profile(img, y, x, ny, nx, pitch):
    s = np.arange(-PARAMS["half_nm"], PARAMS["half_nm"] + 1e-9, PARAMS["step_nm"])
    return s, ndi.map_coordinates(img, [y + ny * s / pitch, x + nx * s / pitch], order=1, mode="nearest")


def prominences(p):
    out = []
    for i in range(1, len(p) - 1):
        if p[i] >= p[i - 1] and p[i] > p[i + 1]:
            left = p[:i][::-1]; right = p[i + 1:]
            lb = left[: np.argmax(left > p[i])] if (left > p[i]).any() else left
            rb = right[: np.argmax(right > p[i])] if (right > p[i]).any() else right
            out.append((i, p[i] - max(lb.min(), rb.min())))
    return out


def describe(s, raw, img_std):
    """Closed-vocabulary appearance class from one normal profile. Dark membrane -> positive peaks."""
    sig = PARAMS["smooth_nm"] / PARAMS["step_nm"]
    bg = np.median(raw[np.abs(s) > 150])
    p = ndi.gaussian_filter1d(bg - raw, sig)
    peaks = prominences(p)
    central = [(i, pr) for i, pr in peaks if abs(s[i]) <= PARAMS["center_nm"]]
    if not central:
        return dict(cls="faint", contrast=0.0, fwhm_nm=None, peaks=0, sep_nm=None, center_nm=None)
    i0, pr0 = max(central, key=lambda t: t[1])
    contrast = float(pr0 / img_std)
    half = p[i0] - pr0 / 2
    l = i0
    while l > 0 and p[l] > half: l -= 1
    r = i0
    while r < len(p) - 1 and p[r] > half: r += 1
    fwhm = float(s[r] - s[l])
    second = [(i, pr) for i, pr in peaks if i != i0 and PARAMS["second_min_sep_nm"] <= abs(s[i] - s[i0])
              <= PARAMS["second_within_nm"] and pr >= PARAMS["second_ratio"] * pr0]
    if contrast < PARAMS["faint_contrast"]:
        cls = "faint"
    elif second:
        cls = "double"
    elif fwhm > PARAMS["wide_fwhm_nm"]:
        cls = "wide"
    else:
        cls = "single"
    sep = float(abs(s[max(second, key=lambda t: t[1])[0]] - s[i0])) if second else None
    return dict(cls=cls, contrast=round(contrast, 3), fwhm_nm=round(fwhm, 1), peaks=1 + bool(second),
                sep_nm=sep, center_nm=float(s[i0]), band=[float(s[l]), float(s[r])],
                band2=None if not second else _band(p, s, max(second, key=lambda t: t[1])))


def _band(p, s, peak):
    i, pr = peak
    half = p[i] - pr / 2
    l = i
    while l > 0 and p[l] > half: l -= 1
    r = i
    while r < len(p) - 1 and p[r] > half: r += 1
    return [float(s[l]), float(s[r])]


# ---- 2D observe: sites along the pipeline's skeleton ----
def tem_sites(field, img, mask, pitch):
    sk = thin(mask)
    sites, std = [], float(img.std())
    sm = ndi.gaussian_filter(img.astype(float), 2.0 / pitch)
    for ch in chains(sk):
        seg = np.cumsum(np.r_[0, np.hypot(*np.diff(ch, axis=0).T)]) * pitch
        if seg[-1] < PARAMS["min_chain_nm"]:
            continue
        for d in np.arange(PARAMS["site_spacing_nm"] / 2, seg[-1], PARAMS["site_spacing_nm"]):
            i = int(np.searchsorted(seg, d)); i = min(i, len(ch) - 1)
            a, b = max(0, i - 6), min(len(ch), i + 7)
            v = ch[b - 1] - ch[a]; n = np.hypot(*v)
            if n == 0:
                continue
            ty, tx = v / n
            y, x = ch[i]
            s, raw = profile(sm, y, x, tx, -ty, pitch)
            desc = describe(s, raw, std)
            sites.append(dict(field=field, y=float(y), x=float(x), ny=float(tx), nx=float(-ty), pitch=pitch, **desc))
    return sites


# ---- 3D side: descriptors at every station on every serial face ----
def serial():
    st = json.loads((PORT / "data/study.json").read_text())
    traces = np.array(st["traces"][::-1], float)  # faces S25..S31, stations x,y
    imgs = [np.asarray(Image.open(PORT / "data" / (f + ".png")).convert("L"), float) for f in FACES]
    out = []
    for k, (img, tr) in enumerate(zip(imgs, traces)):
        sm, std, row = ndi.gaussian_filter(img, 2.0 / 7), float(img.std()), []
        for i in range(len(tr)):
            a, b = max(0, i - 3), min(len(tr), i + 4)
            v = tr[b - 1] - tr[a]; n = np.hypot(*v)
            tx, ty = v / n
            s, raw = profile(sm, tr[i, 1], tr[i, 0], tx, -ty, 7.0)
            row.append(dict(x=float(tr[i, 0]), y=float(tr[i, 1]), ny=float(tx), nx=float(-ty), raw=raw, **describe(s, raw, std)))
        out.append(row)
    return imgs, traces, out


def outcome(ref, d):
    if d["cls"] == "faint" and ref["cls"] != "faint":
        return "fades"
    if d["peaks"] > ref["peaks"]:
        return "splits"
    if ref["fwhm_nm"] and d["fwhm_nm"]:
        if d["fwhm_nm"] > PARAMS["broaden_ratio"] * ref["fwhm_nm"]:
            return "broadens"
        if d["fwhm_nm"] < PARAMS["narrow_ratio"] * ref["fwhm_nm"]:
            return "narrows"
    return "persists"


def vec(d):
    return np.array([d["contrast"], (d["fwhm_nm"] or 0) / 50, (d["sep_nm"] or 0) / 50])


# ---- back to 2D: rule as a local mask transform, scored against the drawing ----
def strip(site):
    """Pixels of the site's strip, with their normal coordinate in nm."""
    p, h = site["pitch"], PARAMS["strip_half_nm"]
    ty, tx = -site["nx"], site["ny"]
    t = np.arange(-h, h + 1e-9, p * 0.5); s = np.arange(-PARAMS["half_nm"], PARAMS["half_nm"] + 1e-9, p * 0.5)
    T, S = np.meshgrid(t, s)
    yy = np.round(site["y"] + (ty * T + site["ny"] * S) / p).astype(int)
    xx = np.round(site["x"] + (tx * T + site["nx"] * S) / p).astype(int)
    ok = (yy >= 0) & (yy < 2048) & (xx >= 0) & (xx < 2048)
    return yy[ok], xx[ok], S[ok]


def band_mask(site, two):
    yy, xx, S = strip(site)
    keep = (S >= site["band"][0]) & (S <= site["band"][1])
    if two and site.get("band2"):
        keep |= (S >= site["band2"][0]) & (S <= site["band2"][1])
    return yy, xx, keep


def local_scores(sites, pred, truth, action):
    tally = {k: [0, 0, 0] for k in ("pipeline", "control_one_band", "rule")}
    for st in sites:
        yy, xx, _ = strip(st)
        uniq = np.unique(yy * 2048 + xx)
        yy_u, xx_u = uniq // 2048, uniq % 2048
        t = truth[st["field"]][yy_u, xx_u]
        cands = {"pipeline": pred[st["field"]][yy_u, xx_u]}
        for name, two in (("control_one_band", False), ("rule", action == "separate_bands")):
            if action in ("separate_bands", "trace_continuous"):
                by, bx, keep = band_mask(st, two)
                m = np.zeros(2048 * 2048, bool); m[(by * 2048 + bx)[keep]] = True
                cands[name] = m[uniq]
            else:  # measurement-only or end-of-trace rules leave the pipeline mask unchanged
                cands[name] = cands["pipeline"]
        for k, c in cands.items():
            tally[k][0] += int((c & t).sum()); tally[k][1] += int(c.sum()); tally[k][2] += int(t.sum())
    return {k: round(2 * a / max(b + c, 1), 4) for k, (a, b, c) in tally.items()}


# ---- rendering ----
def png(arr):
    b = io.BytesIO(); Image.fromarray(arr).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def crop_with_marker(img, y, x, ny, nx, half_px, scale=1, bands=None, pitch=None, color=(255, 80, 0)):
    y0, x0 = int(round(y)) - half_px, int(round(x)) - half_px
    pad = np.pad(img, half_px, mode="edge")
    c = pad[y0 + half_px:y0 + 3 * half_px, x0 + half_px:x0 + 3 * half_px].astype(np.uint8)
    im = Image.fromarray(c).convert("RGB").resize((2 * half_px * scale,) * 2, Image.NEAREST)
    d = ImageDraw.Draw(im); cy = cx = half_px * scale
    L = half_px * scale * 0.9
    d.line([(cx - nx * L, cy - ny * L), (cx + nx * L, cy + ny * L)], fill=(0, 170, 255), width=1)
    for b in (bands or []):
        if b and pitch:
            for v in b:
                px = v / pitch * scale
                d.ellipse([cx + nx * px - 2, cy + ny * px - 2, cx + nx * px + 2, cy + ny * px + 2], fill=color)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], outline=color)
    return np.asarray(im)


def spark(raw, w=220, h=48, color="#333"):
    s = np.arange(len(raw)); v = (raw - raw.min()) / max(np.ptp(raw), 1e-9)
    pts = " ".join(f"{w * i / (len(raw) - 1):.1f},{h - 4 - (h - 8) * (1 - y):.1f}" for i, y in zip(s, v))
    return (f'<svg width="{w}" height="{h}" class="spark"><line x1="{w/2}" y1="0" x2="{w/2}" y2="{h}" '
            f'stroke="#bbb" stroke-dasharray="2"/><polyline fill="none" stroke="{color}" stroke-width="1.3" points="{pts}"/></svg>')


def main():
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    rep = json.loads((REPO / "artifacts/reports/overlap01/comparison.json").read_text())
    images, preds, truths, sites = {}, {}, {}, []
    for fold, r in rep["outputs"].items():
        for f in r["fields"]:
            img, truth, pitch = study_field(f, REPO / ".nomad/inputs/nomad")
            pred = verified_score(REPO / ".nomad/overlap01", f, r["fields"][f]) >= r["threshold"]
            images[f], preds[f], truths[f] = img, pred, truth
            sites += tem_sites(f, img.astype(float), pred, pitch)
    simgs, traces, sdesc = serial()
    tem_counts = {c: sum(s["cls"] == c for s in sites) for c in CLASSES}
    sbf_counts = {c: sum(d["cls"] == c for d in sdesc[REF_FACE]) for c in CLASSES}

    cases = []
    queue = sorted([c for c in AMBIGUOUS if tem_counts[c] >= 5], key=lambda c: -tem_counts[c])[:PARAMS["max_loops"]]
    for cls in queue:
        case = Case(cls, budget={"step_plane": PARAMS["k_counterparts"] * len(FACES), "find_counterparts": 1})
        members = [s for s in sites if s["cls"] == cls]
        e_obs = case.log("observe", "catalogue_tem", dict(fields=sorted(images), cls=cls),
                         dict(sites=len(sites), of_class=len(members), counts=tem_counts))
        med = np.median([vec(s) for s in members], axis=0)
        ex = min(members, key=lambda s: np.linalg.norm(vec(s) - med))
        e_tri = case.log("triage", "choose_exemplar", dict(rule="median descriptor of class"),
                         dict(field=ex["field"], y=ex["y"], x=ex["x"], fwhm_nm=ex["fwhm_nm"], contrast=ex["contrast"]))
        ref = sdesc[REF_FACE]
        cand = sorted([i for i, d in enumerate(ref) if d["cls"] == cls], key=lambda i: np.linalg.norm(vec(ref[i]) - vec(ex)))
        chosen = []
        for i in cand:
            if all(abs(i - j) >= PARAMS["min_station_gap"] for j in chosen):
                chosen.append(i)
            if len(chosen) == PARAMS["k_counterparts"]:
                break
        e_hand = case.log("handoff", "find_counterparts", dict(face="S" + FACES[REF_FACE], cls=cls, k=PARAMS["k_counterparts"]),
                          dict(stations=chosen, eligible=len(cand)))
        steps = []
        for i in chosen:
            per = []
            for k in range(len(FACES)):
                d = sdesc[k][i]
                oc = "reference" if k == REF_FACE else outcome(ref[i], d)
                dx = np.hypot(traces[k][i, 0] - traces[REF_FACE][i, 0], traces[k][i, 1] - traces[REF_FACE][i, 1]) * 7.0
                seq = case.log("step", "step_plane", dict(station=i, face="S" + FACES[k]),
                               dict(cls=d["cls"], fwhm_nm=d["fwhm_nm"], outcome=oc, lateral_nm=round(dx, 1)))
                per.append(dict(face=FACES[k], outcome=oc, seq=seq, **{kk: d[kk] for kk in ("cls", "fwhm_nm", "contrast")}))
            shifts = [np.hypot(*(traces[k + 1][i] - traces[k][i])) * 7.0 for k in range(len(FACES) - 1)]
            incl = float(np.degrees(np.arctan(np.median(shifts) / PARAMS["plane_step_nm"])))
            steps.append(dict(station=i, faces=per, inclination_deg=round(incl, 1)))
        tallies = {o: sum(f["outcome"] == o for st in steps for f in st["faces"]) for o in OUTCOMES}
        if not steps:
            verdict = dict(cls=cls, outcome="unresolved", action="none", reason="No SBF-SEM station of this class on the reference face.")
        else:
            top = max(OUTCOMES, key=lambda o: tallies[o])
            incl = float(np.median([s["inclination_deg"] for s in steps]))
            verdict = dict(cls=cls, outcome=top, action=ACTIONS[top], inclination_deg=round(incl, 1),
                           support=f"{tallies[top]}/{sum(tallies.values())} plane steps",
                           reason=(f"Across {len(steps)} counterparts, '{top}' was the most frequent change through depth; "
                                   f"median inclination {incl:.0f} deg assuming {PARAMS['plane_step_nm']} nm planes."))
        assert len(verdict.get("reason", "")) <= 240 and verdict.get("action") in (*ACTIONS.values(), "none")
        e_ver = case.log("verdict", "record_verdict", dict(evidence=[e_obs, e_tri, e_hand] + [f["seq"] for s in steps for f in s["faces"]]), verdict)
        scores = local_scores(members, preds, truths, verdict["action"]) if steps else {}
        widths = [s["fwhm_nm"] for s in members if s["fwhm_nm"]]
        corr = None
        if steps and verdict["action"] == "keep_course_flag_width":
            c = np.cos(np.radians(verdict["inclination_deg"]))
            corr = dict(median_fwhm_nm=round(float(np.median(widths)), 1), corrected_median_nm=round(float(np.median(widths)) * c, 1))
        case.log("apply", "apply_rule", dict(action=verdict["action"], sites=len(members)), dict(local_dice=scores, width=corr))
        cases.append(dict(cls=cls, exemplar=ex, chosen=chosen, steps=steps, verdict=verdict, scores=scores, width=corr,
                          members=members, events=case.events, used=case.used, budget=case.budget))

    elapsed = time.time() - t0
    summary = dict(params=PARAMS, tem_counts=tem_counts, sbf_counts_ref=sbf_counts, elapsed_s=round(elapsed, 1),
                   cases=[{k: v for k, v in c.items() if k not in ("members", "exemplar")} | dict(exemplar={k: c["exemplar"][k] for k in ("field", "y", "x", "cls", "fwhm_nm", "contrast")}) for c in cases])
    (OUT / "case.json").write_text(json.dumps(summary, indent=1, default=float))
    render(cases, images, preds, simgs, sdesc, traces, tem_counts, sbf_counts, elapsed)
    print(json.dumps(dict(tem_counts=tem_counts, sbf_counts=sbf_counts, elapsed=round(elapsed, 1),
                          verdicts=[c["verdict"] for c in cases], scores=[c["scores"] for c in cases],
                          width=[c["width"] for c in cases]), indent=1, default=float))


def render(cases, images, preds, simgs, sdesc, traces, tem_counts, sbf_counts, elapsed):
    H = []
    for c in cases:
        ex, v = c["exemplar"], c["verdict"]
        img = images[ex["field"]].astype(float)
        hp = int(400 / ex["pitch"])
        tem_crop = crop_with_marker(img, ex["y"], ex["x"], ex["ny"], ex["nx"], hp, scale=max(1, 160 // hp),
                                    bands=[ex.get("band"), ex.get("band2")], pitch=ex["pitch"])
        s, raw = profile(ndi.gaussian_filter(img, 2.0 / ex["pitch"]), ex["y"], ex["x"], ex["ny"], ex["nx"], ex["pitch"])
        left = (f'<h3>① 2D · Observe</h3><div class="meta">{ex["field"]} · {ex["pitch"]:.2f} nm/px · held-out pipeline mask</div>'
                f'<img class="crop" src="{png(tem_crop)}"><div>{spark(raw)}</div>'
                f'<div class="chip c-{c["cls"]}">{c["cls"]}</div> <span class="meta">FWHM {ex["fwhm_nm"]} nm · contrast {ex["contrast"]}</span>'
                f'<div class="meta">{len(c["members"])} TEM sites share this class</div>')
        mid = [f'<h3>② 3D · Step through S25→S31</h3><div class="meta">{len(c["chosen"])} counterparts on S28 with the same class · drawing-seeded traces</div>']
        for st in c["steps"]:
            i = st["station"]
            film = []
            for k, f in enumerate(st["faces"]):
                d = sdesc[k][i]
                cr = crop_with_marker(simgs[k], d["y"], d["x"], d["ny"], d["nx"], 28, scale=2, bands=[d.get("band")], pitch=7.0)
                film.append(f'<figure><img src="{png(cr)}"><figcaption>S{f["face"]}<br><b class="o-{f["outcome"]}">{f["outcome"]}</b><br>{f["fwhm_nm"] or "–"} nm</figcaption></figure>')
            resl = np.stack([ndi.zoom(sdesc[k][i]["raw"], 1) for k in range(len(FACES))])
            resl = (255 * (resl - resl.min()) / max(np.ptp(resl), 1)).astype(np.uint8)
            resl = np.asarray(Image.fromarray(resl).resize((resl.shape[1], 7 * 10), Image.NEAREST))
            mid.append(f'<div class="station">Station {i} · inclination ≈ {st["inclination_deg"]}°<div class="film">{"".join(film)}</div>'
                       f'<div class="meta">Normal profile per plane (rows S25→S31, ±250 nm):</div><img class="resl" src="{png(resl)}"></div>')
        rows = "".join(f"<tr><td>{k}</td><td>{100*val:.2f}%</td></tr>" for k, val in c["scores"].items())
        thumbs = []
        for m in c["members"][:12]:
            mi = images[m["field"]].astype(float); hpm = int(250 / m["pitch"])
            thumbs.append(f'<img class="thumb" title="{m["field"]}" src="{png(crop_with_marker(mi, m["y"], m["x"], m["ny"], m["nx"], hpm, scale=max(1, 64 // hpm), bands=[m.get("band"), m.get("band2")], pitch=m["pitch"]))}">')
        width = (f'<div class="meta">Width: median {c["width"]["median_fwhm_nm"]} nm → {c["width"]["corrected_median_nm"]} nm after inclination</div>'
                 if c["width"] else "")
        right = (f'<h3>③ 2D · Apply</h3><div class="verdict"><b>{v["cls"]}</b> → <b>{v["outcome"]}</b> → <code>{v["action"]}</code>'
                 f'<div>{html.escape(v.get("reason", ""))}</div><div class="meta">support {v.get("support", "–")} · evidence events {len(c["events"]) - 2}</div></div>'
                 f'<div class="meta">Applied to {len(c["members"])} TEM sites of class “{c["cls"]}” (first 12):</div><div>{"".join(thumbs)}</div>'
                 f'<div class="meta">Local Dice vs drawing inside site strips</div><table>{rows}</table>{width}'
                 f'<details><summary>Case file · {len(c["events"])} events · steps {c["used"].get("step_plane", 0)}/{c["budget"]["step_plane"]}</summary>'
                 f'<pre>{html.escape(json.dumps([{k: e[k] for k in ("seq", "stage", "op", "hash")} for e in c["events"]][:12], indent=0))}…</pre></details>')
        H.append(f'<section class="loop"><div class="pane">{left}</div><div class="pane wide">{"".join(mid)}</div><div class="pane">{right}</div></section>')
    board_rows = "".join(
        f'<tr><td><span class="chip c-{c}">{c}</span></td><td>{tem_counts[c]}</td><td>{sbf_counts[c]}</td>' +
        "".join(f"<td>{next((sum(f['outcome']==o for st in cs['steps'] for f in st['faces']) for cs in cases if cs['cls']==c), '')}</td>" for o in OUTCOMES) + "</tr>"
        for c in CLASSES)
    page = f"""<!doctype html><meta charset="utf-8"><title>2D→3D→2D spike</title><style>
body{{font:13px system-ui,sans-serif;margin:16px;color:#222;background:#fafafa}} h1{{font-size:18px;margin:0 0 4px}} h3{{margin:0 0 6px;font-size:14px}}
.loop{{display:grid;grid-template-columns:260px 1fr 300px;gap:10px;margin:12px 0;background:#fff;border:1px solid #ddd;border-radius:6px;padding:10px}}
.pane{{min-width:0}} .meta{{color:#666;font-size:12px;margin:3px 0}} .crop{{width:240px;image-rendering:pixelated;border:1px solid #ccc}}
.film{{display:flex;gap:4px}} figure{{margin:0;text-align:center;font-size:11px}} figure img{{width:84px;image-rendering:pixelated;border:1px solid #ccc}}
.resl{{width:100%;max-width:600px;height:70px;image-rendering:pixelated;border:1px solid #ccc}} .station{{margin:6px 0 10px}}
.chip{{display:inline-block;padding:1px 7px;border-radius:9px;background:#eee;font-weight:600}} .c-double{{background:#fde2c8}} .c-wide{{background:#d8e8fb}} .c-faint{{background:#e9e1f7}} .c-single{{background:#dff2dd}}
.o-persists{{color:#2a7}} .o-splits{{color:#c60}} .o-broadens{{color:#16c}} .o-narrows{{color:#16c}} .o-fades{{color:#a3c}} .o-reference{{color:#000}}
.verdict{{background:#f3f6ff;border:1px solid #cdd8f5;padding:6px;border-radius:5px;margin-bottom:6px}} .thumb{{width:64px;margin:1px;image-rendering:pixelated;border:1px solid #ccc}}
table{{border-collapse:collapse;margin:4px 0}} td,th{{border:1px solid #ddd;padding:2px 6px}} pre{{font-size:10px;max-height:160px;overflow:auto}}
</style><h1>2D → 3D → 2D · autonomous loop spike</h1>
<div class="meta">Existing pipeline: held-out overlap01 masks on 9 marked TEM fields · SBF-SEM S25–S31 released crops with drawing-seeded traces · fixed policy, no fitting, no LLM · {elapsed:.0f} s</div>
<h3 style="margin-top:12px">Class board</h3><table><tr><th>class</th><th>TEM sites</th><th>S28 stations</th>{"".join(f"<th>{o}</th>" for o in OUTCOMES)}</tr>{board_rows}</table>
{"".join(H)}"""
    (OUT / "report.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
