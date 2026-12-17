# NOMAD basal lamina research harness

**Continuing this work? Start with [the handover](docs/handoff/README.md).** It
separates current state, next work and operating instructions from the full history.

The first commit contains the six unzipped handoff phases in [`docs/`](docs/README.md), with their audited input manifest and geometry reference. The source export and pretrained weights are separate inputs. The supplied ZIP and paper are kept outside Git.

## Run the generated fixture

```sh
./nomad preflight --profile fixture
./nomad plan --profile fixture
./nomad start --profile fixture --id smoke
./nomad status --id smoke --json
./nomad logs --id smoke
./nomad replay --id smoke
```

The launcher uses a detached subprocess on machines without tmux. `--foreground` runs the same supervisor for CI. `pause`, `resume` and `stop` use the study ID. The ledger, immutable score artifacts, JSON result and Markdown report are under `.nomad/<id>/` and are excluded from Git.

## Study profile

```sh
./nomad preflight --profile study --data-root "$NOMAD_DATA_ROOT"
./nomad plan --profile study --data-root "$NOMAD_DATA_ROOT"
```

The full adaptive study remains blocked while its policy, coding-agent execution and isolated fit/inference pipeline are connected. Real DINOv2 extraction and the four-method fixed benchmark work. Fixture maps are never substituted for study maps. See [`docs/HARNESS_STATUS.md`](docs/HARNESS_STATUS.md) for the implemented scope and remaining Phase 6 work.

## Verify

```sh
python3 scripts/check_docs.py
PYTHONPATH=src uv run --locked --python 3.13 pytest -q
```

## Dashboard and moving machines

Run `PYTHONPATH=src uv run --locked --python 3.13 python -m nomad_harness.dashboard --port 8765`, then open http://127.0.0.1:8765/. The image monitor reads the current ledger and refreshes every three seconds.

A portable synthetic run is included. See [laptop setup and current work](docs/progress/laptop-handoff.md). Restore it with `python3 scripts/restore_checkpoint.py`; no existing local study is overwritten.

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
