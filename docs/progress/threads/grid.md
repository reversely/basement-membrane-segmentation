# Patch origin and seam errors

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=grid)

**Mixed** · Only T32 with T28 excluded lost seam preference under both translations. This opened the overlap test. The evidence did not support averaging the half-token shift.

## What would distinguish the explanations?

If the encoder grid influences which route is preferred, shifting the origin should change the result even with frozen weights.

Compare the original origin with translations of seven and fourteen native pixels. Map back to the same coordinates. Separate the interior from a one-token seam band.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E shifted 14 px vs original | T01 excluded · Frozen cutoff | 36.72% | 35.93% | -0.79 pp | -2.16% | -0.093 pp | -2.24 pp | 2/4 |
| E shifted 7 px vs original | T01 excluded · Frozen cutoff | 36.72% | 36.19% | -0.53 pp | -1.44% | -0.59 pp | -1.14 pp | 2/4 |
| W+E shifted 14 px vs original | T01 excluded · Frozen cutoff | 36.65% | 35.75% | -0.90 pp | -2.46% | -0.087 pp | -1.97 pp | 2/4 |
| W+E shifted 7 px vs original | T01 excluded · Frozen cutoff | 36.65% | 36.30% | -0.35 pp | -0.94% | -0.059 pp | -0.85 pp | 2/4 |
| E shifted 14 px vs original | T28 excluded · Frozen cutoff | 36.54% | 35.83% | -0.71 pp | -1.95% | +0.55 pp | -1.62 pp | 2/4 |
| E shifted 7 px vs original | T28 excluded · Frozen cutoff | 36.54% | 36.18% | -0.36 pp | -0.99% | +0.70 pp | +0.64 pp | 1/4 |
| W+E shifted 14 px vs original | T28 excluded · Frozen cutoff | 37.28% | 36.58% | -0.70 pp | -1.87% | +0.47 pp | -1.53 pp | 2/4 |
| W+E shifted 7 px vs original | T28 excluded · Frozen cutoff | 37.28% | 37.12% | -0.16 pp | -0.43% | +1.16 pp | +0.61 pp | 2/4 |

[inner01 / grid-evidence.json](../../../artifacts/reports/inner01/grid-evidence.json)

## Next decision

Keep patch origin, visible context and spatial blending distinct when interpreting the next test.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

**Measured** · [Check whether the seam moves when cores overlap](../literature/agenda.md#moving-seam)

The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

**Withheld** · [Test the reliability of central versus peripheral core predictions](../literature/agenda.md#core-weighting)

With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

**Measured** · [Compare central and peripheral predictions before blending](../literature/agenda.md#unblended-core-errors)

With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

## Worklog

### Separating token alignment from tile context

2026-12-16 · 21:29 ET · Design · [Full entry](../research-journal.md#2026-12-16--2129-et--separating-token-alignment-from-tile-context)

With T01 sealed, W+E gained recovery and faint reach in T40 while retrieval in ten slots fell 12.5 points against W. With T28 sealed, W+E gained both coverage measures in T40 while route preference fell 2.37 points. These are two separate one-region signals. Each permits a frozen within-image probe.

### Both tile shifts lost seam routes in T32

2026-12-16 · 21:40 ET · Result · [Full entry](../research-journal.md#2026-12-16--2140-et--both-tile-shifts-lost-seam-routes-in-t32)

With T28 sealed, the seven-pixel shift reduced route preference along seams by 5.56 percentage points in T32. The fourteen-pixel shift reduced it by 1.39 points. This was the only region in either search with losses at both shifts. Neither search produced the interior sign reversal needed to authorize averaging shifted maps.

### Overlapping tiles lifted Dice while losing routes at seams

2026-12-16 · 21:57 ET · Result · [Full entry](../research-journal.md#2026-12-16--2157-et--overlapping-tiles-lifted-dice-while-losing-routes-at-seams)

With T28 sealed, overlapping W+E cores increased four-region mean Dice from 37.28% to 39.35%, precision from 33.76% to 36.48% and recall from 46.68% to 47.97%. The gain in Dice was 2.07 percentage points. This is a development finding on eight images in inner01. No adaptive outer score has been released.

### Separating a border artifact from a wrong turn

2026-12-16 · 22:44 ET · Research · [Full entry](../research-journal.md#2026-12-16--2244-et--separating-a-border-artifact-from-a-wrong-turn)

The context worker screened 28 Valency IDs from four searches. Six abstracts informed the research map. The first development draw gained 2.04 Dice points in seam bands and 2.05 in the interior. Route preference lost 1.57 points at seams and gained 0.18 inside. Those endpoint differences make it important to ask whether an actual discontinuity follows the grid.

### Freeze the moving-seam test before measuring the maps

2026-12-16 · 23:23 ET · Registration · [Full entry](../research-journal.md#2026-12-16--2323-et--freeze-the-moving-seam-test-before-measuring-the-maps)

Commit 3183043 froze the first context proposal, its input digests, measurement code and competing interpretations. The question came from the discrepancy between better masks and worse seam route preference. The preceding Dice and route measurements were already known. The logit discontinuities were unmeasured at registration.

### Overlap redistributed a discontinuity in all eight images

2026-12-16 · 23:24 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2324-et--overlap-redistributed-a-discontinuity-in-all-eight-images)

Across the four development regions the excess jump at each original core edge fell from 2.981 to 1.289 logits. At the new join 112 pixels away it rose from −0.007 to 1.299. Their sum fell from 2.974 to 2.588, a 12.98% reduction. The same partial redistribution occurred in all eight fields and in both axis averages. This is a change in score continuity. It contributes no new Dice result.

## Related questions

- [Overlapping encoder tiles](overlap.md)
- [Did overlap move the seam?](moving-seam.md)
- [Pixel pitch versus information loss](sampling.md)
