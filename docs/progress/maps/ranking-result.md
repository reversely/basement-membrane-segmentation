# Local ranking changed two parts of training

17 December 2026 · [Question and literature](frontier-sampling.md) · [Plan](../cycles/shared-readouts/protocol.md) · [Registered study](../experiments/five-local-ranking/registration.json) · [Results](../experiments/five-local-ranking/results.json)

**Keep the weighted parent.** Grouping unmarked training rows by image
location spread their influence more evenly. It also made the emphasized
examples much easier for the original classifier. The experiment changed
both dispersion and difficulty. It cannot isolate the first effect.

## What happened in order?

- **17:47 UTC.** The [admission](../cycles/shared-readouts/sampling/assignment.json)
  started a ten-fit comparison with fixed coordinates, two weight
  assignments, five folds, the same initialization and the same update
  order. All five folds passed the training-weight check.
- **18:21 UTC.** All 66 jobs committed. Replaying the ledger reproduced
  the signed result. Cost was 1,997.38 elapsed seconds, 2,081.55 CPU
  seconds and 647,840,250 stored bytes.
- **18:22 UTC.** The [investigator](../cycles/shared-readouts/sampling/interpretation.json)
  identified T40 as the strongest reversal. Two Valency searches covered
  spatial stratification and missed or faint structures under mining.
  The [screened follow-up](../cycles/shared-readouts/sampling/followup/review.json)
  requires matching difficulty before another model can be trained.
- **18:24 UTC.** The [combination decision](../cycles/shared-readouts/interaction/screening.json)
  withheld the split × ranking experiment because neither single change
  passed every required control. The five proposed fits were never spent.

## What changed on the held fields?

Mean Dice is averaged across drawings within region, then across the
five regions. Both assignments reuse the weight multiset within field.
The ordered control groups training rows without looking at their
locations while retaining the same group sizes.

| Grid | Weighted parent | Ordered control | Spatial primary | Change from parent | Relative |
|---|---:|---:|---:|---:|---:|
| Original, 224 px stride | 48.116% | 48.209% | 47.647% | −0.469 pp | −0.975% |
| Overlap, 112 px stride | 48.807% | 48.762% | 48.551% | −0.256 pp | −0.524% |

Overlap precision was 53.976% (−0.631 pp) and recall 52.907% (−0.320 pp).
The absolute improvement over the older overlap archive was 4.966 pp.
The active parent and ordered control both scored higher. The two grid
layouts reuse the same images and cannot count as independent repeats.

| Region | Original Dice Δ | Overlap Dice Δ | Overlap precision Δ | Overlap recall Δ |
|---|---:|---:|---:|---:|
| T01 | +0.107 | +0.151 | +0.316 | −0.345 |
| T24 | −0.536 | −0.389 | −0.532 | −0.270 |
| T28 | +0.181 | +0.550 | −1.649 | +1.535 |
| T32 | −0.461 | −0.349 | −0.080 | −1.612 |
| T40 | −1.636 | −1.240 | −1.212 | −0.908 |

Deltas are candidate minus parent in percentage points. T28 was the only
one of the three original deficit regions to pass the recovery test.
The average longest omission fell by 41.91 nm. Route preference fell by
0.61 pp and faint-site reach by 0.96 pp. A shorter aggregate omission
does not establish improved connectivity. For field-level counts see
[the measured thread](../threads/five-local-ranking.md).

## Why did dispersion and difficulty change together?

The [operator](../../../src/nomad_harness/frontier_weights.py) ranks
unmarked samples within each 224 px core. The most difficult unmarked
sample of an easy core can outrank a harder example in a densely
contested core. Concentration is half the sum of absolute differences
between each core's share of weight and share of samples. Logits are
the original training teacher's score before its sigmoid. A lower
weighted mean indicates greater emphasis on examples already scored
as background. All values are training-field averages from
`results.allocation_summary`.

| Held region | Parent concentration | Spatial | Ordered | Parent logit | Spatial | Ordered |
|---|---:|---:|---:|---:|---:|---:|
| T01 | 0.21045 | 0.00031 | 0.20535 | −8.488 | −10.515 | −8.590 |
| T24 | 0.19698 | 0.00029 | 0.19258 | −6.782 | −8.381 | −6.869 |
| T28 | 0.19774 | 0.00030 | 0.19327 | −7.319 | −9.192 | −7.414 |
| T32 | 0.19993 | 0.00030 | 0.19513 | −6.932 | −8.657 | −7.023 |
| T40 | 0.19465 | 0.00030 | 0.19032 | −7.218 | −8.937 | −7.307 |

## What would permit another comparison?

The signed proposal limits redistribution to intervals of width 0.05
teacher logit, preserves every interval's weight multiset, and asks for
20 randomized controls with the same group sizes. It requires no more
than 0.01 change in weighted mean logit against each control and at least
50% lower concentration than the randomized median in **every** fold.
Check whether the training rows permit that change before spending fits.

```mermaid
flowchart TD
  P[Location changed both concentration and teacher difficulty] --> S[Require admissible data and verified teacher records]
  S --> C{Enough weight can move within permitted intervals?}
  C -->|No| D[Record why training cannot answer the question]
  C -->|Possible| E[Compare actual candidate and 20 matched assignments]
  E --> F{Difficulty and concentration tests pass every fold?}
  F -->|No| D
  F -->|Yes| G[Seek a matched training reservation]
  G --> H[Test both controls, T40 drawings and leave-one-region-out changes]
```

An alternative assignment or a wider interval would constitute a
different study. Incomplete drawings also preclude interpreting every
unmarked location as a true negative.
