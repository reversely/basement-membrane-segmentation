# Match training recall · overlap-tanh

[Research map](../research-map.md) · Classifier and optimization · [Open in the dashboard](http://127.0.0.1:8765/research?area=classifier&thread=match-five-nonlinear-head)

**Supported** · Validation Dice 45.43%, +0.317 pp against the matched control (+0.70% relative). Held-out recall changed by -2.961 pp. This is a threshold diagnostic.

## What would distinguish the explanations?

A nonlinear discrimination benefit predicts positive mean Dice gains against both comparators and better route preference at comparable achieved recall, without worse faint reach or longer mean omissions. Disappearing gains favor selectivity. Persistent gaps suggest a separate continuity cost.

Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-tanh with its original overlap-identity control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched-tanh vs overlap-archive | Training recall matched · Five regions | 43.59% | 45.43% | +1.84 pp | +4.23% | +6.10 pp | -1.97 pp | 5/5 |
| matched-tanh vs overlap-identity | Training recall matched · Five regions | 45.21% | 45.43% | +0.22 pp | +0.48% | +4.11 pp | -2.73 pp | 3/5 |
| matched-tanh vs overlap-linear | Training recall matched · Five regions | 43.60% | 45.43% | +1.82 pp | +4.18% | +6.04 pp | -1.94 pp | 4/5 |
| matched-tanh vs overlap-tanh | Training recall matched · Five regions | 45.79% | 45.43% | -0.36 pp | -0.79% | +0.56 pp | -1.47 pp | 2/5 |
| matched-tanh vs matched-identity | Training recall matched · Five regions | 45.11% | 45.43% | +0.32 pp | +0.70% | +4.26 pp | -2.96 pp | 3/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| matched-tanh vs overlap-archive | Training recall matched · Five regions | +3.55 pp | +1.46 pp | +1.44 pp | +16.90 pp |
| matched-tanh vs overlap-identity | Training recall matched · Five regions | +2.05 pp | +0.20 pp | +1.63 pp | +15.56 pp |
| matched-tanh vs overlap-linear | Training recall matched · Five regions | +3.42 pp | +1.51 pp | +1.44 pp | +14.40 pp |
| matched-tanh vs overlap-tanh | Training recall matched · Five regions | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| matched-tanh vs matched-identity | Training recall matched · Five regions | +2.05 pp | +0.20 pp | +1.63 pp | +15.56 pp |

[Trial protocol](../experiments/match-five-nonlinear-head/protocol.md) · [Matched inputs](../experiments/match-five-nonlinear-head/registration.json) · [Measurements](../experiments/match-five-nonlinear-head/results.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-nonlinear-head/review.json)

## Achieved training recall

The common target is the refit at its original training cutoff. Only the cutoffs of the two other arms are eligible to change.

| Held out | Arm | Target | Achieved | Difference | Previous cutoff | Matched cutoff |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | linear | 77.82% | 77.82% | +0.000000 pp | 2.727247 | 2.727247 |
| T01 | identity | 77.82% | 77.82% | +0.000009 pp | 2.701146 | 2.722452 |
| T01 | tanh | 77.82% | 77.82% | -0.000043 pp | 2.529769 | 2.672835 |
| T24 | linear | 72.08% | 72.08% | +0.000000 pp | 2.986288 | 2.986288 |
| T24 | identity | 72.08% | 72.08% | -0.000064 pp | 2.603559 | 2.687943 |
| T24 | tanh | 72.08% | 72.08% | -0.000071 pp | 2.612522 | 2.759818 |
| T28 | linear | 73.52% | 73.52% | +0.000000 pp | 2.936642 | 2.936642 |
| T28 | identity | 73.52% | 73.52% | +0.000109 pp | 2.677299 | 2.662394 |
| T28 | tanh | 73.52% | 73.52% | -0.000045 pp | 2.52782 | 2.659058 |
| T32 | linear | 74.56% | 74.56% | +0.000000 pp | 2.801564 | 2.801564 |
| T32 | identity | 74.56% | 74.56% | +0.000029 pp | 2.636608 | 2.505621 |
| T32 | tanh | 74.56% | 74.56% | -0.000031 pp | 2.595569 | 2.657008 |
| T40 | linear | 75.41% | 75.41% | +0.000000 pp | 2.70695 | 2.70695 |
| T40 | identity | 75.41% | 75.41% | +0.000105 pp | 2.631132 | 2.551866 |
| T40 | tanh | 75.41% | 75.41% | -0.000055 pp | 2.680053 | 2.623544 |

## Validation against the matched control

A training match does not guarantee a match on the held-out field.

| Region | Control recall | Candidate recall | Difference | Dice change | Omission change (nm) |
| --- | --- | --- | --- | --- | --- |
| T01 | 42.21% | 40.47% | -1.73 pp | +1.07 pp | +11.8 |
| T24 | 57.60% | 61.05% | +3.44 pp | +3.04 pp | +139.1 |
| T28 | 42.59% | 38.43% | -4.16 pp | -2.34 pp | +212.5 |
| T32 | 71.08% | 64.99% | -6.08 pp | +1.31 pp | +236.0 |
| T40 | 45.18% | 38.91% | -6.27 pp | -1.49 pp | +127.1 |

## Next decision

Retain · Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

[Screened literature and proposals](../literature/classifier/README.md) · [Screening decisions](../literature/classifier/screening.json)

**Future protocol** · [Training proposal · overlap-tanh](../literature/agenda.md#method-five-nonlinear-head)

Retain · Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

## Worklog

### Match training recall · overlap-tanh

2026-12-17 · 06:06 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-nonlinear-head)

overlap-identity/omission_nm · T24 +140.7 nm, T28 +28.4 nm, T32 +118.0 nm, T40 +120.6 nm

### Research · Match training recall · overlap-tanh

2026-12-17 · 06:07 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-nonlinear-head)

