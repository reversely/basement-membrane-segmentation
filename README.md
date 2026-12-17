# NOMAD 1.12 — Basement membrane segmentation and quantification

The project asks how well an automatic segmentation of human lung electron
micrographs follows the marked basal lamina, including faint stretches and
bends. Dice, precision and recall measure agreement with the drawings. Other
checks ask which stretches were missed and whether review positions are useful.

## What can the research API do today?

**A built-in implementation can take an authorized experiment from a code
change to measured predictions.** The controller still has to be told which
experiment to run. A fully autonomous study has yet to run.

A concrete example used the T01 search in `inner01`. The controller kept T01
out of development and asked whether standardizing brightness in a 500 nm
neighborhood helped more than standardizing across the whole image.

1. The built-in worker received the permitted source, paired control and evidence.
   It submitted a changed feature module and tests through the Python API.
2. Independent checks ran on real image patches. Acceptance queued two methods
   across four validation regions, giving eight fits.
3. On Windows, each fit ran in isolation. A fresh process predicted each
   validation image. The evaluator checked all 12 score maps against the earlier
   trusted run. **All 12 matched exactly. Zero mask pixels changed.**

This verifies one implementation path. An external coding agent has yet to
complete a submission. The controller still needs to choose successive trials,
account for all costs, lock each search and release the final comparison.

[Research API guide](docs/RESEARCH_API.md) explains the four calls, their
permissions, the two databases and how to inspect that run.
[Current results](docs/handoff/CURRENT.md) separate software verification
from scientific findings. [Next work](docs/handoff/NEXT.md) lists open requirements.

## What has improved?

| Comparison | Measured result | Interpretation |
|---|---|---|
| Fixed benchmark across five held-out regions | W+E achieved 41.04% mean Dice | Strongest fixed method measured here |
| Overlapping tiles with T28 excluded | W+E rose from 37.28% to 39.35% mean Dice across four validation regions | A development gain of 2.07 points. Preference for marked routes near seams declined |
| Locked adaptive procedure | No released score | Exceeding the fixed benchmark remains unproven |

W uses local image statistics. E uses the frozen DINOv2 encoder. W+E combines
them. The two percentages in the first two rows have different evaluation sets.

## Run and inspect the project

Start with the [handover](docs/handoff/README.md), [Windows reproduction
guide](docs/progress/windows-reproduction.md) and
[commands](docs/handoff/OPERATIONS.md). The [worklog](docs/progress/research-journal.md)
records the questions, results and counterexamples in order.
[Development evidence](artifacts/reports/inner01/) covers 80 first-draw fits,
40 fixed second-draw fits, 48 brightness fits and 230 review lists with
target-level traces. The eight verification fits repeat an existing comparison.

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

The study preflight currently reports a block. The built-in investigation runs a defined sequence. See [the API guide](docs/RESEARCH_API.md) for the separately tested implementation path and the remaining study requirements.

## Verify

```sh
python3 scripts/check_docs.py
PYTHONPATH=src uv run --locked --extra encoder --python 3.13 pytest -q
```

## Audited real TEM baseline

The public NOMAD files are available online. Download and validate them, then run the fixed native L/W benchmark:

```sh
PYTHONPATH=src uv run --locked --extra encoder --python 3.13 python scripts/fetch_nomad_inputs.py
./nomad benchmark --id native01 --data-root .nomad/inputs/nomad
```

For the complete four-method fixed benchmark, pre-stage frozen features and include the encoder arms:

```sh
./nomad prepare-encoder
NOMAD_ENCODER=1 ./nomad benchmark --id native02 \
  --data-root .nomad/inputs/nomad --methods L W E W+E
```

This is the fixed held-out comparison for the research harness. See [encoder verification](docs/progress/frozen-encoder.md)
and [the recovered intent and remaining gaps](docs/progress/intent-and-gaps.md).
