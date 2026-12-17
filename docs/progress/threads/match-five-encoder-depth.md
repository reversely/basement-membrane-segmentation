# Match training recall · overlap-middle

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=match-five-encoder-depth)

**Supported** · Validation Dice 45.71%, +1.609 pp against the matched control (+3.65% relative). Held-out recall changed by +2.917 pp. This is a threshold diagnostic.

## What would distinguish the explanations?

Middle retains positive mean paired validation Dice gains against late and the fresh logistic refit, with higher precision than late and no increase in mean omission length.

Match the recall of the fresh logistic refit on each fold's training fields. Compare overlap-middle with its original overlap-late control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched-middle vs overlap-archive | Training recall matched · Five regions | 43.59% | 45.71% | +2.12 pp | +4.87% | +1.38 pp | +6.08 pp | 4/5 |
| matched-middle vs overlap-late | Training recall matched · Five regions | 43.71% | 45.71% | +2.00 pp | +4.58% | +0.17 pp | +4.10 pp | 4/5 |
| matched-middle vs overlap-linear | Training recall matched · Five regions | 43.60% | 45.71% | +2.10 pp | +4.82% | +1.32 pp | +6.11 pp | 3/5 |
| matched-middle vs overlap-middle | Training recall matched · Five regions | 45.29% | 45.71% | +0.42 pp | +0.93% | -2.78 pp | +4.32 pp | 2/5 |
| matched-middle vs matched-late | Training recall matched · Five regions | 44.10% | 45.71% | +1.61 pp | +3.65% | +0.87 pp | +2.92 pp | 4/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| matched-middle vs overlap-archive | Training recall matched · Five regions | +4.59 pp | +3.23 pp | +1.43 pp | +10.71 pp |
| matched-middle vs overlap-late | Training recall matched · Five regions | +2.21 pp | -0.48 pp | +0.19 pp | +10.83 pp |
| matched-middle vs overlap-linear | Training recall matched · Five regions | +4.47 pp | +3.28 pp | +1.43 pp | +8.21 pp |
| matched-middle vs overlap-middle | Training recall matched · Five regions | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| matched-middle vs matched-late | Training recall matched · Five regions | +2.21 pp | -0.48 pp | +0.19 pp | +10.83 pp |

[Trial protocol](../experiments/match-five-encoder-depth/protocol.md) · [Matched inputs](../experiments/match-five-encoder-depth/registration.json) · [Measurements](../experiments/match-five-encoder-depth/results.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-encoder-depth/review.json)

## Achieved training recall

The common target is the refit at its original training cutoff. Only the cutoffs of the two other arms are eligible to change.

| Held out | Arm | Target | Achieved | Difference | Previous cutoff | Matched cutoff |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | linear | 77.82% | 77.82% | +0.000000 pp | 2.727247 | 2.727247 |
| T01 | late | 77.82% | 77.82% | -0.000049 pp | 2.768245 | 2.656208 |
| T01 | middle | 77.82% | 77.82% | +0.000020 pp | 2.82997 | 2.433149 |
| T24 | linear | 72.08% | 72.08% | +0.000000 pp | 2.986288 | 2.986288 |
| T24 | late | 72.08% | 72.08% | +0.000047 pp | 2.800833 | 2.795612 |
| T24 | middle | 72.08% | 72.08% | -0.000058 pp | 2.786226 | 2.536123 |
| T28 | linear | 73.52% | 73.52% | +0.000000 pp | 2.936642 | 2.936642 |
| T28 | late | 73.52% | 73.52% | -0.000056 pp | 2.904786 | 2.650255 |
| T28 | middle | 73.52% | 73.52% | -0.000055 pp | 3.003428 | 2.623678 |
| T32 | linear | 74.56% | 74.56% | +0.000000 pp | 2.801564 | 2.801564 |
| T32 | late | 74.56% | 74.56% | -0.000048 pp | 2.530808 | 2.526469 |
| T32 | middle | 74.56% | 74.56% | +0.000061 pp | 2.731338 | 2.387146 |
| T40 | linear | 75.41% | 75.41% | +0.000000 pp | 2.70695 | 2.70695 |
| T40 | late | 75.41% | 75.41% | -0.000068 pp | 2.850629 | 2.67286 |
| T40 | middle | 75.41% | 75.41% | +0.000026 pp | 2.898296 | 2.482918 |

## Validation against the matched control

A training match does not guarantee a match on the held-out field.

| Region | Control recall | Candidate recall | Difference | Dice change | Omission change (nm) |
| --- | --- | --- | --- | --- | --- |
| T01 | 42.64% | 64.45% | +21.81 pp | +1.42 pp | -354.6 |
| T24 | 61.34% | 68.26% | +6.92 pp | +5.41 pp | -363.0 |
| T28 | 59.79% | 49.23% | -10.56 pp | -7.02 pp | +272.4 |
| T32 | 75.11% | 69.44% | -5.67 pp | +0.97 pp | -115.8 |
| T40 | 30.64% | 32.72% | +2.08 pp | +7.25 pp | -368.6 |

