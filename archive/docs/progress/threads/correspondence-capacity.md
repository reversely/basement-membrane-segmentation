# Can the proposed equal-area exchange draw its registered band from the frozen late masks?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=correspondence-capacity)

**Infeasible** · The required band exceeds both selection budgets in every region.

## What would distinguish the explanations?

At identical predicted area, coherent reranking will shorten the longest missed drawn-course run and increase existing route preference against both controls in at least three of five regions, with no decrease in pooled drawn-course recall against either control.

Reject if fewer than three of five regions show both strict improvements against both controls simultaneously, or if pooled drawn-course recall falls below either control. Count ties as failures. Measure missed runs in native pixels within each region to avoid assuming matching pitch.

## Why this comparison was opened

- Freeze late depth averaging and the reference library. Within each region, permit exchanges only between pixels immediately above and below the baseline area cutoff, using a band containing 5% of image pixels on each side. Rank these pixels by the fraction of their eight neighbors whose nearest reference patch belongs to the same reference image and preserves the query displacement within one feature-grid step. Keep the original classifier rank for ties. This tests correspondence consistency without adding similarity scores.
- Compare unchanged frozen depth averaging and identical reranking after randomly permuting reference coordinates within each reference image, preserving match identities, similarities and image membership. Use 100 predetermined permutations and their median endpoint per region. Freeze area budgets, drawing tolerance, route scoring and tie rules before inspecting outcomes. Exclude target-region references in every arm.
- Verify recoverable reference coordinates, common feature grids, region-disjoint reference provenance, frozen classifier maps and five regions with evaluable drawn routes. Defer if any are unavailable. The 5% band and decision thresholds are proposed design choices. Independent acquisition regions and blinded boundary annotations remain necessary for a subsequent native-edge claim.

[Evidence and literature](../maps/reference-consistency.md) · [Study protocol](../cycles/correspondence-capacity/protocol.md)

## Observed outcomes

Pixel counts favor the proposal by rounding the band down and available area up. Both controls remain untested. There is no effect estimate.

| Region | Routes | Band per side ≥ | Selected | Shortfall | Fixed-area shortfall |
| --- | --- | --- | --- | --- | --- |
| T01 | 127 | 629,145 | 248,384 | 380,761 | 377,486 |
| T24 | 17 | 209,715 | 130,581 | 79,134 | 125,828 |
| T28 | 31 | 209,715 | 99,810 | 109,905 | 125,828 |
| T32 | 34 | 419,430 | 199,858 | 219,572 | 251,657 |
| T40 | 29 | 419,430 | 137,326 | 282,104 | 251,657 |

[Source records](../cycles/correspondence-capacity/check.json)

## Next decision

Close · Close this exact proposal as infeasible before permutation. Zero of 100 permutations ran. Neither the predicted benefit nor its empirical rejection criterion was evaluated. No conclusion about native-edge accuracy follows.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

## Worklog

### Can the proposed equal-area exchange draw its registered band from the frozen late masks?

2026-12-17 · 19:13 UTC · Feasibility · [Full entry](../cycles/journal.md#correspondence-capacity-proof)

The required band exceeds both selection budgets in every region.

### Can the proposed equal-area exchange draw its registered band from the frozen late masks?

2026-12-17 · 19:13 UTC · Reassessment · [Full entry](../cycles/journal.md#correspondence-capacity-review)

The controller’s infeasibility decision is correct. A symmetric 5% band requires at least floor(N/20) pixels on each side. The selected side binds in all nine fields and all five regions. Even rounding the requirement down, deployed regional shortfalls are T01 380,761, T24 79,134, T28 109,905, T32 219,572 and T40 282,104 pixels, totaling 1,071,476. Even the closest field has only 130,581 of 209,715 required pixels. At fixed 2% area, rounding selection up gives 83,887 per field, still 125,828 short. Regional shortfalls total 1,132,456, or 1,132,452 with independent field rounding.

## Related questions

- [Can annotated local references recover the correct course?](five-local-references.md)
