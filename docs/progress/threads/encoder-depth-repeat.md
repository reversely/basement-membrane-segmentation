# Second draw · Which transformer block follows the drawing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=encoder-depth-repeat)

**Supported** · Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

## What would distinguish the explanations?

Block 6 again exceeds both block 9 and block 12 on equal-region Dice and marked-route preference. The small route advantage over block 12 is the most vulnerable prediction.

Retain original W+E block 12 and equally wide block 9. Apply identical final normalization, native channels, linear head and estimator recipe across all arms.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Late vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 35.91% | -1.13 pp | -3.05% | +3.84 pp | -1.64 pp | 3/4 |
| Middle vs late | T28 excluded · Original grid · Draw 2 | 35.91% | 39.05% | +3.14 pp | +8.74% | +6.89 pp | -1.46 pp | 3/4 |
| Middle vs parent | T28 excluded · Original grid · Draw 2 | 37.05% | 39.05% | +2.01 pp | +5.42% | +10.73 pp | -3.10 pp | 3/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Middle vs late | T28 excluded · Original grid · Draw 2 | +4.57 pp | +0.058 pp | +3.99 pp | -1.67 pp |
| Middle vs parent | T28 excluded · Original grid · Draw 2 | +8.72 pp | +2.48 pp | +3.22 pp | +14.37 pp |

[Trial protocol](../experiments/encoder-depth-repeat/protocol.md) · [Matched inputs](../experiments/encoder-depth-repeat/registration.json) · [Measurements](../experiments/encoder-depth-repeat/results.json)

## Next decision

Test a fixed equal-weight average of separately normalized, spatially aligned frozen block 6 and block 12 features before the unchanged linear head. Preserve native feature width, estimator recipe, training pixels and evaluation fields. Compare equal-region Dice, route preference and recall, retaining regional and field results. Evaluate a prespecified threshold sweep to distinguish complementary features from operating-point changes.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Development proposal · encoder-depth-repeat](../literature/agenda.md#method-encoder-depth-repeat)

Reuse existing marked references exclusively. Treat unmarked tissue as unknown. Make no inference about unmarked false positives or generalization to new images.

## Worklog

### Replicate · Which transformer block follows the drawing?

2026-12-17 · 05:24 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth)

Block 6 merits one independent training-pixel draw before combining interventions. Equal-region Dice reached 39.73%, gaining 2.446 percentage points over block 12 and 3.865 over block 9. Route preference improved by 0.257 and 1.925 points respectively, meeting the joint prediction. Dice improved against both comparators in three of four regions and four of eight fields. Recovery improved by 7.737 and 4.265 points, faint reach by 4.500 and 1.427 points, and Q10 by 0.158 and 0.206 hits. These gains justify replication despite the fragile route advantage over block 12. Frozen encoder depth is distinct from the previously tested weighting and head changes.

### Result · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:16 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-result-encoder-depth-repeat)

Middle changed Dice by +2.008 pp against the parent (+5.42% relative) and +3.139 pp against late. Route preference changed by +3.222 pp against the parent and +3.985 pp against late.

### Research · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:16 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-decision-encoder-depth-repeat)

Block 6 replicated the joint prediction on a new training-pixel draw from the same images. Equal-region Dice reached 39.054%, gaining 2.008 percentage points over block 12 and 3.139 over block 9. Route preference rose 3.222 and 3.985 points respectively. Recovery improved by 8.719 and 4.575 points. Dice beat both controls in three of four regions and five of eight fields. The strongest remaining question is whether complementary information across depths can recover lost membrane while retaining these gains. Commission a focused Valency review of capacity-matched multilevel feature fusion.

### Research · Second draw · Which transformer block follows the drawing?

2026-12-17 · 06:17 UTC · Valency review · [Full entry](../cycles/journal.md#model-investigations-review-encoder-depth-repeat)

SAFViT reports that spatially selective fusion improves nucleus segmentation, with gains concentrated in a minority class. The EM study supports frozen-backbone segmentation within individual domains while exposing substantial domain mismatch. Together these motivate testing whether selective fusion can recover locally missed membrane without sacrificing block 6's broader advantage.

## Related questions

- [Which transformer block follows the drawing?](encoder-depth.md)
- [Controlled combinations](interactions.md)
