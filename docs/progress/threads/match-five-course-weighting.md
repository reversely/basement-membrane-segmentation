# Match training precision · overlap-course

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=match-five-course-weighting)

**Supported** · Validation Dice 44.13%, +0.820 pp against the matched control (+1.89% relative). Held-out precision changed by +0.459 pp. This is a threshold diagnostic.

## What would distinguish the explanations?

If morphology improves discrimination beyond an operating-point shift, mean Dice and recall advantages should persist at comparable achieved precision. Existing equal-area route losses already weaken a broad structural recovery claim.

Match the precision of the fresh logistic refit on each fold's training fields. Compare overlap-course with its original overlap-permuted control and the refit. Use the nearest attainable training rate, then higher training Dice and the higher cutoff. Reuse the original maps and single draw. No new permutations or fits.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched-course vs overlap-archive | Training precision matched · Five regions | 43.59% | 44.13% | +0.54 pp | +1.24% | +0.48 pp | +0.40 pp | 5/5 |
| matched-course vs overlap-course | Training precision matched · Five regions | 44.20% | 44.13% | -0.078 pp | -0.18% | +0.11 pp | -0.21 pp | 3/5 |
| matched-course vs overlap-linear | Training precision matched · Five regions | 43.60% | 44.13% | +0.52 pp | +1.20% | +0.41 pp | +0.43 pp | 4/5 |
| matched-course vs overlap-permuted | Training precision matched · Five regions | 43.23% | 44.13% | +0.89 pp | +2.06% | +0.45 pp | +0.97 pp | 5/5 |
| matched-course vs matched-permuted | Training precision matched · Five regions | 43.31% | 44.13% | +0.82 pp | +1.89% | +0.46 pp | +0.95 pp | 5/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| matched-course vs overlap-archive | Training precision matched · Five regions | +0.13 pp | -0.10 pp | -1.68 pp | +3.49 pp |
| matched-course vs overlap-course | Training precision matched · Five regions | +0.00 pp | +0.00 pp | +0.00 pp | +0.00 pp |
| matched-course vs overlap-linear | Training precision matched · Five regions | +0.001 pp | -0.053 pp | -1.68 pp | +0.99 pp |
| matched-course vs overlap-permuted | Training precision matched · Five regions | +0.38 pp | -0.096 pp | -0.66 pp | +2.38 pp |
| matched-course vs matched-permuted | Training precision matched · Five regions | +0.38 pp | -0.096 pp | -0.66 pp | +2.38 pp |

[Trial protocol](../experiments/match-five-course-weighting/protocol.md) · [Matched inputs](../experiments/match-five-course-weighting/registration.json) · [Measurements](../experiments/match-five-course-weighting/results.json)

[Score-triggered screening and next intervention](../cycles/model-investigations/continuations/five-course-weighting/review.json)

## Achieved training precision

The common target is the refit at its original training cutoff. Only the cutoffs of the two other arms are eligible to change.

| Held out | Arm | Target | Achieved | Difference | Previous cutoff | Matched cutoff |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | linear | 60.80% | 60.80% | +0.000000 pp | 2.727247 | 2.727247 |
| T01 | permuted | 60.80% | 60.80% | -0.000018 pp | 2.770437 | 2.748545 |
| T01 | course | 60.80% | 60.80% | +0.000003 pp | 2.696108 | 2.679974 |
| T24 | linear | 53.62% | 53.62% | +0.000000 pp | 2.986288 | 2.986288 |
| T24 | permuted | 53.62% | 53.62% | -0.000013 pp | 2.981467 | 3.002655 |
| T24 | course | 53.62% | 53.62% | -0.000014 pp | 2.883969 | 2.944691 |
| T28 | linear | 52.90% | 52.90% | +0.000000 pp | 2.936642 | 2.936642 |
| T28 | permuted | 52.90% | 52.90% | -0.000032 pp | 2.946835 | 2.93511 |
| T28 | course | 52.90% | 52.90% | +0.000016 pp | 2.832155 | 2.921598 |
| T32 | linear | 59.43% | 59.43% | +0.000000 pp | 2.801564 | 2.801564 |
| T32 | permuted | 59.43% | 59.43% | +0.000006 pp | 2.760147 | 2.823751 |
| T32 | course | 59.43% | 59.43% | -0.000008 pp | 2.685958 | 2.743081 |
| T40 | linear | 52.43% | 52.43% | +0.000000 pp | 2.70695 | 2.70695 |
| T40 | permuted | 52.43% | 52.43% | -0.000030 pp | 2.783506 | 2.723112 |
| T40 | course | 52.43% | 52.43% | -0.000008 pp | 2.772711 | 2.661244 |

