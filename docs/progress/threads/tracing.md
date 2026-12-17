# Orientation on short chains

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=tracing)

**Discard** · The larger proposal pool reduced ten-slot hits from 55 to 49. Twenty-slot hits rose from 80 to 83. Keep the original rule at the ten-slot budget.

## What would distinguish the explanations?

Estimating local orientation from the image should admit useful proposals on short predicted chains.

Keep selected pixels and long chains fixed. Replace only missing short-chain directions with image-based estimates.

## Observed outcomes

Counts over repeated field appearances. The search mask stayed fixed, so the tracing change has no Dice gain.

| Budget | Targets | Original hits | Changed hits | Relative |
| --- | --- | --- | --- | --- |
| Q5 | 293 | 36 | 34 | -5.56% |
| Q10 | 293 | 55 | 49 | -10.91% |
| Q20 | 293 | 80 | 83 | +3.75% |

[Source records](../../../artifacts/reports/inner01/tangents-evidence.json)

## Next decision

Explain which new proposals displaced useful targets before changing orientation again.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Measured** · [Give represented centreline locations equal training weight](../literature/agenda.md#course-weighting)

Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation.

## Worklog

### Where faint stretches disappear

2026-12-16 · 20:40 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2040-et--where-faint-stretches-disappear)

With W+E, 80 faint targets were close to a valid proposal but lost to suppression or the ten-position budget. Another 77 had no selected pixel nearby. Changing the ranking alone leaves that second group out of reach.

### More review positions crowded out faint targets

2026-12-16 · 20:48 ET · Decision · [Full entry](../research-journal.md#2026-12-16--2048-et--more-review-positions-crowded-out-faint-targets)

Using the image to estimate direction on short chains added 1,592 eligible proposals across 44 field comparisons. Ten-slot retrieval fell from 55 hits to 49. At twenty slots the total rose from 80 to 83. Keep the original ten-slot method.

## Related questions

- [Finding faint stretches for review](retrieval.md)
