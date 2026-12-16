"""Fixture controller: durable fits, paired decisions, and an outer release barrier."""

import fcntl
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

import numpy as np

from .data import GROUPS, MARKED, fixture_field
from .ledger import Ledger, canonical, digest_bytes
from .metrics import binary_metrics, calibrate, paired_region_effect


def root_for(study_id: str):
    return Path(__file__).resolve().parents[2] / ".nomad" / study_id


def _receipt(ledger: Ledger, key: str):
    row = ledger.db.execute("SELECT receipt FROM jobs WHERE key=?", (key,)).fetchone()
    return json.loads(row[0]) if row and row[0] else None


def _scores(ledger: Ledger, row, root: Path):
    path = root / "objects" / (row["artifact_hash"] + ".npz")
    if not path.exists() or digest_bytes(path.read_bytes()) != row["artifact_hash"]:
        raise ValueError(f"Corrupt artifact for {row['key']}")
    with np.load(path, allow_pickle=False) as archive:
        return {field: archive[field].copy() for field in archive.files}


def _evaluate(ledger: Ledger, row, staged: Path, config: dict):
    with np.load(staged, allow_pickle=False) as archive:
        maps = {field: archive[field].copy() for field in archive.files}
    training = {f: maps[f] for f, entry in MARKED.items()
                if entry["group"] != row["fold"] and entry["group"] != row["search"]}
    # Outer jobs train on all four development groups.
    if row["phase"] == "outer":
        training = {f: maps[f] for f, entry in MARKED.items() if entry["group"] != row["search"]}
    shape = tuple(config["fixture_shape"])
    masks = {f: fixture_field(f, shape, config["seed"])[1] for f in maps}
    groups = {f: MARKED[f]["group"] for f in training}
    threshold = calibrate(training, {f: masks[f] for f in training}, groups)
    fields = {f: binary_metrics(maps[f] >= threshold, masks[f])
              for f in maps if MARKED[f]["group"] == row["fold"]}
    return {"threshold": threshold, "fields": fields, "train_fields": sorted(training),
            "fold": row["fold"], "method": row["method"], "seed_offset": row["seed_offset"]}


def _run_job(ledger: Ledger, row, root: Path, config: dict, log):
    token = uuid.uuid4().hex
    if not ledger.lease(row["key"], token):
        return
    train_groups = [g for g in GROUPS if g not in
                    ({row["search"]} if row["phase"] == "outer" else {row["search"], row["fold"]})]
    payload = {"profile": "fixture", "shape": config["fixture_shape"], "seed": config["seed"],
               "train_groups": train_groups, "validation_group": row["fold"],
               "method": row["method"], "seed_offset": row["seed_offset"]}
    attempt = root / "staging" / (token + ".npz")
    request = root / "staging" / (token + ".json")
    request.parent.mkdir(parents=True, exist_ok=True)
    request.write_text(canonical(payload))
    started = time.monotonic()
    try:
        process = subprocess.Popen([sys.executable, "-m", "nomad_harness.worker", str(request), str(attempt)],
                                   stdout=log, stderr=log)
        (root / "worker.pid").write_text(str(process.pid))
        code = process.wait(timeout=config["worker_timeout_seconds"])
        if code:
            raise RuntimeError(f"worker exited {code}")
        fresh = ledger.db.execute("SELECT * FROM jobs WHERE key=?", (row["key"],)).fetchone()
        receipt = _evaluate(ledger, fresh, attempt, config)
        receipt["seconds"] = time.monotonic() - started
        receipt["worker"] = json.loads(Path(str(attempt) + ".json").read_text())
        artifact_hash = digest_bytes(attempt.read_bytes())
        object_path = root / "objects" / (artifact_hash + ".npz")
        object_path.parent.mkdir(exist_ok=True)
        if not object_path.exists():
            os.replace(attempt, object_path)
        if not ledger.commit(row["key"], token, object_path, receipt):
            raise RuntimeError("stale lease rejected")
        print(f"committed {row['key']}", file=log, flush=True)
    except Exception as exc:
        ledger.fail(row["key"], token, str(exc), config["max_attempts_per_job"])
        print(f"failed {row['key']}: {exc}", file=log, flush=True)
    finally:
        (root / "worker.pid").unlink(missing_ok=True)
        request.unlink(missing_ok=True)
        attempt.unlink(missing_ok=True)
        Path(str(attempt) + ".json").unlink(missing_ok=True)


