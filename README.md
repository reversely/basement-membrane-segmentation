# NOMAD basal lamina research harness

**Continuing this work? Start with [the handover](docs/handoff/README.md).** It
separates current state, next work and operating instructions from the full history.

The first commit contains the six unzipped handoff phases in [`docs/`](docs/README.md), with their audited input manifest and geometry reference. The source export and pretrained weights are separate inputs. The supplied ZIP and paper are kept outside Git.

## Real data on Windows

Use the [Windows reproduction guide](docs/progress/windows-reproduction.md)
for data preparation, saved-model inference and image review. See
[Operations](docs/handoff/OPERATIONS.md) for the real development commands.

Read the [chronological worklog](docs/progress/research-journal.md) for the
research questions, measurements, counterexamples and corrections. The
[portable evidence](artifacts/reports/inner01/) includes all 80 first-draw
receipts, 40 paired confirmation fits, the mechanistic comparisons and 144
field-level review worklists with per-interval retrieval traces.

After input and feature preparation, run the monitor and the built-in
investigation in separate visible consoles. Use a new ID for new computation.

```powershell
.\nomad.cmd monitor --open
.\nomad.cmd investigate --id lung_dev01
```

The [overview](http://127.0.0.1:8765/) shows progress and recent findings.
The [worklog](http://127.0.0.1:8765/journal) supports search and deep links.
The [monitor](http://127.0.0.1:8765/monitor) opens the challenge, paired outcomes,
image overlays and ranked review locations. A fresh clone has the written
evidence. Regenerate the score maps for interactive image inspection.

## Study profile

```sh
./nomad preflight --profile study --data-root "$NOMAD_DATA_ROOT"
./nomad plan --profile study --data-root "$NOMAD_DATA_ROOT"
```

The full adaptive study remains blocked while its policy, coding-agent execution and isolated fit/inference pipeline are connected. Real DINOv2 extraction and the four-method fixed benchmark work. See [`docs/HARNESS_STATUS.md`](docs/HARNESS_STATUS.md) for the implemented scope and remaining Phase 6 work.

## Verify

```sh
python3 scripts/check_docs.py
PYTHONPATH=src uv run --locked --python 3.13 pytest -q
```

## Dashboard

Run `PYTHONPATH=src uv run --locked --python 3.13 python -m nomad_harness.dashboard --port 8765`, then open http://127.0.0.1:8765/. The image monitor reads the current ledger and refreshes every three seconds.

## Audited real TEM baseline

The public NOMAD files are available online. Download and validate them, then run the fixed native L/W benchmark:

```sh
PYTHONPATH=src uv run --locked --python 3.13 python scripts/fetch_nomad_inputs.py
./nomad benchmark --id native01 --data-root .nomad/inputs/nomad
```

For the complete four-method fixed benchmark, pre-stage frozen features and include the encoder arms:

```sh
./nomad prepare-encoder
NOMAD_ENCODER=1 ./nomad benchmark --id native02 \
  --data-root .nomad/inputs/nomad --methods L W E W+E
```

This measures real held-out-image quality; it is the opening comparison for the
research harness. See [encoder verification](docs/progress/frozen-encoder.md)
and [the recovered intent and remaining gaps](docs/progress/intent-and-gaps.md).
