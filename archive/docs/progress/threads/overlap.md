# Overlapping encoder tiles

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=overlap)

**Retain** · Keep the mask improvement. Reject the explanation that it came from better seam routing. Interior Dice improved about as much as seam Dice, and seam route preference fell.

## What would distinguish the explanations?

Averaging predictions from overlapping cores should reduce errors where cores meet.

Use each original W+E head on both grids. Halve the 224-pixel step and recalibrate the changed map on training regions only.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Overlap vs W+E | T28 excluded · Draw 1 | 37.28% | 39.35% | +2.07 pp | +5.56% | +2.72 pp | +1.29 pp | 3/4 |
| Overlap vs W+E | T28 excluded · Draw 2 | 37.05% | 39.39% | +2.35 pp | +6.33% | +3.63 pp | +0.25 pp | 3/4 |
| Overlap vs W+E | Fixed exploratory | 41.04% | 43.59% | +2.55 pp | +6.20% | +4.58 pp | +0.57 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Overlap vs W+E | T28 excluded · Draw 1 | +4.01 pp | +2.66 pp | -1.18 pp | -3.12 pp |

[inner01 / grid-interventions.json](../../../artifacts/reports/inner01/grid-interventions.json) · [inner01 / grid-repeat.json](../../../artifacts/reports/inner01/grid-repeat.json) · [overlap01 / comparison.json](../../../artifacts/reports/overlap01/comparison.json)

## Next decision

Distinguish the benefit of additional views from the effect of weighting those views. Preserve the field losses and review targets as counterexamples.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

