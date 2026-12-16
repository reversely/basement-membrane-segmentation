# Laptop handoff

The private repository contains the source, pinned dependencies, six original phase documents, adversarial review, dashboard, tests and a 9 MB synthetic run checkpoint. The checkpoint includes a consistent SQLite backup, all committed score maps, configuration, supervisor log and reports for `monitored02`.

On a laptop with Git, Python 3.12+ and uv:

```sh
git clone https://github.com/reversely/basement-membrane-segmentation.git
cd basement-membrane-segmentation
python3 scripts/restore_checkpoint.py
./nomad status --id monitored02 --json
./nomad replay --id monitored02
PYTHONPATH=src uv run --locked --python 3.13 python -m nomad_harness.dashboard --port 8765
```

Open http://127.0.0.1:8765/?run=monitored02. The dashboard shows workers, phase progress, per-image Dice/precision/recall, raw fixture images, prediction overlays, error overlays and decision history. It reads the ledger without changing it. Outer image results remain sealed until terminal release.

For a fresh monitored fixture: `./nomad start --profile fixture --id laptop01`. Keep the dashboard open and select that run after refreshing the page. This is a fixture harness with built-in workers. Coding-agent integration and real-data study execution remain incomplete.

`monitored02` completed 147 fits: 80 inner benchmark, 20 adaptive, 24 second-draw confirmation, 20 fixed outer and 3 locked outer refits. A disk-full interruption was recovered by fencing the old lease; the log retains that failure. Replay rebuilt all five decisions and matched the locked methods. The preceding `reviewed01` run exposed the all-pixels fixture-sampling defect and should not be used as confirmation evidence. `monitored02` uses 64 samples per class and distinct confirmation coordinates.

The reference identity is awaiting user confirmation. Provisionally inspected Harbor (`harbor-framework/harbor`, revision `947cb80ca5c2a549d1d23915cefe900912958843`), especially home/job/trial viewer source. Observed in source: jobs and trials, searchable tables, progress counts, score/detail views, agent/verifier/artifact sections. Inference for this project: substitute image score matrices and image overlays for text-heavy trial inspection. Live reference parity is unverified: full clone stalled; sparse clone succeeded; npm's lockfile was inconsistent; bun install exhausted local disk. Task-created partial node_modules were removed. No Harbour runtime behaviour is claimed as observed.

Remaining work: finish Phase 6 capabilities in the adversarial review, implement complete attempt/resource accounting and code/environment pinning, inspect the intended Harbour UI live before calling the visual reference work complete. The current dashboard has been inspected in Chrome against local real fixture receipts at 360 and 1280 px, with zero layout failures or warnings. A 64 MiB free-space dispatch guard now prevents a new worker launch when space is critically low. Full acceptance remains open.

Not in the repository: the real NeXus export and DINOv2 checkpoint (never supplied), the original 11 MB paper PDF, temporary Harbour checkouts/browser captures, and old disposable fixture runs. The original handoff ZIP is redundant with its verified extracted docs. No active worker must be transferred; `monitored02` is terminal.
