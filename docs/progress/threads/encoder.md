# Frozen features and local context

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=encoder)

**Retain** · The encoder supplied most of the improvement. Adding W to E helped three fixed regions and hurt two. The original development leaders beat W on a second draw.

## What would distinguish the explanations?

Features learned from images can separate a membrane from similar nearby structures more effectively than local intensity statistics alone.

Fit W, E and W+E on identical coordinates with the same linear classifier and training-only threshold sweep. Check displaced encoder features separately.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E vs W | Fixed benchmark | 16.36% | 40.41% | +24.05 pp | +146.98% | +28.09 pp | +10.65 pp | 5/5 |
| W+E vs W | Fixed benchmark | 16.36% | 41.04% | +24.68 pp | +150.83% | +29.44 pp | +11.60 pp | 5/5 |
| W+E vs E | Fixed benchmark | 40.41% | 41.04% | +0.63 pp | +1.56% | +1.36 pp | +0.95 pp | 3/5 |
| E vs W | T01 excluded · Draw 1 | 17.05% | 36.72% | +19.67 pp | +115.35% | +22.14 pp | +9.54 pp | 4/4 |
| E vs W | T01 excluded · Draw 2 | 17.43% | 36.88% | +19.45 pp | +111.61% | +21.49 pp | +7.33 pp | 4/4 |
| W+E vs W | T24 excluded · Draw 1 | 12.78% | 35.13% | +22.35 pp | +174.89% | +26.43 pp | +5.88 pp | 4/4 |
| W+E vs W | T24 excluded · Draw 2 | 12.80% | 33.74% | +20.94 pp | +163.64% | +24.70 pp | +7.08 pp | 4/4 |
| W+E vs W | T28 excluded · Draw 1 | 16.87% | 37.28% | +20.41 pp | +121.03% | +22.48 pp | +9.26 pp | 4/4 |
| W+E vs W | T28 excluded · Draw 2 | 16.83% | 37.05% | +20.22 pp | +120.18% | +20.92 pp | +12.13 pp | 4/4 |
| W+E vs W | T32 excluded · Draw 1 | 18.26% | 41.01% | +22.75 pp | +124.63% | +31.18 pp | +4.54 pp | 4/4 |
| W+E vs W | T32 excluded · Draw 2 | 18.33% | 42.40% | +24.07 pp | +131.36% | +31.08 pp | +6.35 pp | 4/4 |
| W+E vs W | T40 excluded · Draw 1 | 13.65% | 37.21% | +23.56 pp | +172.67% | +28.80 pp | +5.45 pp | 4/4 |
| W+E vs W | T40 excluded · Draw 2 | 13.74% | 37.93% | +24.19 pp | +176.00% | +27.87 pp | +7.26 pp | 4/4 |

[native02 / results.json](../../../artifacts/reports/native02/results.json) · [inner01 / inner-receipts.json](../../../artifacts/reports/inner01/inner-receipts.json) · [inner01 / confirmation-receipts.json](../../../artifacts/reports/inner01/confirmation-receipts.json)

## Next decision

Check what the native branch contributes once the grid changes. Keep E alone as a control.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

## Worklog

### Adding frozen image features

2026-12-16 · Original benchmark · Result · [Full entry](../research-journal.md#2026-12-16--original-benchmark--adding-frozen-image-features)

The next question was whether image features learned before this study could distinguish the membrane from adjacent dark structures. The encoder-only method E reached 40.41% mean Dice. Concatenating W with E reached 41.04%. The 0.63 percentage point mean difference hides two regional reversals.

### Starting independent regional searches

2026-12-16 · 20:06 ET · Design · [Full entry](../research-journal.md#2026-12-16--2006-et--starting-independent-regional-searches)

Run inner01 reserves a different outer group in each of five searches. Within each search four folds alternate the validation group. L, W, E and W+E use the other three regions for fitting and threshold calibration. The opening comparison therefore requires 80 real fits.

### Completing the 80 development fits

2026-12-16 · 20:28 ET · Result · [Full entry](../research-journal.md#2026-12-16--2028-et--completing-the-80-development-fits)

All five searches completed their four validation folds. W+E led four searches. E alone led the T01 search by just 0.069 percentage points. These are development results, so they cannot establish improvement over the 41.04% held-out benchmark.

### Starting a fresh training draw

2026-12-16 · 20:31 ET · Design · [Full entry](../research-journal.md#2026-12-16--2031-et--starting-a-fresh-training-draw)

The five searches produced five comparison plans. Each leading challenger is being retrained against W using a second sample of the training pixels. This checks whether the direction of the improvement survives a different draw.

### All five challengers beat W on a fresh sample

2026-12-16 · 20:44 ET · Result · [Full entry](../research-journal.md#2026-12-16--2044-et--all-five-challengers-beat-w-on-a-fresh-sample)

The 40 confirmation fits finished. Each challenger beat W in each of its four development regions. Mean Dice gains ranged from 19.45 to 24.19 percentage points. The strongest reproduced five-region benchmark remains W+E at 41.04% Dice.

## Related questions

- [Overlapping encoder tiles](overlap.md)
- [Wider native support](native.md)
- [Brightness with the encoder](joint-brightness.md)
