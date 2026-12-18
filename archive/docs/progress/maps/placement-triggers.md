# Did smoothing find more tissue but move the measurement?

[Morphology](morphology.md) · [Review stages](review-triggers.md) · [Phase 4](../../NOMAD_Phase_4.md) · [Phase 5 §§5.2–5.3](../../NOMAD_Phase_5.md) · [Decision code](../../../src/nomad_harness/placement_triggers.py) · [Replay checks](../../../tests/test_placement_triggers.py)

Smoothing can change both where we look and where we measure the
profile. M asks whether we can keep the smoothed search and recover a
more accurate measurement by using the original scores to place the
profile. A higher Dice alone cannot answer that question.

## What the development evidence supports

The [calibrated smoothing comparisons](../../../artifacts/reports/inner01/smoothing-evidence.json)
and [review worklists](../../../artifacts/reports/inner01/smoothing-reviews.json)
cover five separate searches, two parents and two supports. **None
of the 20 comparisons authorized M.** No positive M result is available
to verify the final two-control assessment. The historical observations
below are separate development replays. No search uses another's scores.

All changes compare smoothing with its raw parent. Rates are percentage
points. Error uses the original contrast units. The first row averages
the four regions equally. Other rows show one validation region each.

| Excluded | Parent | Support | Validation | Dice | R | F | P | Error | Q10 |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| T01 | W | 50 nm | All four | +0.165 | −2.275 | −5.914 | −7.402 | Unavailable | +12.500 |
| T24 | W+E | 100 nm | T28 | −3.997 | −10.868 | −13.761 | 0.000 | −1.896 | −28.571 |
| T24 | W+E | 100 nm | T40 | −8.116 | −11.427 | −27.965 | −2.368 | +6.719 | −37.500 |
| T32 | W | 100 nm | T01 | −0.620 | +0.085 | +0.118 | −20.875 | Unavailable | 0.000 |

* **A small Dice gain with fewer sites recovered.** In the first row,
  precision rose 0.540 points and recall fell 4.400. T28 and T44 each
  had zero sites in common. Removing them would change the question.
* **Different reasons for losing a review target.** In the T24-excluded
  search, T28 lost one interval at suppression and one at the ten-slot
  budget. In T40, T44 lost one of four targets at suppression and T46
  lost one of two at search. Search was the first net loss for the region.
  Neither region gained reach. These are diagnostic counts and supply no
  smoothing authorization.
* **Improved reach with insufficient placement evidence.** With T32
  excluded, T01 gained R and F. Only T11 had shared sites, 65 of 1,132.
  T05 and T17 each had zero. Q10 tied across 31 eligible low-quarter
  targets and there was no net stage loss. The missing error estimate
  remains visible in `pending`.

### Why keep the signed components?

For the T24-excluded W+E comparison at 100 nm, the two T40 fields
showed very different signed shifts. The first two bias changes use
each arm's reached sites. The last three columns use only the same
sites in both arms.

| Field | Shared / eligible | Selection bias change | Placement bias change | Shared placement bias change | Error change | Median absolute displacement change |
|---|---:|---:|---:|---:|---:|---:|
| T44 | 310 / 1,358 | +0.586 | −1.475 | −1.912 | +3.200 | +10.131 nm |
| T46 | 205 / 761 | +6.660 | +7.538 | +7.889 | +10.239 | +20.262 nm |

Selection bias compares mean reference contrast among reached sites
with all eligible sites. Placement bias compares the displaced and
reference means on those reached sites. Their sum must reproduce total
bias. On shared sites, selection bias is identical for both arms.
Subtract each arm's median absolute contrast error on that intersection.
Do the same for absolute displacement. Keep the signed offset change
and each direction of the one-pixel perturbation. On T46 the latter
produced median absolute contrast changes of 2.424 and 2.551. The
perturbation measures local sensitivity and sets no decision threshold.

## How an observation opens a question

