# INTERPLANE

*Automated basement membrane segmentation and cross-modal morphometry through virtual sectioning.*

> Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?

**[Read the methodology](docs/INTERPLANE.md)** · [Evidence map](docs/progress/maps/interplane.md) · [Eight source studies](docs/progress/maps/interplane-literature.md) · [Live dashboard](http://127.0.0.1:8765/) · [Microscopy](http://127.0.0.1:8765/microscopy)

We study the basal lamina in human lung. A model first locates the membrane.
Native greyscale profiles then provide evidence for its two edges. A drawing can
test whether the model found the right course. Different brush widths limit
what it can tell us about physical thickness.

**What can a virtual section predict?** Set aside a TEM interval. Use only
the surrounding morphology to retrieve virtual sections of serial SBF-SEM
surfaces. Freeze the prediction before examining the interval. Compare it
with interpolation, TEM-only examples and the original image model.
Preserve the acquired segmentation, the geometric prediction and any
image-supported revision separately. An unexplained gap is a finding to
inspect, never an instruction to close it.

## Evidence so far

The [first hidden-interval study](docs/progress/microscopy-interplane.md)
found **no improvement from serial guidance**. On 36 selected TEM windows,
the image mask scored 42.42% pooled Dice and its guided revision scored
42.39%. Geometry alone scored 6.73% against 5.39% for interpolation.
Only five windows contained marked pixels. None of the four automatic
serial traces that reached the marked face touched its drawing.

The [hidden-window ranking study](docs/progress/maps/context-ranking-result.md)
kept those candidate locations and changed their order. With the same
four reviews per field, averaging two encoder depths found **20 marked
windows out of 36**, up from five. All five regions improved. Block 12
alone reached 21. [Inspect the deciding window](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking&field=T46&arm=final&window=826-428#selectionEvidence).
This measures how often a reviewer sees a drawn course. The conditional
segmentation comparison above remains unchanged.

The [serial recognition study](docs/progress/maps/serial-transfer-result.md)
measured **0% Dice** for the registered frozen TEM transfer on the
single marked SBF-SEM face. This limits automatic reconstruction from
that model. A single drawing cannot validate a 3D surface or physical
thickness.

Open the [original challenge brief](http://127.0.0.1:8765/challenge) for the organizers’
instructions, micrograph and acquisition tables. The [study inputs](http://127.0.0.1:8765/challenge#study)
show the calibration recorded for each local field. Select any marked field
to inspect its masks. Use [Microscopy](http://127.0.0.1:8765/microscopy)
for TEM and SBF-SEM acquisition views.

**[Five-region results](docs/progress/five-region.md)** · Overlapping encoder tiles
raised equal-region Dice from **41.04% to 43.59%** on the nine original images.
The [registered centerline comparison](docs/progress/threads/centerline-joint-t28-0.md)
reached **48.81% Dice**, **54.61% precision** and **53.23% recall**.
That is a 5.22 point gain over archived overlap (11.98% relative).
The [48.40% parent](docs/progress/threads/five-joint-t28-0.md) uses block 6
of the frozen encoder, a nonlinear classifier, weights along the drawing
and extra weight on difficult unmarked examples. Adding supervision along
the centerline gained 0.41 points overall. Only T28 and T40 improved
against this parent. T40 still lost 2.76 points against archived overlap.

The [interaction analysis](docs/progress/maps/classifier.md) measures how
the penalty's contribution changed across six combinations. The
[five-draw replication](docs/progress/maps/replication-fit.md) measured
the simpler classifier separately. Against equal-count painted support,
the mean longest gap shortened by 59.18 nm and Dice rose 0.87 points.
The [two-depth study](docs/progress/threads/five-split-depth.md) improved
all five regions with a split 16-unit head, reaching **51.77% Dice**.
The split lost to its strongest control, an equal average of two existing
heads at **52.30%**. Against the 48.81% parent, the split gained 2.97
points (+6.08% relative) and increased the longest missed length by
131 nm on average. [Spatial ranking](docs/progress/maps/ranking-result.md)
fell to **48.55%**. Neither change qualified for a combination under the
[registered rule](docs/progress/cycles/shared-readouts/protocol.md).

The [straight-path correction](docs/progress/maps/directional-gaps-result.md)
reached 52.30432%, just 0.00047 points above the frozen average on
overlap. Intensity alone recovered the same two chain pixels. No region
had a shorter omission. The latest [orientation test](docs/progress/threads/five-axis-exchange.md)
asks whether averaging two views of the same tissue improves recognition.
The [route census](docs/progress/threads/curved-route-opportunity.md)
asks whether a choice of bends can reach different missing marks.
Follow the [live queue](http://127.0.0.1:8765/) for progress.
All these scores are exploratory. An external ranking and the adaptive
procedure's final score are both unknown.

Start with the [research map](docs/progress/research-map.md) to follow a
question, inspect the [field results](artifacts/reports/overlap01/report.md)
or review the [Valency evidence](docs/progress/literature/README.md).
The [area diagrams](docs/progress/maps/README.md) cover the route from raw
images through the model to review and measurement. The [controller journal](docs/progress/cycles/journal.md)
shows which investigator received each result and what ran next.

In four-region development comparisons, [changing the classifier](docs/progress/threads/nonlinear-head.md)
gained 3.201 Dice points over the original head and [reading an earlier transformer block](docs/progress/threads/encoder-depth.md)
gained 2.446. Their effects may overlap. The [five-region rule](docs/progress/cycles/model-investigations/five-region.md)
commissions a common comparison for every candidate that beats both controls.
Use the [live workspace](http://127.0.0.1:8765/) to see the active jobs and
the [operating guide](docs/handoff/OPERATIONS.md) to resume a study.

## What can the research API do today?

**The controller runs score-driven investigations.** After a full measurement,
an area investigator cites the evidence, explains a counterexample and chooses
among admissible next steps. The controller registers and runs the matched
work. Separate rules commission the [common five-region comparison](docs/progress/cycles/model-investigations/five-region.md)
and [combination studies](docs/progress/cycles/model-investigations/combinations.md).
Novel code submissions and the sealed adaptive search have separate requirements.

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

This verifies one implementation path. The scored investigation loop has
separately launched bounded Codex reviewers and registered numeric follow-ups.
Two external agents submitted objectives for fixed comparisons on Windows.
The [live adaptive study](docs/progress/maps/live-study.md) uses the default
built-in operators. The controller grants isolated work, evaluates all four
development regions and records what qualified for the next comparison.
The five decisions and the outer score are still pending.

[Research API guide](docs/RESEARCH_API.md) explains the four calls, their
permissions, the two databases and how to inspect that run.
[Current results](docs/handoff/CURRENT.md) separate software verification
from scientific findings. [Next work](docs/handoff/NEXT.md) lists open requirements.

## What has improved?

| Comparison | Measured result | Interpretation |
|---|---|---|
| Original benchmark on five held-out groups | W+E achieved 41.04% mean Dice | Strongest of the original four methods |
| Overlap with T28 excluded | 37.28% to 39.35% on draw one, 37.05% to 39.39% on draw two | Same four validation regions. Preference for marked routes near seams declined |
| Fixed overlap comparison on all five groups | 41.04% to 43.59% | Same frozen heads. Precision rose 4.58 points and recall rose 0.57 points |
| Course weighting on overlap | 43.59% to 44.20% | Four regions improved. Route preference fell 1.68 points |
| Nonlinear classifier on overlap | 43.59% to 45.79% | Four regions improved. T40 lost 0.57 points. The longest missed stretch grew in six images |
| Centerline penalty with the same classifier | 45.79% to 46.78% | Against zero weight, mean longest omission fell by 148.17 nm with equal region weights. It grew in three fields |
| Centerline penalty on the four-way model | 48.40% to 48.81% | Two of five regions gained Dice. The effect was smaller than on the simpler classifier |
| Locked adaptive procedure | No released score | Five search decisions remain outstanding |

W uses local image statistics. E uses the frozen DINOv2 encoder. W+E combines
them. The original benchmark and fixed overlap use the same folds. Development
comparisons with T28 excluded use fewer images and different training sets.

## Run and inspect the project

For a researcher and an agent working on the same images, open the
[investigation desk](docs/INVESTIGATION_DESK.md) with
`.\interplane.cmd microscopy studio --open` on Windows or
`./interplane microscopy studio --open` on Unix. The desk includes
native W inference, a local policy, optional Claude tool calls and a
shared record of operations, edits and branches.

Start with the [handover](docs/handoff/README.md), [Windows reproduction
guide](docs/progress/windows-reproduction.md) and
[commands](docs/handoff/OPERATIONS.md). The [worklog](docs/progress/research-journal.md)
records the questions, results and counterexamples in order.
[Development evidence](artifacts/reports/inner01/) covers 80 first-draw fits,
40 fixed second-draw fits, 48 brightness fits and 230 review lists with
target-level traces. The eight verification fits repeat an existing comparison.

On Windows, open the headed psmux workspace with one command. The same
command reconnects to the repository session. The dashboard also works
with just the committed evidence. Full image layers require local inputs.

```powershell
.\interplane.cmd desk --open
```

The [overview](http://127.0.0.1:8765/) shows progress and recent findings.
The [research map](http://127.0.0.1:8765/research) connects measured outcomes,
screened papers, counterexamples and proposed tests. The
[worklog](http://127.0.0.1:8765/journal) filters by thread and stage.
The [monitor](http://127.0.0.1:8765/monitor) opens the challenge, paired outcomes,
image overlays and ranked review locations. A fresh clone has the written
evidence. Regenerate the score maps for interactive image inspection.

## Study profile

```sh
INTERPLANE_DATA_ROOT="$(./interplane paths data)"
./interplane preflight --profile study --data-root "$INTERPLANE_DATA_ROOT"
./interplane plan --profile study --data-root "$INTERPLANE_DATA_ROOT"
```

The study requires a timing receipt for the installed build. The
[operator guide](docs/handoff/OPERATIONS.md#follow-the-adaptive-study)
describes measurement, launch and recovery. The built-in study has begun
on Windows. A coding backend must independently pass the capability check.

## Verify

```sh
python3 scripts/check_docs.py
PYTHONPATH=src uv run --locked --extra encoder --python 3.13 pytest -q
```

## Audited real TEM baseline

Download and validate the public lung acquisitions, then run the fixed native L/W benchmark.

```sh
PYTHONPATH=src uv run --locked --extra encoder --python 3.13 python scripts/fetch_inputs.py
./interplane benchmark --id native01 --data-root "$(./interplane paths data)"
```

For the complete four-method fixed benchmark, pre-stage frozen features and include the encoder arms:

```sh
./interplane prepare-encoder
INTERPLANE_ENCODER=1 ./interplane benchmark --id native02 \
  --data-root "$(./interplane paths data)" --methods L W E W+E
```

This is the fixed held-out comparison for the research harness. See [encoder verification](docs/progress/frozen-encoder.md)
and [the recovered intent and remaining gaps](docs/progress/intent-and-gaps.md).