def _phase(ledger, phase, root, config, log):
    while True:
        state = ledger.state()["state"]
        if state == "stopping":
            ledger.set_state("stopped", "operator stop")
            return False
        if state == "pausing":
            ledger.set_state("paused", "operator pause")
            return False
        ledger.recover(config["worker_timeout_seconds"], config["max_attempts_per_job"])
        row = ledger.next_job(phase)
        if row is None:
            return True
        if sum(1 for item in ledger.rows() if item["state"] == "committed") >= config["max_successful_fits"]:
            ledger.set_state("blocked", "successful fit ceiling exhausted")
            return False
        if time.time() - ledger.db.execute("SELECT started FROM study").fetchone()[0] > config["max_wall_seconds"]:
            ledger.set_state("blocked", "wall time exhausted")
            return False
        _run_job(ledger, row, root, config, log)


def _effects(ledger, search, candidate, parent="W", phase="inner"):
    groups = [search] if phase == "outer" else [g for g in GROUPS if g != search]
    a, b, mapping = {}, {}, {}
    for fold in groups:
        ca = _receipt(ledger, f"{phase}/{search}/{fold}/{candidate}/0")
        pa = _receipt(ledger, f"{phase}/{search}/{fold}/{parent}/0")
        if not ca or not pa:
            return None
        a.update(ca["fields"])
        b.update(pa["fields"])
        mapping.update({f: fold for f in ca["fields"]})
    return paired_region_effect(a, b, mapping)


def _report(ledger, root, config):
    decisions = [dict(row) for row in ledger.decisions()]
    outer = {}
    if len(decisions) == 5:
        for search in GROUPS:
            selected = next(d["selected"] for d in decisions if d["search"] == search)
            outer[search] = _effects(ledger, search, selected, "W", "outer") if selected != "W" else {
                "mean": 0.0, "regions": {search: 0.0}}
    result = {"profile": "fixture", "synthetic": True, "state": ledger.state(),
              "jobs": ledger.counts(), "decisions": decisions,
              "fixed_benchmark_fits": sum(r["phase"] == "outer" and r["method"] in ("L", "W", "E", "W+E")
                                          and r["state"] == "committed" for r in ledger.rows()),
              "inner_benchmark_fits": sum(r["phase"] == "inner" and r["state"] == "committed"
                                          for r in ledger.rows()), "outer_effects": outer}
    (root / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True))
    lines = ["# NOMAD generated fixture report", "", "Synthetic images and fixture encoder substitute. No study result.",
             "", f"State: {result['state']['state']}", f"Reason: {result['state']['reason']}",
             f"Inner benchmark fits: {result['inner_benchmark_fits']}",
             f"Fixed outer benchmark fits: {result['fixed_benchmark_fits']}", "", "## Locked choices", ""]
    lines += [f"- {d['search']}: {d['selected']} ({d['reason']})" for d in decisions]
    lines += ["", "## Outer paired Dice", ""]
    lines += [f"- {s}: {v['mean'] if v else 'unavailable'}" for s, v in outer.items()]
    (root / "report.md").write_text("\n".join(lines) + "\n")


def replay_decisions(ledger: Ledger):
    """Rebuild fixture choice from stored numeric receipts, with no worker call."""
    result = []
    briefs = [json.loads(r[0]) for r in ledger.db.execute(
        "SELECT detail FROM events WHERE kind='adaptive_brief' ORDER BY seq")]
    for search in GROUPS:
        brief = next((b for b in briefs if b["search"] == search), None)
        if not brief:
            continue
        change = brief["method"]
        candidate, parent, mapping = {}, {}, {}
        for fold in GROUPS:
            if fold == search:
                continue
            ca = _receipt(ledger, f"adaptive/{search}/{fold}/{change}/0")
            pa = _receipt(ledger, f"inner/{search}/{fold}/W/0")
            if ca is None or pa is None:
                break
            candidate.update(ca["fields"])
            parent.update(pa["fields"])
            mapping.update({f: fold for f in ca["fields"]})
        if len(mapping) == 9 - len([f for f in MARKED if MARKED[f]["group"] == search]):
            effect = paired_region_effect(candidate, parent, mapping)
            result.append({"search": search, "candidate": change, "effect": effect,
                           "selected": change if effect["mean"] > 0 else "W"})
    return result