## Next decision

Retain · Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Training proposal · overlap-middle](../literature/agenda.md#method-five-encoder-depth)

Retain · Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

## Worklog

### Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-encoder-depth)

overlap-late/recall · T28 -11.830 pp, T32 -10.993 pp, T40 -0.953 pp

### Research · Match training recall · overlap-middle

2026-12-17 · 06:11 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-encoder-depth)

Middle gained 0.01578 mean Dice and 0.02945 precision over late, with recall down 0.00227 on average and declining in three regions. A conservative operating point remains plausible. Retained comparisons motivate testing but do not establish matched-recall superiority.

### Result · Match training recall · overlap-middle

2026-12-17 · 06:39 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-encoder-depth)

Validation Dice 45.71%, +1.609 pp against the matched control (+3.65% relative). Held-out recall changed by +2.917 pp. This is a threshold diagnostic.

### Interpret · Match training recall · overlap-middle

2026-12-17 · 06:40 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-encoder-depth)

The registered support decision passes. Fold-specific training recall targets from the fresh logistic refit ranged from 0.720838 to 0.778177. Absolute residuals were below 0.000000681 for both models and zero for the refit. Yet validation recall increased by 0.02917 versus matched late and 0.06110 versus the refit. Equally weighted mean Dice increased by 0.01609 and 0.02104 respectively, precision by 0.00869 and 0.01318, and omission length decreased by 185.94 and 488.22 nm. Both Dice requirements, the late precision requirement and mean omission safety pass.

### Implementation review · match-five-encoder-depth

2026-12-17 · 06:43 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-encoder-depth)

Retain the screened proposal as an untested hypothesis. T28 omission harm, recurring T28/T32 recall deficits against late and weaker mean faint reach still justify targeting difficult skeleton positives. Keep the lowest-scoring quarter per batch using detached probabilities, mean negative log probability with coefficient one, and skip empty batches. Use training drawings only.

### Train on the lowest-scoring quarter of the centerline

2026-12-17 · 06:43 UTC · Implementation assigned · [Full entry](../cycles/journal.md#model-investigations-assigned-five-encoder-depth)

Thin the original training drawings within each fold. At each update, select the lowest-scoring quarter of annotated skeleton pixels using detached current sigmoid probabilities. Add their mean negative log probability to the middle logistic loss with coefficient one, skipping empty skeleton batches. Each update covers the complete training skeleton batch, so the available operator matches exactly. Preserve the architecture and require L-BFGS convergence. The recurring recall deficits and weaker faint reach motivate this untested hypothesis. Validation recall drift limits the prior ranking interpretation.

### Train on the lowest-scoring quarter of the centerline · submitted

2026-12-17 · 06:44 UTC · Source submitted · [Full entry](../cycles/journal.md#model-investigations-submitted-five-encoder-depth)

An implementation agent submitted a candidate and tests.

### Train on the lowest-scoring quarter of the centerline · ready to fit

2026-12-17 · 06:45 UTC · Independent checks · [Full entry](../cycles/journal.md#model-investigations-validated-five-encoder-depth)

4 agent tests passed. Independent checks covered 12 value and gradient comparisons using 10,309 real training logits and their subsets.

### Train on the lowest-scoring quarter of the centerline · five regions

2026-12-17 · 06:50 UTC · Controlled fit · [Full entry](../cycles/journal.md#model-investigations-fit-five-encoder-depth)

Targeted positive gradients should shorten omissions and improve faint reach, especially in T28 and T32. Report T40 separately and assess false bridges and precision loss.

### Result · Train on the lowest-scoring quarter of the centerline

2026-12-17 · 07:04 UTC · Measured result · [Full entry](../cycles/journal.md#model-investigations-outcome-five-encoder-depth)

44.69% Dice across all five studied regions. +1.108 pp against archived overlap (+2.54% relative). Precision +2.983 pp, recall +2.795 pp. Dice increased in 3 of five regions.

### Train on the lowest-scoring quarter of the centerline · rejected

2026-12-17 · 07:05 UTC · Investigator · [Full entry](../cycles/journal.md#model-investigations-review-five-encoder-depth)

The weakest-quarter loss achieved mean five-region Dice 0.44694, precision 0.47625 and recall 0.53535. Against the archive (Dice 0.43586), Dice gained 0.01108 (+2.54% relative), precision gained 0.02983 and recall gained 0.02795. Against the fresh logistic refit (0.43604), Dice gained 0.01090 (+2.50%), precision gained 0.02917 and recall gained 0.02826. Against both the parent and zero-weight control (0.45286), Dice fell 0.00592 (−1.31%), precision fell 0.01176 and recall gained 0.01040. Parent and zero-weight results agree exactly. The candidate won three of five regions against archive and refit, but only one against the matched control.

## Related questions

- [Five regions · Which transformer block follows the drawing?](five-encoder-depth.md)
- [Train on the lowest-scoring quarter of the centerline](loss-five-encoder-depth.md)
