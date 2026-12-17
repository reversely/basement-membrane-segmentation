# Local brightness on native features

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=brightness)

**Mixed** · Local scaling improved mean Dice over W in all five searches, with lower recall in every search. Faint-site retention varied by region. Keep the native result separate from its encoder extension.

## What would distinguish the explanations?

Standardizing intensity within a 500 nm neighborhood should improve faint-site reach and reduce the penalty from halved contrast.

Keep W and add either a locally or globally standardized intensity channel. Fit both on the same points and apply the frozen heads to unchanged and half-contrast images.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-local vs W | T01 excluded · Draw 1 | 17.05% | 17.77% | +0.72 pp | +4.24% | +0.82 pp | -3.26 pp | 3/4 |
| B-local vs B-global | T01 excluded · Draw 1 | 17.35% | 17.77% | +0.43 pp | +2.46% | +0.33 pp | -0.96 pp | 3/4 |
| B-local vs W | T24 excluded · Draw 1 | 12.78% | 12.85% | +0.070 pp | +0.55% | +0.092 pp | -2.18 pp | 3/4 |
| B-local vs B-global | T24 excluded · Draw 1 | 11.91% | 12.85% | +0.95 pp | +7.94% | +0.60 pp | -2.05 pp | 2/4 |
| B-local vs W | T28 excluded · Draw 1 | 16.87% | 17.06% | +0.19 pp | +1.15% | +0.20 pp | -0.39 pp | 3/4 |
| B-local vs B-global | T28 excluded · Draw 1 | 16.22% | 17.06% | +0.84 pp | +5.18% | +0.57 pp | +0.26 pp | 3/4 |
| B-local vs W | T32 excluded · Draw 1 | 18.26% | 18.34% | +0.080 pp | +0.44% | +0.056 pp | -0.005 pp | 2/4 |
| B-local vs B-global | T32 excluded · Draw 1 | 17.11% | 18.34% | +1.23 pp | +7.19% | +1.12 pp | -0.52 pp | 3/4 |
| B-local vs W | T40 excluded · Draw 1 | 13.65% | 14.03% | +0.38 pp | +2.82% | +0.29 pp | -0.073 pp | 4/4 |
| B-local vs B-global | T40 excluded · Draw 1 | 12.70% | 14.03% | +1.34 pp | +10.52% | +0.86 pp | -0.87 pp | 2/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| B-local vs W | T01 excluded · Draw 1 | +0.92 pp | +1.92 pp | -3.40 pp | +0.00 pp |
| B-local vs B-global | T01 excluded · Draw 1 | +1.24 pp | +2.02 pp | -1.13 pp | +0.00 pp |
| B-local vs W | T24 excluded · Draw 1 | +0.41 pp | +0.72 pp | -1.70 pp | +6.25 pp |
| B-local vs B-global | T24 excluded · Draw 1 | +1.03 pp | +1.45 pp | -0.52 pp | +4.58 pp |
| B-local vs W | T28 excluded · Draw 1 | +0.68 pp | +2.19 pp | +0.50 pp | +0.00 pp |
| B-local vs B-global | T28 excluded · Draw 1 | +1.98 pp | +3.96 pp | -0.35 pp | -6.25 pp |
| B-local vs W | T32 excluded · Draw 1 | +0.48 pp | +0.64 pp | -0.60 pp | +0.00 pp |
| B-local vs B-global | T32 excluded · Draw 1 | +1.57 pp | +2.03 pp | -0.91 pp | +0.00 pp |
| B-local vs W | T40 excluded · Draw 1 | +0.40 pp | +1.01 pp | +3.15 pp | +0.00 pp |
| B-local vs B-global | T40 excluded · Draw 1 | +1.90 pp | +2.21 pp | +1.46 pp | -1.67 pp |

[inner01 / assessment-evidence.json](../../../artifacts/reports/inner01/assessment-evidence.json)

## Next decision

Require evidence for a change that improves omission errors. A higher Dice from fewer predictions alone cannot explain faint-site robustness.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Measured** · [Test brightness alignment at the encoder input](../literature/agenda.md#encoder-alignment)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

## Worklog

### Checking the source of recognition gains

2026-12-16 · 20:16 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2016-et--checking-the-source-of-recognition-gains)