## Validation against the matched control

A training match does not guarantee a match on the held-out field.

| Region | Control precision | Candidate precision | Difference | Dice change | Omission change (nm) |
| --- | --- | --- | --- | --- | --- |
| T01 | 25.49% | 25.84% | +0.35 pp | +0.39 pp | -55.4 |
| T24 | 61.20% | 61.22% | +0.021 pp | +1.43 pp | -4.4 |
| T28 | 67.30% | 68.54% | +1.24 pp | +1.01 pp | -10.0 |
| T32 | 22.82% | 23.72% | +0.90 pp | +1.00 pp | -5.7 |
| T40 | 46.49% | 46.26% | -0.22 pp | +0.27 pp | -29.2 |

## Next decision

Defer · None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Trigger absent** · [Training proposal · overlap-course](../literature/agenda.md#method-five-course-weighting)

Defer · None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

## Worklog

### Match training precision · overlap-course

2026-12-17 · 06:05 UTC · Follow-up question · [Full entry](../cycles/journal.md#question-five-course-weighting)

overlap-archive/P · T01 -2.210 pp, T32 -3.571 pp, T40 -2.632 pp

### Research · Match training precision · overlap-course

2026-12-17 · 06:06 UTC · Valency review · [Full entry](../cycles/journal.md#screen-five-course-weighting)

Aligned morphology gained mean Dice against archive, refit and permutations, but equal-area route preference declined in T01, T32 and T40 against both archive and refit. Retained evidence supports examining this discrepancy. No supplied abstract establishes precision matching as a calibration test.

### Result · Match training precision · overlap-course

2026-12-17 · 06:28 UTC · Measured result · [Full entry](../cycles/journal.md#matched-result-five-course-weighting)

Validation Dice 44.13%, +0.820 pp against the matched control (+1.89% relative). Held-out precision changed by +0.459 pp. This is a threshold diagnostic.

### Interpret · Match training precision · overlap-course

2026-12-17 · 06:28 UTC · Investigator · [Full entry](../cycles/journal.md#matched-report-five-course-weighting)

Training precision was matched to the fresh logistic refit separately in each fold. Targets were T01 0.607960, T24 0.536167, T28 0.529009, T32 0.594273 and T40 0.524254. Ref it residuals were zero, and absolute residuals for aligned and permuted arms were below 0.000000316. Validation precision nevertheless increased by 0.004594 against permutations and 0.004106 against refit, with recall gains of 0.009494 and 0.004340. Mean Dice gained 0.008203 and 0.005214 respectively, satisfying the fixed overlap support criterion against both controls. Dice also gained 0.005401 against archive but declined 0.000779 against the original aligned operating point. This sensitivity analysis cannot select a new benchmark winner.

### Implementation review · match-five-course-weighting

2026-12-17 · 06:46 UTC · Eligibility · [Full entry](../cycles/journal.md#model-investigations-implementation-five-course-weighting)

None. Defer the screened hard-alternative route-ranking loss. Persistent route failures justify the concern, but the completed comparison supplies no evidence that hard alternative selection addresses their cause or preserves faint reach. The screened connectivity precedents remain indirect.

## Related questions

- [Five regions · Recover long missed stretches](five-course-weighting.md)
