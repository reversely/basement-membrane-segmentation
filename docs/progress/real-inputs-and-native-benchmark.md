# Real inputs and fixed native benchmark

The data source was available in the handoff all along. Local absence was not a user dependency. The public project UI was inspected on 16 December 2026 and its raw-file API was identified:

`https://nomad.physik.hu-berlin.de/backend/api/v1/uploads/NE1mfyAZTMGXYMzBg_bhCQ/raw/`

All 22 manifest files (13 original fields, nine drawings) have now been downloaded to `.nomad/inputs/nomad`. Array hashes, uint8 types, 2048×2048 grids, per-axis steps in nm and painted counts passed verification. The original phase documents and manifest are unchanged. Fetching is reproducible with:

```sh
PYTHONPATH=src uv run --locked --python 3.13 python scripts/fetch_inputs.py
```

The native benchmark command performs the fixed L and W comparisons on real data, holding out each of the five tissue regions. It uses 4096 painted and 4096 unpainted samples per training field with numeric field-ID seeds, the specified scaler/logistic head, whole-training-field threshold calibration with equal-region weighting, and full-resolution held-out scoring. Each fold runs in a fresh supervised subprocess. The worker opens only training drawings; the controller evaluates held-out drawings after score maps are saved and the worker exits. This is a trusted built-in benchmark, not the required OS isolation for untrusted candidate agents.

```sh
./interplane benchmark --id native01 --data-root .nomad/inputs/nomad
./interplane status --id native01 --json
```

The dashboard reads native receipts and shows real clean images with prediction/error overlays. Thumbnails are reduced to 512 pixels; all metric calculations use the original 2048 grid. Reports keep incomplete regions visible and compute paired regional changes only when both L and W finish.

Scope: ten fixed L/W fits. DINOv2 E/W+E, all adaptive families, proposal/review metrics, and the full Phase 6 study remain unfinished. A native benchmark result must not be described as a completed adaptive study. The real input files remain ignored; fetch them on a new machine using the script above.
