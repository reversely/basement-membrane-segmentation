"""Repository-root INTERPLANE operator command."""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from .supervision import controller_running
from .isolation import verify_boundary
from .data import preflight
from .engine import replay_decisions, root_for, run
from .ledger import Ledger
from .provenance import runtime_identity, verify_runtime


PROJECT = Path(__file__).resolve().parents[2]


def profile_config(args):
    path = Path(args.config) if getattr(args, "config", None) else PROJECT / "config" / f"{args.profile}.json"
    config = json.loads(path.read_text())
    for name in ("max_successful_fits", "max_wall_seconds", "max_cpu_hours", "max_accelerator_hours",
                 "max_storage_gb", "max_agent_tokens", "max_concurrency", "worker_timeout_seconds",
                 "agent_backend", "encoder_checkpoint", "encoder_sha256"):
        value = getattr(args, name, None)
        if value is not None:
            config[name] = value
    root = getattr(args, "data_root", None) or os.environ.get("INTERPLANE_DATA_ROOT")
    if root:
        config["data_root"] = str(Path(root).resolve())
    config["runtime"] = runtime_identity()
    return config


def readiness(config):
    from . import study_meter, study_supervisor
    issues, projection = [], None
    try:
        prepared = study_meter.prepare(config)
        config.update(prepared)
        projection = study_meter.project(config)
        if projection['shortfall']:
            issues.append("Protected resource shortfall " + json.dumps(projection['shortfall'],sort_keys=True))
        else:
            config.update(study_supervisor.bind(prepared))
    except (OSError,RuntimeError,ValueError) as exc:
        issues.append(str(exc))
    backend = config.get("agent_backend")
    if config["profile"] == "study" or backend == "codex":
        try:
            verify_boundary()
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            issues.append(f"Independent worker isolation unavailable. {exc}")
    if backend == "codex":
        from . import study_backend
        issues.extend(study_backend.preflight(config))
    elif backend != "builtin":
        issues.append(f"Unknown agent backend {backend!r}. Choose builtin or codex.")
    if config["max_successful_fits"] < 145:
        issues.append("Reserve 80 inner, 40 confirmation, 20 fixed outer and 5 locked fits.")
    if config["max_concurrency"] != 1:
        issues.append("This controller supports max_concurrency=1; set it to 1.")
    return issues, projection


def show_status(study_id, as_json=False):
    root = root_for(study_id)
    if not (root / "ledger.sqlite").exists():
        raise SystemExit(f"Unknown study ID: {study_id}")
    ledger = Ledger(root / "ledger.sqlite")
    result = {"id": study_id, **ledger.state(), "jobs": ledger.counts(),
              "decisions": len(ledger.decisions()), "state_path": str(root)}
    ledger.close()
    print(json.dumps(result, sort_keys=True) if as_json else
          f"{study_id}: {result['state']} ({result['reason'] or 'running'}); jobs={result['jobs']}; decisions={result['decisions']}")


def launch(study_id, config, foreground):
    root = root_for(study_id)
    root.mkdir(parents=True, exist_ok=True)
    if config.get('scope')=='adaptive':
        from . import study_supervisor
        if controller_running(root):
            return show_status(study_id)
        return study_supervisor.run(study_id,config)
    ledger = Ledger(root / "ledger.sqlite")
    ledger.init(study_id, config)
    current = ledger.state()["state"]
    ledger.close()
    if current == "complete":
        return show_status(study_id)
    if controller_running(root):
        return show_status(study_id)
    verify_runtime(config.get("runtime"))
    (root / "config.json").write_text(json.dumps(config, sort_keys=True, indent=2))
    if foreground:
        return run(study_id, config)
    with (root / "launcher.log").open("a") as log:
        process = subprocess.Popen([sys.executable, "-m", "nomad_harness.cli", "_supervise", "--id", study_id],
                                   cwd=PROJECT, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                   start_new_session=True)
    for _ in range(60):
        if process.poll() is not None:
            raise SystemExit(f"Supervisor exited {process.returncode}; see {root / 'supervisor.log'}")
        if (root / "controller.pid").exists():
            ledger = Ledger(root / "ledger.sqlite")
            state = ledger.state()["state"]
            ledger.close()
            if state == "running":
                print(f"Study: {study_id}\nLauncher: detached subprocess (tmux unavailable)\n"
                      f"State: {root}\nLogs: ./interplane logs --id {study_id}\n"
                      f"Next: ./interplane status --id {study_id} --json")
                return 0
        time.sleep(0.1)
    raise SystemExit(f"Supervisor did not become ready; see {root / 'launcher.log'}")


