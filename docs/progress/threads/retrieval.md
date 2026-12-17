# Finding faint stretches for review

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=retrieval)

**Mixed** · Changing order could not recover sites absent from the selected pixels. Chain diversity produced no net ten-slot improvement in any search. Overlap also lost a suppressed target on T46.

## What would distinguish the explanations?

Changing the order of the same proposals should recover additional faint intervals within ten review positions.

Keep the mask and proposal pool fixed. Compare score, contrast and chain-diverse ordering at five, ten and twenty positions.

## Observed outcomes

W+E on 220 faint interval appearances at ten positions per image. The three orderings use identical predictions.

| Order | Found | Search loss | Trace loss | Suppressed | Beyond ten |
| --- | --- | --- | --- | --- | --- |
| Contrast | 45 | 77 | 18 | 37 | 43 |
| Score | 47 | 77 | 18 | 34 | 44 |
| Diverse | 44 | 77 | 18 | 38 | 43 |

[Source records](../../../artifacts/reports/inner01/retrieval-evidence.json)

## Next decision

Attribute losses to selection, tracing, suppression or ranking before proposing an intervention. A ranking change cannot improve mask Dice.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Measured** · [Give represented centreline locations equal training weight](../literature/agenda.md#course-weighting)

Course changed Dice by +0.425 pp against the parent (+1.08% relative) and +0.635 pp against permuted. Mean longest missed length changed by -15.4 nm against the parent and -23.1 nm against permutation.

## Worklog

### Evaluating ten review positions per field

2026-12-16 · 20:25 ET · Design · [Full entry](../research-journal.md#2026-12-16--2025-et--evaluating-ten-review-positions-per-field)

Across nine fields the evaluator defined 55 low-contrast target intervals. W+E retrieved 11 of them using contrast order and 11 using score order. A chain-diverse first pass retrieved 10. These are pooled target counts, separate from the field-level Q10 values and the segmentation score.

### Where faint stretches disappear

2026-12-16 · 20:40 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2040-et--where-faint-stretches-disappear)

With W+E, 80 faint targets were close to a valid proposal but lost to suppression or the ten-position budget. Another 77 had no selected pixel nearby. Changing the ranking alone leaves that second group out of reach.

### More review positions crowded out faint targets

2026-12-16 · 20:48 ET · Decision · [Full entry](../research-journal.md#2026-12-16--2048-et--more-review-positions-crowded-out-faint-targets)

Using the image to estimate direction on short chains added 1,592 eligible proposals across 44 field comparisons. Ten-slot retrieval fell from 55 hits to 49. At twenty slots the total rose from 80 to 83. Keep the original ten-slot method.

### Did improved reach help a reader?

2026-12-16 · 21:28 ET · Result · [Full entry](../research-journal.md#2026-12-16--2128-et--did-improved-reach-help-a-reader)

The review evaluator scored 86 additional field and method combinations. Across the five overlapping searches W retrieved one faint interval appearance in ten slots per field, local scaling two and global scaling four. With the encoder and T40 sealed the corresponding counts were nine, eight and ten. An improvement in reach with a supplied normal does not guarantee a useful review position.

### Overlapping tiles lifted Dice while losing routes at seams

2026-12-16 · 21:57 ET · Result · [Full entry](../research-journal.md#2026-12-16--2157-et--overlapping-tiles-lifted-dice-while-losing-routes-at-seams)

With T28 sealed, overlapping W+E cores increased four-region mean Dice from 37.28% to 39.35%, precision from 33.76% to 36.48% and recall from 46.68% to 47.97%. The gain in Dice was 2.07 percentage points. This is a development finding on eight images in inner01. No adaptive outer score has been released.

### Researching three distinct failure modes with Valency

2026-12-16 · 22:41 ET · Research · [Full entry](../research-journal.md#2026-12-16--2241-et--researching-three-distinct-failure-modes-with-valency)

Three research workers are screening published evidence separately for encoder context, contrast and physical scale, and the use of masks for continuity and measurement. Each area has its own question, bounded public queries and record of exclusions.

### Distinguishing lost course from genuine tissue gaps

2026-12-16 · 22:48 ET · Research · [Full entry](../research-journal.md#2026-12-16--2248-et--distinguishing-lost-course-from-genuine-tissue-gaps)

The morphology worker screened 83 distinct IDs across eight searches and retained sixteen abstracts. Human lung observations describe genuine gaps beneath a continuous epithelial layer. That observation undermines a rule that connects every gap. The current drawings cannot establish whether an individual interruption is biological.

### Six literature proposals now have explicit decision criteria

2026-12-16 · 23:18 ET · Review · [Full entry](../research-journal.md#2026-12-16--2318-et--six-literature-proposals-now-have-explicit-decision-criteria)

The three area reviews yielded 223 hits across 21 Valency searches, 167 distinct source IDs and 31 distinct retained IDs. One topology paper was selected for two questions. It counts as two readings and one source. Each of the 21 original response digests matched before adding the first author and the reported date and precision. No query was repeated. The evidence is at abstract level.

## Related questions

- [Orientation on short chains](tracing.md)
- [Overlapping encoder tiles](overlap.md)
- [Smoothing and profile placement](smoothing.md)
