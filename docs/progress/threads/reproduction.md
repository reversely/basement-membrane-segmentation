# Benchmark and training draws

[Research map](../research-map.md) · Experiment design and execution · [Open in the dashboard](http://127.0.0.1:8765/research?area=harness&thread=reproduction)

**Verified** · The four-method benchmark and its Windows reconstruction are recorded. The adaptive evaluation is still sealed.

## What would distinguish the explanations?

Saved heads, identical training samples and explicit group exclusions allow a fair paired comparison.

Preserve native grids, field hashes, overlap groups and training-only thresholds. Keep the independent second draw distinct from changing the images.

## Next decision

Keep cross-platform reproduction costs separate from new scientific fits. Do not select a method using released exploratory results.

## Worklog

### Establishing the reference

2026-12-16 · Original benchmark · Result · [Full entry](../research-journal.md#2026-12-16--original-benchmark--establishing-the-reference)

Can a model trace the basal lamina across magnifications without losing the course a reader needs to measure? We evaluate both questions against the same human lung TEM fields. Whole-field Dice, precision and recall quantify overlap with the drawing. Route, placement and review measurements help explain why overlap changed.

### Moving the experiment to Windows

2026-12-16 · 19:59 ET · Setup · [Full entry](../research-journal.md#2026-12-16--1959-et--moving-the-experiment-to-windows)

The checkout lacked the original machine’s local data, frozen tokens and full score maps. The first task was to make the same input and model identities verifiable before scoring anything on the new host.

### Reproducing the saved models

2026-12-16 · 20:03 ET · Result · [Full entry](../research-journal.md#2026-12-16--2003-et--reproducing-the-saved-models)

Run transfer01 regenerated 36 field-method predictions from the 20 saved heads. All four mean Dice values matched the original report to two decimal places. The comparison used the saved thresholds and did not spend another fit.

### Starting independent regional searches

2026-12-16 · 20:06 ET · Design · [Full entry](../research-journal.md#2026-12-16--2006-et--starting-independent-regional-searches)

Run inner01 reserves a different outer group in each of five searches. Within each search four folds alternate the validation group. L, W, E and W+E use the other three regions for fitting and threshold calibration. The opening comparison therefore requires 80 real fits.

### Starting a fresh training draw

2026-12-16 · 20:31 ET · Design · [Full entry](../research-journal.md#2026-12-16--2031-et--starting-a-fresh-training-draw)

The five searches produced five comparison plans. Each leading challenger is being retrained against W using a second sample of the training pixels. This checks whether the direction of the improvement survives a different draw.

### All five challengers beat W on a fresh sample

2026-12-16 · 20:44 ET · Result · [Full entry](../research-journal.md#2026-12-16--2044-et--all-five-challengers-beat-w-on-a-fresh-sample)

The 40 confirmation fits finished. Each challenger beat W in each of its four development regions. Mean Dice gains ranged from 19.45 to 24.19 percentage points. The strongest reproduced five-region benchmark remains W+E at 41.04% Dice.

### Comparing one grid change across all five regions

2026-12-16 · 22:28 ET · Design · [Full entry](../research-journal.md#2026-12-16--2228-et--comparing-one-grid-change-across-all-five-regions)

The fixed overlap01 comparison applies the same half-stride recipe to all five archived W+E heads. The decision is whether equal-region mean Dice rises over the original grid. Report precision, recall, recovered and lost painted pixels, and predictions added or removed outside the drawing.

## Related questions

- [Submitted code to measured results](workers.md)
- [Frozen features and local context](encoder.md)