**Measured** · [Check whether the seam moves when cores overlap](../literature/agenda.md#moving-seam)

The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

**Withheld** · [Test the reliability of central versus peripheral core predictions](../literature/agenda.md#core-weighting)

With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

**Measured** · [Compare central and peripheral predictions before blending](../literature/agenda.md#unblended-core-errors)

With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

## Worklog

### Both tile shifts lost seam routes in T32

2026-12-16 · 21:40 ET · Result · [Full entry](../research-journal.md#2026-12-16--2140-et--both-tile-shifts-lost-seam-routes-in-t32)

With T28 sealed, the seven-pixel shift reduced route preference along seams by 5.56 percentage points in T32. The fourteen-pixel shift reduced it by 1.39 points. This was the only region in either search with losses at both shifts. Neither search produced the interior sign reversal needed to authorize averaging shifted maps.

### Overlapping tiles lifted Dice while losing routes at seams

2026-12-16 · 21:57 ET · Result · [Full entry](../research-journal.md#2026-12-16--2157-et--overlapping-tiles-lifted-dice-while-losing-routes-at-seams)

With T28 sealed, overlapping W+E cores increased four-region mean Dice from 37.28% to 39.35%, precision from 33.76% to 36.48% and recall from 46.68% to 47.97%. The gain in Dice was 2.07 percentage points. This is a development finding on eight images in inner01. No adaptive outer score has been released.

### Overlap improved seven images on the second training draw

2026-12-16 · 22:25 ET · Result · [Full entry](../research-journal.md#2026-12-16--2225-et--overlap-improved-seven-images-on-the-second-training-draw)

With T28 excluded from inner01, mean Dice rose from 37.05% to 39.39% on the second draw. The gain was 2.35 percentage points, or 6.33% relative to the original grid. Precision rose 3.63 points and recall rose 0.25. The first draw gained 2.07 points.

### Comparing one grid change across all five regions

2026-12-16 · 22:28 ET · Design · [Full entry](../research-journal.md#2026-12-16--2228-et--comparing-one-grid-change-across-all-five-regions)

The fixed overlap01 comparison applies the same half-stride recipe to all five archived W+E heads. The decision is whether equal-region mean Dice rises over the original grid. Report precision, recall, recovered and lost painted pixels, and predictions added or removed outside the drawing.

### Overlap raised five-region Dice to 43.59%

2026-12-16 · 22:32 ET · Result · [Full entry](../research-journal.md#2026-12-16--2232-et--overlap-raised-five-region-dice-to-4359)

In overlap01 the same five W+E heads went from 41.04% to 43.59% Dice. The increase was 2.55 percentage points, or 6.20% relative. Precision went from 40.07% to 44.64% and recall from 50.17% to 50.74%. Each region receives equal weight.

### Researching three distinct failure modes with Valency

2026-12-16 · 22:41 ET · Research · [Full entry](../research-journal.md#2026-12-16--2241-et--researching-three-distinct-failure-modes-with-valency)

Three research workers are screening published evidence separately for encoder context, contrast and physical scale, and the use of masks for continuity and measurement. Each area has its own question, bounded public queries and record of exclusions.

### Separating a border artifact from a wrong turn

2026-12-16 · 22:44 ET · Research · [Full entry](../research-journal.md#2026-12-16--2244-et--separating-a-border-artifact-from-a-wrong-turn)

The context worker screened 28 Valency IDs from four searches. Six abstracts informed the research map. The first development draw gained 2.04 Dice points in seam bands and 2.05 in the interior. Route preference lost 1.57 points at seams and gained 0.18 inside. Those endpoint differences make it important to ask whether an actual discontinuity follows the grid.

### Linking the worklog to the masks and evidence

2026-12-16 · 22:59 ET · Result · [Full entry](../research-journal.md#2026-12-16--2259-et--linking-the-worklog-to-the-masks-and-evidence)

The browser now groups journal entries by question while preserving their time order. Each thread connects a prediction, control and decision to the measured results. The research view exposes exact Valency searches, included records and exclusion reasons. A proposal links to its supporting papers and remains separate from completed results.

### Six literature proposals now have explicit decision criteria

2026-12-16 · 23:18 ET · Review · [Full entry](../research-journal.md#2026-12-16--2318-et--six-literature-proposals-now-have-explicit-decision-criteria)

The three area reviews yielded 223 hits across 21 Valency searches, 167 distinct source IDs and 31 distinct retained IDs. One topology paper was selected for two questions. It counts as two readings and one source. Each of the 21 original response digests matched before adding the first author and the reported date and precision. No query was repeated. The evidence is at abstract level.

### Freeze the moving-seam test before measuring the maps

2026-12-16 · 23:23 ET · Registration · [Full entry](../research-journal.md#2026-12-16--2323-et--freeze-the-moving-seam-test-before-measuring-the-maps)

Commit 3183043 froze the first context proposal, its input digests, measurement code and competing interpretations. The question came from the discrepancy between better masks and worse seam route preference. The preceding Dice and route measurements were already known. The logit discontinuities were unmeasured at registration.

### Overlap redistributed a discontinuity in all eight images

2026-12-16 · 23:24 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2324-et--overlap-redistributed-a-discontinuity-in-all-eight-images)

Across the four development regions the excess jump at each original core edge fell from 2.981 to 1.289 logits. At the new join 112 pixels away it rose from −0.007 to 1.299. Their sum fell from 2.974 to 2.588, a 12.98% reduction. The same partial redistribution occurred in all eight fields and in both axis averages. This is a change in score continuity. It contributes no new Dice result.

### Check which prediction is right before changing the blend

2026-12-16 · 23:32 ET · Review · [Full entry](../research-journal.md#2026-12-16--2332-et--check-which-prediction-is-right-before-changing-the-blend)

The fourteen reference phases lost 13.78% of their average jump. This comparison was made after registration. The 12.98% reduction in the sum of both seam excesses therefore offers little support for attributing the whole improvement to seam repair. A single-pixel comparison of the contributing views can test whether predictions nearer a core center agree more often with the drawing.

### Central predictions lost marked coverage in every development region

2026-12-16 · 23:41 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2341-et--central-predictions-lost-marked-coverage-in-every-development-region)

Commit f2ce46a froze the contributor comparison and conditional weighting branch. The harness projected each stored view, recovered the original uniform logit arrays exactly on all eight images and sealed the views before comparing predictions against the drawings. Every pair shared a pixel, head, original training threshold, orthogonal origin and native feature term.

## Related questions

- [Did overlap move the seam?](moving-seam.md)
- [Patch origin and seam errors](grid.md)
- [Frozen features and local context](encoder.md)
- [Finding faint stretches for review](retrieval.md)