The evaluator compares low-contrast losses against the same reference normals. A missed location may have a strong response outside the allowed corridor, or the response may have fallen below the area cutoff. Those explanations call for different next experiments.

### Reopening the recall losses

2026-12-16 · 21:02 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2102-et--reopening-the-recall-losses)

The first investigation flagged higher Dice with lower recall and stopped before tracing those losses. Completing that check opened a brightness comparison in all five searches for W. With T40 sealed the same pattern also recurred for W+E against W.

### A small Dice gain with fewer painted pixels recovered

2026-12-16 · 21:15 ET · Result · [Full entry](../research-journal.md#2026-12-16--2115-et--a-small-dice-gain-with-fewer-painted-pixels-recovered)

All 40 native brightness fits finished. Local scaling improved mean development Dice over W in five of five searches. Recall fell in all five. The gain was largest with T01 sealed and smallest with T24 sealed.

### The brightness effect depends on the parent

2026-12-16 · 21:25 ET · Decision · [Full entry](../research-journal.md#2026-12-16--2125-et--the-brightness-effect-depends-on-the-parent)

All 43 field comparisons completed. On the native model, local scaling reached more faint sites than global scaling on untouched images in every search. The advantage under reduced contrast varied. With encoder features, the local channel gave no mean gain in faint reach or retention.

### Did improved reach help a reader?

2026-12-16 · 21:28 ET · Result · [Full entry](../research-journal.md#2026-12-16--2128-et--did-improved-reach-help-a-reader)

The review evaluator scored 86 additional field and method combinations. Across the five overlapping searches W retrieved one faint interval appearance in ten slots per field, local scaling two and global scaling four. With the encoder and T40 sealed the corresponding counts were nine, eight and ten. An improvement in reach with a supplied normal does not guarantee a useful review position.

### Distinguishing narrower masks from lost courses

2026-12-16 · 21:52 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2152-et--distinguishing-narrower-masks-from-lost-courses)

The local brightness channel increased native Dice and reduced recall in all five searches. The next check follows lost painted pixels and sampled sites back to the same locations on the original image. It uses all 43 local-scaling comparisons in inner01, including the separate joint experiment. These are repeated uses of nine fields.

### What happened to the faint sites that left the mask?

2026-12-16 · 21:55 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2155-et--what-happened-to-the-faint-sites-that-left-the-mask)

All 43 field comparisons finished in 156 seconds. Across seven native region comparisons with increased Dice and decreased recall, 91 low-contrast site appearances left the calibrated mask. At both 1% and 2% area, neither W nor the new method had reached any of those sites. At 4%, local scaling reached two. The other 89 stayed outside both methods’ reach.

### The brightness comparison survived independent execution

2026-12-16 · 22:22 ET · Result · [Full entry](../research-journal.md#2026-12-16--2222-et--the-brightness-comparison-survived-independent-execution)

The accepted implementation in inner01 produced exactly the same 12 score arrays, thresholds and masks as the trusted run. The eight verification fits establish that submitted code can reach the evaluator. They add no independent image evidence to the original 48 brightness fits.

### Researching three distinct failure modes with Valency

2026-12-16 · 22:41 ET · Research · [Full entry](../research-journal.md#2026-12-16--2241-et--researching-three-distinct-failure-modes-with-valency)

Three research workers are screening published evidence separately for encoder context, contrast and physical scale, and the use of masks for continuity and measurement. Each area has its own question, bounded public queries and record of exclusions.

### The brightness trial left the encoder input untouched

2026-12-16 · 22:48 ET · Research · [Full entry](../research-journal.md#2026-12-16--2248-et--the-brightness-trial-left-the-encoder-input-untouched)

Nine Valency searches returned 97 hits. The robustness worker screened 82 distinct IDs and retained ten abstracts. The original brightness trial added one channel after extraction. It could test redundancy with learned features, but it could not show whether normalizing the input would change those features.

## Related questions

- [Brightness with the encoder](joint-brightness.md)
- [Pixel pitch versus information loss](sampling.md)
- [Finding faint stretches for review](retrieval.md)
