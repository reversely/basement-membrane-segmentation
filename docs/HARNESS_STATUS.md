# Harness implementation status

For the latest checkpoint, read [the maintained handover](handoff/README.md).
The lists below describe broad implementation coverage; dated progress reports
retain the evidence from earlier checkpoints.

Phase 6 is an implementation brief. This repository contains a fixture harness and a fixed L/W/E/W+E benchmark on the audited real TEM export. The full adaptive study is not runnable yet. Runs named `monitored*` use synthetic fixtures; `native01` uses real images and the specified native baselines. The real frozen encoder implementation and its verification are recorded in [frozen-encoder.md](progress/frozen-encoder.md).

## Implemented

- Private repository and the prescribed root commit with six unzipped phases and references under `docs/`.
- Pinned `uv` environment, root `./nomad` command, fixture/study configuration, preflight and dry-run plan.
- Read-only audited array inventory checks for paths, dimensions, raw hashes, mask counts and axis steps with all 22 real input files now downloaded and verified.
- Single-controller file lock, SQLite WAL ledger, fenced job tokens, bounded worker attempts and runtime, content-addressed score artifacts, restart reconciliation, and pause/resume/stop controls for the fixture.
- Five fixture outer searches, four inner validation regions per search, 80 initial development fits, a paired native follow-up per search, locked choices and the 20 fixed outer benchmark fits behind a five-decision barrier.
- Training-only exact grouped threshold sweep, whole-field Dice/precision/recall, paired region effects, JSON and Markdown fixture reports, receipt-based choice replay with artifact and receipt integrity checks.
- Complete four-fold second-draw confirmations, conservative fit reservations, terminal release checks and adversarial malformed-output/late-callback tests.
- Read-only image dashboard and portable monitored fixture checkpoint.

## Remaining Phase 6 work

- Real DINOv2 ViT-S/14 extraction, pinned checkpoint preparation, compact tiled token caching and E/W+E fitting are implemented. Strict study worker isolation remains absent. Full adaptive study launch stays blocked.
- The fixture's adaptive sign rule is a control-loop demonstration. It does not implement Phase 5's eight D/B/S/G/N/M/T/V trigger families, matched controls, mechanism tests, or agent patch adapter.
- Reference geometry is ported and its real-data inventories verified. Equal-area recovery, route preference, profile measurements, repeats, review retrieval and the complete Phase 5 §10 study deliverables are not yet wired into the evaluator.
- CPU, accelerator, storage and token budgets are declared in config but not charged from observed use. The fixture enforces its fit ceiling and wall/worker time only.
- The process boundary is sufficient to test fixture orchestration; it is not the required label and filesystem isolation for a real study. The study profile must remain blocked until that boundary is implemented and verified.

The tracked gaps are required work, not scientific negative findings. No anatomical or disease result follows from the synthetic fixture.
