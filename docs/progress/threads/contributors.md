# Which tile prediction is right?

[Research map](../research-map.md) · Image context and tiling · [Open in the dashboard](http://127.0.0.1:8765/research?area=context&thread=contributors)

**Mixed** · With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

## What would distinguish the explanations?

If central predictions are generally more reliable, they will cover more of the drawing without adding unmarked pixels or reduce extra predictions without losing marked coverage.

Use the same pixel, native features, frozen W+E head and training cutoff. Match adjacent tiles on one axis. Report contained and reflected inputs separately.

[Trial protocol](../experiments/unblended-core-errors/protocol.md) · [Matched inputs](../experiments/unblended-core-errors/registration.json) · [Measurements](../experiments/unblended-core-errors/results.json)

## Observed outcomes

Center relative to edge. Positive values mean more marked tissue recovered or fewer unmarked predictions. These are class rates. No new mask was selected.

| Input pairs | Region | Marked coverage | Unmarked avoided | Result |
| --- | --- | --- | --- | --- |
| All | T01 | -2.229 pp | +0.227 pp | trade-off |
| All | T24 | -1.880 pp | +0.184 pp | trade-off |
| All | T32 | -2.425 pp | +0.323 pp | trade-off |
| All | T40 | -1.919 pp | +0.339 pp | trade-off |
| All | Mean | -2.113 pp | +0.268 pp | trade-off |
| Contained | T01 | -3.314 pp | +0.296 pp | trade-off |
| Contained | T24 | -1.481 pp | +0.258 pp | trade-off |
| Contained | T32 | -2.093 pp | +0.241 pp | trade-off |
| Contained | T40 | -2.448 pp | +0.422 pp | trade-off |
| Contained | Mean | -2.334 pp | +0.304 pp | trade-off |
| Reflected | T01 | +1.651 pp | +0.050 pp | center |
| Reflected | T24 | -3.829 pp | +0.023 pp | trade-off |
| Reflected | T32 | -7.611 pp | +0.480 pp | trade-off |
| Reflected | T40 | +0.694 pp | +0.148 pp | center |
| Reflected | Mean | -2.274 pp | +0.175 pp | trade-off |

[Source records](../../../artifacts/reports/inner01/grid-interventions.json)

## Next decision

Retain the uniform parent for comparison. A change in the amount predicted is distinct from a change in how well the model ranks tissue.

[Screened literature and proposals](../literature/context/README.md) · [Screening decisions](../literature/context/screening.json)

**Measured** · [Compare central and peripheral predictions before blending](../literature/agenda.md#unblended-core-errors)

With T28 excluded, central predictions lost 2.11 percentage points of marked coverage and removed 0.27 points of unmarked predictions. All four regions showed a trade-off, even without reflected inputs. The controller withheld both weighting arms.

## Worklog

### Central predictions lost marked coverage in every development region

2026-12-16 · 23:41 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2341-et--central-predictions-lost-marked-coverage-in-every-development-region)

Commit f2ce46a froze the contributor comparison and conditional weighting branch. The harness projected each stored view, recovered the original uniform logit arrays exactly on all eight images and sealed the views before comparing predictions against the drawings. Every pair shared a pixel, head, original training threshold, orthogonal origin and native feature term.

## Related questions

- [Did overlap move the seam?](moving-seam.md)
- [Overlapping encoder tiles](overlap.md)
- [Recover long missed stretches](course-weighting.md)
