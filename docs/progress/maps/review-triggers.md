# Where did the review target disappear?

[Review map](morphology.md) · [Phase 5](../../NOMAD_Phase_5.md) · [Decision code](../../../src/nomad_harness/review_triggers.py) · [Replay checks](../../../tests/test_review_triggers.py)

**Start with mask quality.** Keep Dice, precision and recall for each parent. Tracing and ranking can change which positions reach a reader while using the same score map and binary mask. Neither change can improve the segmentation ranking.

F measures reach at low-contrast **sites**. Q10 measures retrieval of distinct low-contrast **intervals** within ten review slots. A rise in F can leave Q10 unchanged. The investigator needs the interval identities and first losses to decide what to test.

## Two ways a review question opens

```mermaid
flowchart TD
    A["One private search, four complete validation regions"] --> P{"F rose while Q10 fell or tied?"}
    A --> S{"Strong interval assigned within ten slots<br/>and a faint interval missed in that field?"}
    A --> M{"Smoothing increased R or F and reduced Q10?"}
    P -->|Yes| L["Pair lost and gained targets at each stage"]
    M -->|Yes| L
    L --> J{"First stage with more losses than gains?"}
    J -->|None| Z["Record plateau or offsetting changes"]
    J -->|Found| D["Inspect the affected intervals"]
    S -->|Yes| D
    D --> Q{"Valid proposal near the missing interval?"}
    Q -->|No| R{"Selected pixel within 100 nm?"}
    R -->|No| B["Return to search and its separate rank-loss check"]
    R -->|Yes| T["T · Test tensor tangent recovery"]
    Q -->|Yes| V["V · Test chain-diverse ranking"]
    V --> H["Distinguish suppression, rank and competing assignment"]
    T --> E["Evaluate all four validation regions"]
    H --> E
    E --> C["Preserve mask and compare Q5, Q10 and Q20"]
```

**Paired losses.** Compare the candidate with its declared parent at the same review budget. A target retrieved only by the parent contributes a loss at the candidate's first failed stage. A target retrieved only by the candidate contributes a gain at the parent's failed stage. Count intervals across the fields of a region. Use the first net loss in search, tracing, suppression, rank budget and assignment order. A tie at an earlier stage lets a later loss surface. Keep all stage counts. Average **rates** over fields within a region and then over regions.

**Strong stretches.** The [original tracing rule](../../../src/nomad_harness/tangents.py) uses the highest quarter of eligible intervals in the evaluator's stable contrast order. A hit there and a missed low-quarter interval in the same field open a question about that specific missed interval. This does not require a new loss against another method. One field can contain both a search failure and a tracing failure. Only the latter supplies evidence for T. A search failure alone cannot authorize B. Its separate rank-loss test still applies.

**Missing observations.** No targets gives an undefined retrieval rate. Zero returned proposals with eligible targets gives zero retrieval. A region with an undefined constituent rate keeps an undefined mean. Missing upper-quarter IDs leave the strong-stretch test unavailable. An empty list of strong hits after supplied IDs were checked is an observed zero. The decision records both `unavailable_targets` and `missing_strong_ids` by field. A missing required field or foreign search invalidates the arm.

## What the replay recovered

These are previously measured [development fields](../../../artifacts/reports/inner01/mechanisms-evidence.json). Each row names the region excluded from the entire private search and the region used for validation. Reported changes in rates are percentage points.

| Excluded | Validation | Comparison | Dice | Precision | Recall | F change | Q10 change | First paired loss |
|---|---|---|---|---|---|---|---|---|
| T01 | T24 | W over L | 12.44% → 24.46% | 6.64% → 14.91% | 97.33% → 68.11% | +35.31 | 0.00 | None. Both retrieved zero of four faint targets. |
| T01 | T40 | W+E over W | 19.85% → 33.62% | 12.67% → 24.97% | 45.86% → 51.57% | +14.20 | −12.50 | Suppression in T46. The gain in T44 was at the search stage. |

The [assignments](../../../artifacts/reports/inner01/review-evidence.json) and [per-target traces](../../../artifacts/reports/inner01/retrieval-evidence.json) explain the T40 result. T44 improved from zero to one of four. T46 fell from one of two to zero. Equal field weights yield the 12.50-point loss even though one interval was gained and one lost.

With **T24 excluded**, E retrieved a strong interval on T44. One faint target failed at tracing and two at search. The archived [tensor experiment](../../../artifacts/reports/inner01/tangents-evidence.json) added 255 proposals over the four validation regions. Q5 and Q10 tied, while Q20 rose by 3.125 points. The larger list failed to improve retrieval at the primary ten-slot budget. On E's original fixed pool, chain-diverse ranking reduced Q10 by 4.17 points. With W and local brightness, the same ranking changed Q10 by zero in both arms. Their measured interaction was zero.

The archived ranking summaries also show why to keep the budgets separate. With **T40 excluded**, diverse ranking on E gained 0.35 points at ten slots and lost 3.47 at twenty. On W+E, ten slots tied and twenty gained 6.25 points. These are descriptive differences from the stored assignments. The mask and proposal replay above covered the T24-excluded search.

## Controller handoff

1. After independent evaluation, call `observe(search, fold, field, method, metrics, work, ...)` with that field's F, R, Dice, precision and recall and [review results](../../../src/nomad_harness/map_evidence.py). Supply `strong_ids=strong_intervals(intervals)` from evaluator-only reference intervals. The portable archives lack the complete upper-quarter ID lists. The local checks reconstruct them from the authorized drawings. The candidate sees no drawing at inference.
2. Key each arm by field. Call `diagnose(search, candidate, comparator, smoothing=False)` only with complete development arms from the same search. Keep the returned field receipts, target IDs, contrast and descending-score results, stages, competing assignments and specific authorization reasons. A single region can justify a frozen review probe. It cannot authorize training on its own.
3. For effect estimates, pass each verified score digest, binary mask digest and sealed proposal pool into `observe`. Check the original proposal identities before T and the complete pool before V. T keeps contrast ordering and allows additional tensor-oriented proposals. V uses the diverse ordering on the original pool with the same 500 nm suppression. The evaluator must already have verified the upstream map, proposal origin and target geometry.
4. Call `effect(search, before, after, action)` with T or V. For V the same observations contain both rankings. For a combined candidate supply `combined=True`, `single_before` and `single_after`. Subtract the review gain on the benchmark from the review gain on the changed parent for each field, then weight regions equally. No single-change control means no interaction estimate.

The replay checks validate eligibility and outcome arithmetic on existing evidence. A new dispatch still requires controller authorization, private inputs and a reservation for all matched arms.
