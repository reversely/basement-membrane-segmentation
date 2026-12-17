# Controlled combinations

[Research map](../research-map.md) · Experiment design and execution · [Open in the dashboard](http://127.0.0.1:8765/research?area=harness&thread=interactions)

**Measured** · Brightness failed to add to the encoder. The Dice gain from course weighting was 0.074 points larger on overlapping tiles than on the original grid, or 0.173 points larger relative to shuffled weights.

## What would distinguish the explanations?

Two useful changes may add different information. Their combination should improve on each single change.

Register a common parent, A, B and A+B on the same training draws and fields. Compare the combination with both singles and subtract their additive expectation.

## Next decision

Repeat the paired comparison on a fresh coordinate draw before interpreting this small difference.

## Worklog

### Pausing a combination study before training

2026-12-16 · 22:37 ET · Paused · [Full entry](../research-journal.md#2026-12-16--2237-et--pausing-a-combination-study-before-training)

The next proposed comparison crosses encoder features and local brightness, with global normalization as a control. Overlapping cores apply only to heads containing the encoder. The planned common parents let us measure what a combined procedure adds over each single change.

### Researching three distinct failure modes with Valency

2026-12-16 · 22:41 ET · Research · [Full entry](../research-journal.md#2026-12-16--2241-et--researching-three-distinct-failure-modes-with-valency)

Three research workers are screening published evidence separately for encoder context, contrast and physical scale, and the use of masks for continuity and measurement. Each area has its own question, bounded public queries and record of exclusions.

### One attached workspace for research and monitoring

2026-12-16 · 22:50 ET · Setup · [Full entry](../research-journal.md#2026-12-16--2250-et--one-attached-workspace-for-research-and-monitoring)

The Windows launcher now uses the installed psmux client. Overview shows the current research decision, the fixed comparison and activity by area. Research shows the number of records screened, Journal shows recent decisions and Monitor serves the dashboard. Reopening the workspace reused the attached client.

### Linking the worklog to the masks and evidence

2026-12-16 · 22:59 ET · Result · [Full entry](../research-journal.md#2026-12-16--2259-et--linking-the-worklog-to-the-masks-and-evidence)

The browser now groups journal entries by question while preserving their time order. Each thread connects a prediction, control and decision to the measured results. The research view exposes exact Valency searches, included records and exclusion reasons. A proposal links to its supporting papers and remains separate from completed results.

### The local brightness gain shrank by 0.421 points with the encoder

2026-12-16 · 23:06 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2306-et--the-local-brightness-gain-shrank-by-0421-points-with-the-encoder)

One existing development search contains all six matched arms. With T40 excluded, W scored 13.647% and local brightness scored 14.032%. W+E scored 37.211% and its local variant scored 37.175%. The relative effect of adding the local channel went from +2.820% to −0.097%. The absolute interaction was −0.421 percentage points.

### The attached workspace now records commands after they finish

2026-12-16 · 23:14 ET · Operations · [Full entry](../research-journal.md#2026-12-16--2314-et--the-attached-workspace-now-records-commands-after-they-finish)

The operator can leave a finite command in the repository’s psmux session and continue reading evidence. The new Jobs window keeps the command scope, progress, elapsed time and exit status visible when a short-lived job pane closes. The dashboard reads the same status records. Raw arguments and output remain local.

### Check which prediction is right before changing the blend

2026-12-16 · 23:32 ET · Review · [Full entry](../research-journal.md#2026-12-16--2332-et--check-which-prediction-is-right-before-changing-the-blend)

The fourteen reference phases lost 13.78% of their average jump. This comparison was made after registration. The 12.98% reduction in the sum of both seam excesses therefore offers little support for attributing the whole improvement to seam repair. A single-pixel comparison of the contributing views can test whether predictions nearer a core center agree more often with the drawing.

### Start two matched training comparisons

2026-12-16 · 23:44 ET · Training · [Full entry](../research-journal.md#2026-12-16--2344-et--start-two-matched-training-comparisons)

Commit e4d06d6 fixed two exploratory protocols before either trial started. With T40 excluded, compare a training-region histogram reference with affine scaling and unchanged encoder input. The two altered arms require 56 field encodings, eight matched fits and fourteen predictions. Only the frozen encoder sees the intensity change. Clipping and merged gray levels are retained in every transformation record.

### Course weighting helped on average and lengthened one region's gaps

2026-12-16 · 23:53 ET · Result · [Full entry](../research-journal.md#2026-12-16--2353-et--course-weighting-helped-on-average-and-lengthened-one-regions-gaps)

With T28 excluded, eight fits completed on the original training draw. On the overlapping grid, Dice rose from 39.354% to 39.780% (+0.425 points, +1.08% relative). The gain over the shuffled weights was 0.635 points. Versus uniform weights, precision fell 0.038 points and recall increased 0.879 points. Mean longest omission fell 15.4 nm relative to uniform weights and 23.1 nm relative to shuffled weights. Both registered checks passed.

### Identify interactions · joint-t28-0

2026-12-17 · 05:38 UTC · Interaction design · [Full entry](../cycles/journal.md#plan-joint-t28-0)

Skeleton-location weighting and intermediate features are promising complements. Weighting primarily improves recall (+0.00719), while intermediate features primarily improve precision (+0.09691). In the region where intermediate features lose the most recall (−0.17222), weighting independently recovers recall (+0.01218). Their combination could preserve spatial coverage while improving discrimination.

### Screen the interaction evidence · joint-t28-0

2026-12-17 · 05:38 UTC · Valency review · [Full entry](../cycles/journal.md#evidence-joint-t28-0)

All four candidates improve aggregate Dice over both parent and matched control. The tanh head is the strongest observed single against the parent (+0.03201), although its advantage over identity is only +0.00488. Intermediate features and tanh both sacrifice recall in region four. Skeleton weighting improves recall there, while hard examples show mixed regional effects.

### Result · Which changes work together? · T28 excluded

2026-12-17 · 06:15 UTC · Measured result · [Full entry](../cycles/journal.md#result-joint-t28-0)

The full combination changed Dice by +0.947 pp against head. 7 combinations beat the strongest single and every immediate subset.

### Combination eligibility · joint-t28-0

2026-12-17 · 06:15 UTC · Eligibility · [Full entry](../cycles/journal.md#transfer-screen-joint-t28-0)

examples-head gained at least +0.547 pp against the best single and each one-factor removal.

### Interpret the interactions · joint-t28-0

2026-12-17 · 06:15 UTC · Investigator · [Full entry](../cycles/journal.md#report-joint-t28-0)

The primary course-depth-examples-head achieved the highest Dice (0.414277), beating head, the best single (0.404807), by 0.009470. Precision increased by 0.058893 and recall decreased by 0.001501. All four additions were positive, with head contributing most (+0.012734), followed by examples (+0.006635), depth (+0.003559) and course (+0.001543). These are descriptive results without uncertainty estimates.

## Related questions

- [Overlapping encoder tiles](overlap.md)
- [Does the encoder change the brightness effect?](interaction.md)
- [Recover long missed stretches](course-weighting.md)
- [Submitted code to measured results](workers.md)
- [Which changes work together? · T28 excluded](joint-t28-0.md)
- [Five regions · Which combinations transfer?](five-joint-t28-0.md)
