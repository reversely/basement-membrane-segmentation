"""Fixture controller: durable fits, paired decisions, and an outer release barrier."""

import fcntl
import hashlib
import json
import os
import signal
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

import numpy as np

from .data import GROUPS, MARKED, fixture_field
from .ledger import Ledger, canonical, digest_bytes
from .metrics import binary_metrics, calibrate, paired_region_effect
from .provenance import verify_runtime


def root_for(study_id: str):
    return Path(__file__).resolve().parents[2] / ".nomad" / study_id


def _receipt(ledger: Ledger, key: str):
    row = ledger.db.execute("SELECT receipt FROM jobs WHERE key=? AND state='committed'", (key,)).fetchone()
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
    expected = {f for f, entry in MARKED.items()
                if row["phase"] == "outer" or entry["group"] != row["search"]}
    shape = tuple(config["fixture_shape"])
    if set(maps) != expected:
        raise ValueError("Missing, foreign, or sealed score fields")
    for field, score in maps.items():
        if score.shape != shape or score.dtype != np.float32 or not np.isfinite(score).all():
            raise ValueError(f"Invalid native float32 score array: {field}")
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



def terminate_worker(process):
    """Stop and reap the process group before retrying or deleting staging files."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=2)


def verify_committed_artifacts(ledger):
    events = {}
    for row in ledger.db.execute("SELECT detail FROM events WHERE kind='committed' ORDER BY seq"):
        event = json.loads(row[0])
        events[event["key"]] = event
    for row in ledger.rows():
        if row["state"] != "committed":
            continue
        path = ledger.path.parent / "objects" / (row["artifact_hash"] + ".npz")
        if not path.is_file() or digest_bytes(path.read_bytes()) != row["artifact_hash"]:
            raise ValueError(f"Corrupt or missing artifact: {row['key']}")
        receipt = json.loads(row["receipt"])
        if receipt.get("fitted_state_hash"):
            state_path = ledger.path.parent / "objects" / (receipt["fitted_state_hash"] + ".npz")
            if not state_path.is_file() or digest_bytes(state_path.read_bytes()) != receipt["fitted_state_hash"]:
                raise ValueError(f"Corrupt fitted state: {row['key']}")
        event = events.get(row["key"], {})
        if event.get("receipt_hash") != digest_bytes(row["receipt"].encode()):
            raise ValueError(f"Unverified or altered receipt: {row['key']}; use a new study ID for legacy runs")


def _run_job(ledger: Ledger, row, root: Path, config: dict, log):
    token = uuid.uuid4().hex
    if not ledger.lease(row["key"], token):
        return
    train_groups = [g for g in GROUPS if g not in
                    ({row["search"]} if row["phase"] == "outer" else {row["search"], row["fold"]})]
    payload = {"profile": "fixture", "shape": config["fixture_shape"], "seed": config["seed"],
               "train_groups": train_groups, "validation_group": row["fold"],
               "sealed_group": row["search"] if row["phase"] != "outer" else None,
               "method": row["method"], "seed_offset": row["seed_offset"],
               "runtime": config["runtime"]}
    attempt = root / "staging" / (token + ".npz")
    request = root / "staging" / (token + ".json")
    request.parent.mkdir(parents=True, exist_ok=True)
    request.write_text(canonical(payload))
    started = time.monotonic()
    process = None
    try:
        process = subprocess.Popen([sys.executable, "-m", "nomad_harness.worker", str(request), str(attempt)],
                                   stdout=log, stderr=log, start_new_session=True)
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
        if object_path.exists() and digest_bytes(object_path.read_bytes()) != artifact_hash:
            raise ValueError("Corrupt pre-existing artifact")
        if not object_path.exists():
            os.replace(attempt, object_path)
        state_path = Path(str(attempt) + ".state.npz")
        state_hash = digest_bytes(state_path.read_bytes())
        state_object = root / "objects" / (state_hash + ".npz")
        if state_object.exists() and digest_bytes(state_object.read_bytes()) != state_hash:
            raise ValueError("Corrupt pre-existing fitted state")
        if not state_object.exists():
            os.replace(state_path, state_object)
        receipt["fitted_state_hash"] = state_hash
        receipt["runtime_digest"] = digest_bytes(canonical(config["runtime"]).encode())
        if not ledger.commit(row["key"], token, object_path, receipt):
            raise RuntimeError("stale lease rejected")
        print(f"committed {row['key']}", file=log, flush=True)
    except Exception as exc:
        ledger.fail(row["key"], token, str(exc), config["max_attempts_per_job"])
        print(f"failed {row['key']}: {exc}", file=log, flush=True)
    finally:
        if process is not None and process.poll() is None:
            terminate_worker(process)
        (root / "worker.pid").unlink(missing_ok=True)
        request.unlink(missing_ok=True)
        attempt.unlink(missing_ok=True)
        Path(str(attempt) + ".json").unlink(missing_ok=True)
        Path(str(attempt) + ".state.npz").unlink(missing_ok=True)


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
            if any(r["state"] != "committed" for r in ledger.rows(phase)):
                ledger.set_state("blocked", f"incomplete {phase} comparison; no partial selection")
                return False
            return True
        if sum(1 for item in ledger.rows() if item["state"] == "committed") >= config["max_successful_fits"]:
            ledger.set_state("blocked", "successful fit ceiling exhausted")
            return False
        if time.time() - ledger.db.execute("SELECT started FROM study").fetchone()[0] > config["max_wall_seconds"]:
            ledger.set_state("blocked", "wall time exhausted")
            return False
        if shutil.disk_usage(root).free < 64 * 1024 * 1024:
            ledger.set_state("blocked", "Less than 64 MiB free disk space; free space and resume")
            return False
        verify_runtime(config.get("runtime"))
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
    outer_rows = ledger.rows("outer")
    released = (len(decisions) == 5 and bool(outer_rows)
                and ledger.state()["state"] == "complete"
                and all(r["state"] == "committed" for r in outer_rows))
    if released:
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


def development_effect(ledger, search, candidate, phase="adaptive", seed_offset=0):
    candidate_fields, parent_fields, mapping = {}, {}, {}
    parent_phase = "inner" if phase == "adaptive" else phase
    for fold in GROUPS:
        if fold == search:
            continue
        ca = _receipt(ledger, f"{phase}/{search}/{fold}/{candidate}/{seed_offset}")
        pa = _receipt(ledger, f"{parent_phase}/{search}/{fold}/W/{seed_offset}")
        expected = {f for f, x in MARKED.items() if x["group"] == fold}
        if ca is None or pa is None or set(ca["fields"]) != expected or set(pa["fields"]) != expected:
            return None
        candidate_fields.update(ca["fields"])
        parent_fields.update(pa["fields"])
        mapping.update({f: fold for f in expected})
    return paired_region_effect(candidate_fields, parent_fields, mapping)


def fixture_choices(ledger):
    """Pure receipt-based selection; no incomplete arm may enter the ranking."""
    choices = []
    briefs = {json.loads(r[0])["search"]: json.loads(r[0]) for r in ledger.db.execute(
        "SELECT detail FROM events WHERE kind='adaptive_brief' ORDER BY seq")}
    for search in GROUPS:
        brief = briefs.get(search)
        if brief is None:
            continue
        change = brief["method"]
        if change is None:
            choices.append({"search": search, "selected": "W", "reason": "protected work reservation",
                            "receipt": {"candidate": None, "effect": None, "confirmation": None}})
            continue
        effect = development_effect(ledger, search, change)
        if effect is None:
            continue
        confirmation = None
        selected, reason = "W", "no positive fixture gain"
        if effect["mean"] > 0:
            confirmation = development_effect(ledger, search, change, "confirmation", 10000)
            if confirmation is None:
                continue
            if confirmation["mean"] > 0:
                selected, reason = change, "positive second-draw confirmation"
            else:
                reason = "confirmation gain disappeared; sampling sensitivity"
        choices.append({"search": search, "selected": selected, "reason": reason,
                        "receipt": {"candidate": change, "effect": effect, "confirmation": confirmation}})
    return choices


def develop(ledger, root, config, log):
    # Worst case: 80 initial + 20 adaptive + 40 confirmation + 20 outer + 5 refits.
    affordable = config["max_successful_fits"] >= 165
    for search in GROUPS:
        prior = [json.loads(r[0]) for r in ledger.db.execute(
            "SELECT detail FROM events WHERE kind='adaptive_brief'")]
        existing = next((b for b in prior if b["search"] == search), None)
        change = existing["method"] if existing else (
            ("B-local" if _effects(ledger, search, "W", "L")["mean"] > 0 else "W-no500")
            if affordable else None)
        if existing is None:
            ledger.event("adaptive_brief", {"search": search, "method": change, "parent": "W",
                                            "rule": "fixture W versus L Dice sign"})
        if change:
            for fold in GROUPS:
                if fold != search:
                    ledger.enqueue("adaptive", search, fold, change)
    if not _phase(ledger, "adaptive", root, config, log):
        return False
    briefs = [json.loads(r[0]) for r in ledger.db.execute(
        "SELECT detail FROM events WHERE kind='adaptive_brief'")]
    for brief in briefs:
        search, change = brief["search"], brief["method"]
        effect = development_effect(ledger, search, change) if change else None
        if effect and effect["mean"] > 0:
            for fold in GROUPS:
                if fold != search:
                    for method in (change, "W"):
                        ledger.enqueue("confirmation", search, fold, method, 10000)
    if not _phase(ledger, "confirmation", root, config, log):
        return False
    for choice in fixture_choices(ledger):
        ledger.lock_decision(**choice)
    return True


def replay_decisions(ledger: Ledger):
    verify_committed_artifacts(ledger)
    return fixture_choices(ledger)


def run(study_id: str, config: dict):
    if config.get("profile") != "fixture":
        raise ValueError("Study execution is not implemented; fixture worker substitution forbidden")
    verify_runtime(config.get("runtime"))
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
                verify_committed_artifacts(ledger)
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
                if not develop(ledger, root, config, log):
                    return 0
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
                verify_committed_artifacts(ledger)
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
