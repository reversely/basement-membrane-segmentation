# Did overlap move the seam?

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=moving-seam)

**Mixed** · The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

## What would distinguish the explanations?

If overlap repairs stitching discontinuities, the excess score jump at the old join should fall without growing at the added join.

Pair original and overlap logits from the same head at identical positions. Use the other fourteen token phases as controls. Measure the same lines in the unchanged image.

## Observed outcomes

Excess over the other token phases, in logits. The reduction refers to their sum. Each region receives equal weight. No mask changed in this diagnostic.

| Region | Old join before | Old join after | New join before | New join after | Combined reduction |
| --- | --- | --- | --- | --- | --- |
| T01 | 3.227 | 1.426 | -0.012 | 1.504 | 8.85% |
| T24 | 2.567 | 1.051 | -0.011 | 1.110 | 15.45% |
| T32 | 2.842 | 1.225 | 0.000 | 1.175 | 15.56% |
| T40 | 3.288 | 1.454 | -0.005 | 1.407 | 12.86% |
| Mean | 2.981 | 1.289 | -0.007 | 1.299 | 12.98% |

[Source records](../../../artifacts/reports/inner01/grid-interventions.json)

[All fields and controls](../experiments/moving-seam/README.md) · [Protocol](../experiments/moving-seam/protocol.md) · [Registration](../experiments/moving-seam/registration.json) · [Measurements](../experiments/moving-seam/results.json)

![Mean jumps by position in each core](../experiments/moving-seam/phases.svg)

## Next decision

Separate location-specific reliability from the general reduction in score variation. A smoother output does not establish better route choice.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

**Measured** · [Check whether the seam moves when cores overlap](../literature/agenda.md#moving-seam)

The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

## Worklog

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

- [Overlapping encoder tiles](overlap.md)
- [Patch origin and seam errors](grid.md)
- [Which tile prediction is right?](contributors.md)
- [Finding faint stretches for review](retrieval.md)