Tanh gained 0.00578 mean Dice against identity, winning three regions, with precision up 0.03544 and recall down 0.01267. Omissions increased in T24, T28, T32 and T40 by approximately 141, 28, 118 and 121 nm. Increased selectivity remains plausible.

### Result · Match training recall · overlap-tanh

2026-12-17 · 06:34 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-nonlinear-head)

Validation Dice 45.43%, +0.317 pp against the matched control (+0.70% relative). Held-out recall changed by -2.961 pp. This is a threshold diagnostic.

### Interpret · Match training recall · overlap-tanh

2026-12-17 · 06:34 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-nonlinear-head)

The fold-specific training recall targets for T01, T24, T28, T32 and T40 were 0.778177, 0.720838, 0.735219, 0.745587 and 0.754068. Absolute residuals were at most 0.00000109 for identity and 0.00000071 for tanh, and zero for refit. Despite this close matching, validation recall fell by 0.02961 against identity and 0.01940 against refit, while precision rose by 0.04262 and 0.06039. Mean Dice improved by 0.00317 and 0.01825 respectively, with three and four regional wins.

### Implementation review · match-five-nonlinear-head

2026-12-17 · 06:45 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-nonlinear-head)

Retain the screened proposal unchanged as a prospective hypothesis. Persistent omissions justify testing whether direct centerline supervision helps. Add unit-weight 1 − mean(p over S) to tanh training, using existing training-drawing skeletons only and skipping empty skeletons. Fixed skeletons may penalize valid displaced routes or encourage excess foreground.

### Reward coverage of each complete training centerline

2026-12-17 · 06:45 UTC · Implementation assigned · [Full entry](../cycles/journal.md#model-investigations-assigned-five-nonlinear-head)

The operator exactly implements the prospective tanh penalty at fixed unit weight. Each update averages 1 − mean sigmoid foreground probability over each nonempty drawing skeleton, giving every eligible drawing equal weight across the complete training batch. Binary skeletons are obtained by thinning original training drawings only. Clean training fields and existing drawings suffice. Persistent omissions motivate this experiment, but the continuity benefit remains untested.

### Reward coverage of each complete training centerline · submitted

2026-12-17 · 06:46 UTC · Source submitted · [Full entry](../cycles/journal.md#model-investigations-submitted-five-nonlinear-head)

An implementation agent submitted a candidate and tests.

### Reward coverage of each complete training centerline · ready to fit

2026-12-17 · 06:46 UTC · Independent checks · [Full entry](../cycles/journal.md#model-investigations-validated-five-nonlinear-head)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

### Reward coverage of each complete training centerline · five regions

2026-12-17 · 06:50 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-fit-five-nonlinear-head)

Direct centerline supervision should shorten mean omissions and improve faint reach and route preference.

### Reward coverage of each complete training centerline · control mismatch

2026-12-17 · 07:14 UTC · Blocked · [Full entry](../cycles/journal.md#model-investigations-layout-failure-five-nonlinear-head)

Raw parent logits did not reproduce on T11.

### Reward coverage of each complete training centerline · reproduce parent layout

2026-12-17 · 07:19 UTC · Controlled inference · [Full entry](../cycles/journal.md#model-investigations-layout-five-nonlinear-head)

Decode all ten committed heads with their original parameter layout.

### Result · Reward coverage of each complete training centerline

2026-12-17 · 07:42 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-outcome-five-nonlinear-head)

46.78% Dice across all five studied regions. +3.191 pp against archived overlap (+7.32% relative). Precision +5.945 pp, recall +1.550 pp. Dice increased in 4 of five regions. +0.986 pp against zero weight (+2.15% relative). Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

### Reward coverage of each complete training centerline · supported

2026-12-17 · 07:42 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-review-five-nonlinear-head)

Longest omission against zero weight · -148.17 nm with equal region weights. The simple mean across nine fields is -158.48 nm. Negative changes mean shorter omissions.

## Related questions

- [Five regions · Does nonlinear feature mixing help?](five-nonlinear-head.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head.md)
- [Reward coverage of each complete training centerline](loss-five-nonlinear-head-layout.md)