def main():
    from interplane.paths import locations
    storage = locations()
    parser = argparse.ArgumentParser(prog="interplane")
    sub = parser.add_subparsers(dest="command", required=True)
    paths = sub.add_parser("paths", help="Locate study storage, input files and cached features")
    paths.add_argument("name", nargs="?", choices=tuple(storage))
    literature = sub.add_parser("literature", help="Collect a research area's registered Valency queries")
    literature.add_argument("--area", required=True)
    literature.add_argument("--round", help="Scoped follow-up under the area's rounds directory")
    literature.add_argument("--publish-metadata", action="store_true",
                            help="Add bibliographic fields from verified receipts on disk without making a query")
    observe = sub.add_parser("diagnose",help="Register or measure a reviewed question on saved maps")
    observe.add_argument("--id",required=True)
    observe.add_argument("action", choices=("register","execute","replay"))
    trial = sub.add_parser("trial",help="Run a registered exploratory comparison through all matched stages")
    trial.add_argument("--id", required=True)
    trial.add_argument("action",choices=("register","execute","replay"))
    cycle = sub.add_parser("cycle",help="Review sealed comparisons and supervise the registered research queue")
    cycle.add_argument("--id",required=True)
    cycle.add_argument("action",choices=("review","run","status","pause","resume"))
    brief = sub.add_parser("research-brief", help="Prepare a bounded area review for a literature worker")
    brief.add_argument("--thread",required=True)
    brief.add_argument("--round",required=True)
    brief.add_argument("--observation")
    brief.add_argument("--max-searches",type=int,required=True)
    brief.add_argument("--max-hits",type=int,required=True)
    for name in ("start", "preflight", "plan", "measure"):
        p = sub.add_parser(name)
        p.add_argument("--profile", choices=("study",), required=True)
        p.add_argument("--data-root")
        p.add_argument("--config")
        p.add_argument("--id")
        p.add_argument("--foreground", action="store_true")
        for option, kind in (("max-successful-fits", int), ("max-wall-seconds", int),
                             ("max-cpu-hours", float), ("max-accelerator-hours", float),
                             ("max-storage-gb", float), ("max-agent-tokens", int),
                             ("max-concurrency", int), ("worker-timeout-seconds", int),
                             ("agent-backend", str), ("encoder-checkpoint", str),
                             ("encoder-sha256", str)):
            p.add_argument("--" + option, type=kind)
    for name in ("investigate", "status", "logs", "pause", "resume", "stop", "replay", "_supervise"):
        p = sub.add_parser(name)
        p.add_argument("--id", required=True)
        if name == "status":
            p.add_argument("--json", action="store_true")
    restore = sub.add_parser("reproduce")
    restore.add_argument("--id", required=True)
    restore.add_argument("--archive", type=Path, required=True)
    restore.add_argument("--data-root", type=Path, default=storage['data'])
    restore.add_argument("--encoder-cache", type=Path, default=storage['features'])
    restore.add_argument("--encoder-checkpoint", type=Path,
                         default=storage['weights']/"dinov2_vits14_pretrain.pth")
    confirm = sub.add_parser("confirm", help="Confirm the leading development method on the second draw")
    confirm.add_argument("--id", required=True)
    review = sub.add_parser("review", help="Score label-free review lists")
    review.add_argument("--id", required=True)
    review.add_argument("--trace",action="store_true",help="Recompute interval loss stages after scoring")
    trace = sub.add_parser("trace", help="Locate losses in sealed review worklists")
    trace.add_argument("--id", required=True)
    tangent = sub.add_parser("tangents", help="Test image orientation on short predicted chains")
    tangent.add_argument("--id", required=True)
    repeat = sub.add_parser("repeats", help="Evaluate the four repeat acquisitions")
    repeat.add_argument("--id", required=True)
    repeat.add_argument("--encoder-checkpoint", type=Path,
                        default=storage['weights']/"dinov2_vits14_pretrain.pth")
    controls = sub.add_parser("controls", help="Audit alignment and physical map controls")
    controls.add_argument("--id", required=True)
    sampling = sub.add_parser("sampling", help="Run controlled digital sampling probes")
    sampling.add_argument("--id", required=True)
    mechanisms = sub.add_parser("mechanisms", help="Investigate development rank and geometry losses")
    mechanisms.add_argument("--id", required=True)
    losses = sub.add_parser("losses", help="Trace changes in painted coverage and equal-area reach")
    losses.add_argument("--id", required=True)
    brightness = sub.add_parser("brightness", help="Refit matched brightness arms on recurring rank losses")
    brightness.add_argument("--id", required=True)
    brightness.add_argument("--parent", choices=('W','W+E'), default='W')
    contrast = sub.add_parser("contrast", help="Evaluate paired native and half-contrast predictions")
    contrast.add_argument("--id", required=True)
    grid = sub.add_parser("grid-features", help="Prepare aligned half-token and whole-token trials")
    grid.add_argument("--id",required=True)
    probe = sub.add_parser("grid", help="Evaluate tile effects in the interior and at seams")
    probe.add_argument("--id",required=True)
    overlap = sub.add_parser("grid-prepare",help="Prepare overlapping cores if both seam shifts lost preference")
    overlap.add_argument("--id",required=True)
    grid_infer = sub.add_parser("grid-infer",help="Calibrate and seal authorized grid interventions")
    grid_infer.add_argument("--id",required=True)
    grid_score = sub.add_parser("grid-score",help="Evaluate the sealed grid interventions")
    grid_score.add_argument("--id",required=True)
    repeat_grid = sub.add_parser("grid-repeat",help="Measure a positive grid result on the second training draw")
    repeat_grid.add_argument("--id",required=True)
    overlap = sub.add_parser("fixed-overlap", help="Compare half-stride and original W+E on every fixed benchmark fold")
    overlap.add_argument("--id", required=True, help="Completed native benchmark or reproduction")
    overlap.add_argument("--weights", required=True, type=Path)
    overlap.add_argument("--features", type=Path, help="Optional read-only grid feature cache")
    overlap.add_argument("--receipts", type=Path, help="Original receipts for a reproduced benchmark")
    assessment = sub.add_parser("assess",help="Compare new segmentations with parent, control and W")
    assessment.add_argument("--id",required=True)
    operator = sub.add_parser("operator-build",help="Verify isolated execution of an eligible development revision")
    operator.add_argument("--id",required=True)
    operator.add_argument("--search",required=True)
    operator_fit = sub.add_parser("operator-fit",help="Execute independently validated feature revisions")
    operator_fit.add_argument("--id",required=True)
    operator_fit.add_argument("--search",required=True)
    operator_score = sub.add_parser("operator-score",help="Measure and replay the accepted operator comparison")
    operator_score.add_argument("--id",required=True)
    operator_score.add_argument("--search",required=True)
    operator_score.add_argument("--replay",action="store_true")
    operator_probe = sub.add_parser("operator-probe",help="Check frozen contrast retention and new evidence")
    operator_probe.add_argument("--id",required=True)
    operator_probe.add_argument("--search",required=True)
    operator_probe.add_argument("--replay",action="store_true")
    smoothing = sub.add_parser("smoothing", help="Evaluate calibrated smoothing and conditional placement")
    smoothing.add_argument("--id", required=True)
    smooth_review = sub.add_parser("smooth-review",help="Check smoothed worklists and paired placement triggers")
    smooth_review.add_argument("--id",required=True)
    development = sub.add_parser("develop", help="Run the real inner comparisons with sealed outer groups")
    development.add_argument("--id", required=True)
    development.add_argument("--data-root", type=Path, default=storage['data'])
    development.add_argument("--encoder-cache", type=Path, default=storage['features'])
    development.add_argument("--encoder-checkpoint", type=Path,
                             default=storage['weights']/"dinov2_vits14_pretrain.pth")
    native = sub.add_parser("benchmark")
    native.add_argument("--id", required=True)
    native.add_argument("--data-root")
    native.add_argument("--foreground", action="store_true")
    native.add_argument('--methods', nargs='+', choices=('L','W','E','W+E'), default=['L','W'])
    native.add_argument('--encoder-cache')
    native.add_argument('--encoder-checkpoint')
    args = parser.parse_args()
    if args.command == 'paths':
        values = {k:str(p) for k,p in storage.items()}
        print(values[args.name] if args.name else json.dumps(values, indent=2))
        return
    if args.command == "literature":
        from .valency import collect, publish_metadata
        return (publish_metadata if args.publish_metadata else collect)(args.area,args.round)
    if args.command == "research-brief":
        from .review_round import prepare
        return prepare(args.thread,args.round,args.observation,args.max_searches,args.max_hits)
    if args.command == "diagnose":
        from .diagnose import execute
        return execute(args.id,args.action)
    if args.command == "cycle":
        from .cycle import run
        return run(args.id,args.action)
    if args.command == "trial":
        from .trial_control import PUBLIC,read,slug
        design = read(PUBLIC/slug(args.id)/'design.json')
        operator = design['operator']
        if operator in ('spatial-cost','spatial-head'):
            from interplane.spatial_trial import run as controlled
        elif operator=='pairing-pilot':
            from interplane.paired_pilot import run as controlled
        elif operator=='depth-pairing':
            from interplane.paired_trial import run as controlled
        elif operator=='prerequisite-check':
            from interplane.prerequisites import run as controlled
        elif operator=='directional-gaps':
            from interplane.interruption_trial import run as controlled
        elif operator=='censored-ranking':
            from interplane.selector_trial import run as controlled
        elif operator=='axis-exchange':
            from interplane.orientation_trial import run as controlled
        elif operator=='flank-alignment':
            from interplane.alignment_trial import run as controlled
        elif operator=='field-centering':
            from interplane.field_trial import run as controlled
        elif operator=='route-denominators':
            from interplane.denominator_study import run as controlled
        elif operator=='axis-budget':
            from interplane.budget_study import run as controlled
        elif operator=='route-dependence':
            from interplane.dependence_study import run as controlled
        elif operator=='route-census':
            from interplane.route_trial import run as controlled
        elif operator in ('native-boundary','reference-recognition'):
            from interplane.evidence_trial import run as controlled
        elif operator=='serial-transfer':
            from interplane.serial_trial import run as controlled
        elif operator=='matrix':
            from .matrix_policy import verify
            if args.action!='register':
                verify(args.id)
            from .matrix_trial import run as controlled
        elif operator=='refinement':
            from .refinement_trial import run as controlled
        elif operator=='refinement-transfer':
            from .spatial_trial import run as controlled
        elif operator=='secondary-fusion':
            from .fusion_cycle import run as controlled
        elif operator=='site-control' and 'measure_from' in design:
            from .site_measure import run as controlled
        elif operator=='site-control':
            from .specificity_trial import run as controlled
        elif operator=='objective-matrix':
            from .objective_trial import run as controlled
        elif operator=='paired-draw':
            from .replication_trial import run as controlled
        elif operator=='directional-continuity':
            from .directional_trial import run as controlled
        elif operator=='joint-readouts':
            from .frontier_trial import run as controlled
        elif operator=='five-combinations':
            from .transfer_trial import run as controlled
        elif operator=='match-rate':
            from .match_trial import run as controlled
        elif operator=='fixed-loss' and 'decode_from' in design:
            from .loss_transport import run as controlled
        elif operator=='fixed-loss':
            from .loss_trial import run as controlled
        elif operator=='prompt-transfer':
            from .prompt_trial import run as controlled
        elif operator=='five-region':
            from .five_policy import operator as fixed_worker
            controlled = fixed_worker(design)
        elif 'repeat_of' in design:
            from .repeat_trial import run as controlled
        elif operator=='contributors':
            from .edge_trial import run as controlled
        elif operator in ('intensity','course'):
            from .fit_trial import run as controlled
        elif operator in ('depth','head','examples'):
            from .model_trial import run as controlled
        else:
            raise ValueError('Unsupported trial operator')
        if args.action=='execute':
            if os.name=='nt':
                from .win_usage import observe
            else:
                from .attempt_usage import observe
            from .trial_control import PRIVATE
            with observe(PRIVATE/slug(args.id)):
                return controlled(args.id,args.action)
        return controlled(args.id,args.action)
    if args.id and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", args.id):
        parser.error("ID must contain only letters, digits, _ or -")
    if args.command == "investigate":
        from .workflow import execute
        return execute(args.id)
    if args.command == "losses":
        from .losses import investigate
        return investigate(args.id)
    if args.command == "brightness":
        from .trials import run as run_trial
        return run_trial(args.id,args.parent)
    if args.command == "contrast":
        from .contrast_probe import investigate
        return investigate(args.id)
    if args.command == "grid-features":
        from .grid_plan import prepare
        return prepare(args.id)
    if args.command == "grid":
        from .grid_evaluation import investigate
        return investigate(args.id)
    if args.command == "grid-prepare":
        from .grid_interventions import prepare
        return prepare(args.id)
    if args.command == "grid-infer":
        from .grid_inference import infer
        return infer(args.id)
    if args.command == "grid-score":
        from .grid_scoring import score
        return score(args.id)
    if args.command == "grid-repeat":
        from .grid_repeat import investigate
        return investigate(args.id)
    if args.command == "fixed-overlap":
        from .fixed_overlap import compare
        return compare(args.id, args.weights, args.features, args.receipts)
    if args.command == "assess":
        from .adaptive_assessment import investigate
        return investigate(args.id)
    if args.command == "operator-build":
        from .operator_build import build
        return build(args.id,args.search)
    if args.command == "operator-fit":
        from .role_dispatch import run as execute_accepted
        return execute_accepted(args.id,args.search)
    if args.command == "operator-score":
        from .operator_evidence import run as measure_accepted
        measure_accepted(args.id,args.search,args.replay)
        return 0
    if args.command == "operator-probe":
        from .operator_probe import run as probe_accepted
        probe_accepted(args.id,args.search,args.replay)
        return 0
    if args.command == "smooth-review":
        from .smooth_review import investigate
        return investigate(args.id)
    if args.command == "confirm":
        from .confirmation import confirm
        return confirm(args.id)
    if args.command == "review":
        if args.trace:
            from .retrieval import refresh
            return refresh(args.id)
        from .review import evaluate
        return evaluate(args.id)
    if args.command == "trace":
        from .retrieval import trace
        return trace(args.id)
    if args.command == "tangents":
        from .tangents import investigate
        return investigate(args.id)
    if args.command == "repeats":
        from .repeats import evaluate
        return evaluate(args.id, args.encoder_checkpoint)
    if args.command == "controls":
        from .controls import investigate
        return investigate(args.id)
    if args.command == "sampling":
        from .sampling import investigate
        return investigate(args.id)
    if args.command == "mechanisms":
        from .mechanisms import investigate
        return investigate(args.id)
    if args.command == "smoothing":
        from .smoothing import investigate
        return investigate(args.id)
    if args.command == "develop":
        from .data import MARKED, study_field
        from .encoder import identity, open_cache
        spec = json.loads((PROJECT/'config/encoder.json').read_text())
        issues = preflight("study", args.data_root, args.encoder_checkpoint, spec['sha256'])
        if issues:
            raise SystemExit("\n".join(issues))
        encoder = identity(args.encoder_checkpoint, spec['sha256'])
        for field in MARKED:
            image, _, _ = study_field(field, args.data_root)
            open_cache(args.encoder_cache, image, encoder)
        config = json.loads((PROJECT/'config/study.json').read_text())
        config.update(scope='development', methods=['L','W','E','W+E'],
                      data_root=str(args.data_root.resolve()), runtime=runtime_identity(),
                      encoder_identity=encoder, encoder_cache=str(args.encoder_cache.resolve()),
                      encoder_checkpoint=str(args.encoder_checkpoint.resolve()))
        print('Starting native development comparisons. Outer regions remain sealed.', flush=True)
        return launch(args.id, config, True)
    if args.command == "reproduce":
        from .reproduce import reproduce
        return reproduce(args.id, args.archive, args.data_root, args.encoder_cache, args.encoder_checkpoint)
    if args.command == "benchmark":
        command = [sys.executable, "-m", "nomad_harness.native_benchmark", "--id", args.id]
        if args.data_root: command += ["--data-root", args.data_root]
        if args.foreground: command += ["--foreground"]
        command += ['--methods', *args.methods]
        if args.encoder_cache: command += ['--encoder-cache', args.encoder_cache]
        if args.encoder_checkpoint: command += ['--encoder-checkpoint', args.encoder_checkpoint]
        return subprocess.call(command)
    if args.command == "_supervise":
        return launch(args.id, json.loads((root_for(args.id) / "config.json").read_text()), True)
    if args.command == "measure":
        from .study_meter import measure
        return measure(profile_config(args))
    if args.command in ("start", "preflight", "plan"):
        config = profile_config(args)
        problems, projection = readiness(config)
        if args.command == "plan":
            print(json.dumps({"profile": args.profile, "inner_benchmark_fits": 80,
                              "outer_benchmark_fits": 20, "adaptive_cap": (
                                  len(config["groups"])*projection['per_search_discretionary']['fits']
                                  if projection else None),
                              "confirmation_cap": 40, "locked_refit_cap": 5,
                              "successful_fit_ceiling": config["max_successful_fits"],
                              "outer_release_barrier": "five immutable decisions",
                              "limits": {k: config[k] for k in config if k.startswith("max_")},
                              "projection": projection, "prerequisites": problems}, indent=2))
            return 0 if not problems else 2
        if args.command == "preflight":
            print("Preflight passed" if not problems else "Preflight blocked:\n- " + "\n- ".join(problems))
            return 0 if not problems else 2
        if not args.id:
            parser.error("start requires --id")
        if problems:
            raise SystemExit("Launch blocked:\n- " + "\n- ".join(problems))
        return launch(args.id, config, args.foreground)
    root = root_for(args.id)
    if args.command == "status":
        return show_status(args.id, args.json)
    if args.command == "logs":
        path = root / "supervisor.log"
        print("".join(path.read_text().splitlines(keepends=True)[-50:]) if path.exists() else "No supervisor log")
        return 0
    if not (root / "ledger.sqlite").exists():
        raise SystemExit(f"Unknown study ID: {args.id}")
    ledger = Ledger(root / "ledger.sqlite")
    if args.command == "pause":
        if ledger.state()["state"] == "running":
            ledger.set_state("pausing", "operator pause")
    elif args.command == "stop" and ledger.state()["state"] not in ("complete", "stopped", "blocked"):
        ledger.set_state("stopped" if ledger.state()["state"] == "paused" else "stopping", "operator stop")
    elif args.command == "resume":
        config = json.loads((root / "config.json").read_text())
        ledger.close()
        trial = root/'trials'/'active.json'
        if trial.exists():
            from .trials import run as run_trial
            return run_trial(args.id,json.loads(trial.read_text())['parent'])
        if (root/'confirmation').is_dir():
            from .confirmation import confirm
            return confirm(args.id)
        if config.get('reproduction'):
            raise SystemExit('Run reproduce again with the original archive and ID to continue regeneration.')
        if config['profile'] == 'native-benchmark':
            return subprocess.call([sys.executable, '-m', 'nomad_harness.native_benchmark', '--id', args.id])
        return launch(args.id, config, True)
    elif args.command == "replay":
        config = json.loads((root/'config.json').read_text())
        if config.get('scope')=='adaptive':
            from . import study_release, study_queue
            try:
                result = study_release.replay(study_queue.Queue(ledger,config))
                print(json.dumps(result,sort_keys=True))
                return 0 if result['complete'] else 2
            finally:
                ledger.close()
        if config.get('scope')=='development':
            from .workflow import replay_development
            try:
                result = replay_development(root,ledger)
                print(json.dumps(result,sort_keys=True))
                return 0 if result['complete'] else 2
            finally:
                ledger.close()
        rebuilt = replay_decisions(ledger)
        locked = {r["search"]: r["selected"] for r in ledger.decisions()}
        print(json.dumps({"id": args.id, "decisions_rebuilt": rebuilt,
                          "matches_locked": all(locked.get(r["search"]) == r["selected"] for r in rebuilt),
                          "complete": len(rebuilt) == len(locked) == 5}, sort_keys=True))
    ledger.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