```mermaid
flowchart TD
    A["One private search, one raw parent and one Gaussian support"] --> B["Check all four validation folds, calibration and score identities"]
    B --> C["Pair fields and preserve reached, gained, lost and missed site IDs"]
    C --> D{"R or F increased in this region?"}
    D -->|No| Z["Record changes without a smoothing action"]
    D -->|Yes| E{"Error increased on common sites?"}
    E -->|Missing| U["Keep unavailable quantities and continue independent checks"]
    E -->|Yes| M["M · Keep smoothed search and use raw scores for placement"]
    M --> X{"Same scores, threshold, mask, admitted sites, R, F and P?"}
    X -->|No| I["Invalidate placement comparison"]
    X -->|Yes| F["Compare with smoothed placement on identical search"]
    X -->|Yes| H["Compare with the entirely raw parent"]
    F --> Y["Report paired error, displacement and Q10 separately"]
    H --> Y
    D -->|Yes| Q{"Q10 decreased?"}
    Q -->|Missing| U
    Q -->|Yes| K["Find first stage with more lost than gained intervals"]
    C --> L{"F increased while Q10 tied or fell?"}
    L -->|Yes| K
    K -->|Search| S["Return to search for its own rank-loss check"]
    K -->|Tracing| T["T · Check tangent support"]
    K -->|Suppression, budget or assignment| V["V · Check ranking on the unchanged proposal pool"]
    K -->|None| N["Keep counts without authorizing a stage change"]
```

R measures skeleton recovery at 2% selected area. F measures reach at
low-contrast sites. P is preference for the drawn route. Q10 counts
distinct low-contrast intervals in ten slots. The evaluator keeps the
five- and twenty-slot results alongside it. Rates average fields equally
within each region and regions equally across the search. Paired stage
counts use distinct interval IDs within fields. Every comparison uses
unrounded values. One region suffices for a frozen M probe. No training
or segmentation promotion follows from placement.

## Controller handoff

1. Use the [smoothing report](../../../src/nomad_harness/smoothing.py)
   for one search and W or W+E. Select the matching 50 or 100 nm
   [smooth review](../../../src/nomad_harness/smooth_review.py) result.
   The controller must verify the committed fit receipts and authorized
   training-only calibration. The adapter checks recorded cutoffs and
   reconstructs the masks. It does not repeat the training sweep.
2. The evaluator calls `observe(search, fold, field, parent, scale, ...)`.
   Pass `report`, `review`, the original prediction NPZ bytes in
   `archive`, decoded smoothing `profiles`, original `work`, its
   `retrieval` trace and `raw_pool`, plus the compressed smoothed
   worklist `details` bytes and decoded `pool`. The evaluator checks
   the exact score, mask, native pitch, proposal ordering, assignments,
   reference profiles and bias identities. It returns a digest-bound
   field record. Keep the underlying evidence private.
3. Call `eligibility(search, parent, scale, report=..., review=...,
   native=..., observations=...)`. Use exactly the four compact
   `inner/<search>/<fold>/<parent>/0` receipts in `native`. Key
   `observations` by fold then field. Read `regions`, `mean`, `signs`,
   `pending` and `questions`. Only `placement_eligible` opens M.
   The independent strong-interval test requires the upper-quarter
   IDs from the [review adapter](review-triggers.md).
4. For authorized M, seal the proposed worklist before opening the
   drawing. Use `smooth_review.measure_placement` on all four folds.
   Pass each result to `observe_placement(decision, fold, field, ...)`
   with `archive`, audited `image` and `truth`, original `profiles`,
   the field `result`, compressed placement `details` and decoded
   placement `pool`. The verifier reconstructs admitted placement,
   the proposal rule and the independent reference assignments.
5. Call `effect(decision, observations=..., published=...)` with
   the complete placement records by fold and field. If present,
   `published` is the stored placement block of the review summary.
   In `comparisons`, the support key isolates the change of placement.
   The `raw` key includes the effect of smoothing. Lower error with
   unchanged reach supports a placement effect. Q10 may change in
   either direction. Neither contrast establishes that smoothing
   improved segmentation or that the result generalizes to new tissue.

The [replay tests](../../../tests/test_placement_triggers.py) use real
local development records for the three searches above and recheck all
20 published summaries. They reject crossed fits, transposed field
observations, missing folds, changed supports and an unauthorized M.
The local checks require the original inner01 archives and worklists.