def run(study_id: str, config: dict):
    root = root_for(study_id)
    root.mkdir(parents=True, exist_ok=True)
    with (root / "controller.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        ledger = Ledger(root / "ledger.sqlite")
        # A prior controller is gone: fence its lease and stop its study-scoped worker.
        stale_pid = root / "worker.pid"
        if stale_pid.exists():
            try:
                pid = int(stale_pid.read_text())
                command = subprocess.run(["ps", "-p", str(pid), "-o", "command="],
                                         capture_output=True, text=True).stdout
                if "nomad_harness.worker" in command and str(root) in command:
                    os.kill(pid, signal.SIGTERM)
                    for _ in range(50):
                        try:
                            os.kill(pid, 0)
                        except ProcessLookupError:
                            break
                        time.sleep(0.1)
            except (ValueError, ProcessLookupError):
                pass
            stale_pid.unlink(missing_ok=True)
        for old in ledger.db.execute("SELECT key,token FROM jobs WHERE state='leased'").fetchall():
            ledger.fail(old["key"], old["token"], "controller restart fenced prior lease",
                        config["max_attempts_per_job"])
        (root / "controller.pid").write_text(str(os.getpid()))
        with (root / "supervisor.log").open("a", buffering=1) as log:
            try:
                ledger.init(study_id, config)
                ledger.set_state("running")
                for search in GROUPS:
                    for fold in GROUPS:
                        if fold != search:
                            for method in ("L", "W", "E", "W+E"):
                                ledger.enqueue("inner", search, fold, method)
                if not _phase(ledger, "inner", root, config, log):
                    return 0
                if any(r["state"] != "committed" for r in ledger.rows("inner")):
                    ledger.set_state("blocked", "incomplete inner benchmark")
                    return 1
                # Fixture decision probe: a paired, four-fold native change selected from W/L evidence.
                for search in GROUPS:
                    prior = [json.loads(r[0]) for r in ledger.db.execute(
                        "SELECT detail FROM events WHERE kind='adaptive_brief'")]
                    existing = next((b for b in prior if b["search"] == search), None)
                    change = existing["method"] if existing else (
                        "B-local" if _effects(ledger, search, "W", "L")["mean"] > 0 else "W-no500")
                    if existing is None:
                        ledger.event("adaptive_brief", {"search": search, "method": change, "parent": "W",
                                                        "rule": "fixture W versus L Dice sign"})
                    for fold in GROUPS:
                        if fold != search:
                            ledger.enqueue("adaptive", search, fold, change)
                if not _phase(ledger, "adaptive", root, config, log):
                    return 0
                for search in GROUPS:
                    briefs = [json.loads(r["detail"]) for r in ledger.db.execute(
                        "SELECT detail FROM events WHERE kind='adaptive_brief'")]
                    change = next(b["method"] for b in briefs if b["search"] == search)
                    effect = _effects(ledger, search, change, "W", "adaptive")
                    # The matched W baseline is the immutable inner receipt.
                    if effect is None:
                        a, b, mapping = {}, {}, {}
                        for fold in GROUPS:
                            if fold == search:
                                continue
                            ca = _receipt(ledger, f"adaptive/{search}/{fold}/{change}/0")
                            pa = _receipt(ledger, f"inner/{search}/{fold}/W/0")
                            if ca and pa:
                                a.update(ca["fields"]); b.update(pa["fields"])
                                mapping.update({f: fold for f in ca["fields"]})
                        effect = paired_region_effect(a, b, mapping)
                    selected = change if effect["mean"] is not None and effect["mean"] > 0 else "W"
                    ledger.lock_decision(search, selected, "fixture paired Dice" if selected != "W" else "no positive fixture gain",
                                         {"candidate": change, "effect": effect})
                if len(ledger.decisions()) != 5:
                    ledger.set_state("blocked", "outer barrier: missing locked decision")
                    return 1
                for search in GROUPS:
                    for method in ("L", "W", "E", "W+E"):
                        ledger.enqueue("outer", search, search, method)
                    selected = next(d["selected"] for d in ledger.decisions() if d["search"] == search)
                    if selected not in ("L", "W", "E", "W+E"):
                        ledger.enqueue("outer", search, search, selected)
                if not _phase(ledger, "outer", root, config, log):
                    return 0
                ledger.set_state("complete", "fixture queue exhausted")
                _report(ledger, root, config)
                return 0
            except Exception as exc:
                ledger.set_state("blocked", str(exc))
                print(f"controller blocked: {exc}", file=log, flush=True)
                return 1
            finally:
                _report(ledger, root, config)
                (root / "controller.pid").unlink(missing_ok=True)
                ledger.close()
