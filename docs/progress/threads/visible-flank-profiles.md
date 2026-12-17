# Do matching positions across the visible flanks help find marked windows?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=visible-flank-profiles)

**Supported** · Aligned reached 21 of 36 slots. Across displacements the field-weighted expectation was 20.390 hits (+1.695 pp pooled). Equal-region yield 66.48% shifted → 67.50% aligned (+1.017 pp). Relative change +1.53%. Original final ranking reached 21 slots. Aligned minus final +0.000 pp across regions. 64 windows lack drawings.

## What would distinguish the explanations?

At four reviews per field, same-column scoring will outperform the within-field mean across all nonzero shifts in both pooled recognition and equally weighted regional recognition, with different selections on at least one drawn field.

Use the same final projection, all nonzero shifts within each field and four reviews.

## Why this comparison was opened

- Final reached 21 of 36 against 20 for late averaging. The pool permits 25.
- Compare original positions with 24 to 118 displacements per field.
- Require higher pooled and equal-region yield. Preserve the separate original final order.
- All target counts were published in the preceding test. This is an exploratory comparison.

[Evidence and literature](../maps/flank-alignment.md) · [Study protocol](../cycles/flank-profiles/protocol.md)

[Trial protocol](../experiments/visible-flank-profiles/protocol.md) · [Matched inputs](../experiments/visible-flank-profiles/registration.json) · [Measurements](../experiments/visible-flank-profiles/results.json)

[Score-triggered screening and next intervention](../cycles/flank-profiles/alignment/screening.json)

## Observed outcomes

Hits in four slots. Each displacement has equal weight within a field. Same four counts identical selections. Ties cross the fourth slot.

| Region | Field | Aligned | Mean shifted | Final | Change | Shifts | Same four | Ties |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T01 | T05 | 0 | 0.000 | 0 | +0.000 pp | 24 | 17 | 0 |
| T01 | T11 | 0 | 0.000 | 0 | +0.000 pp | 72 | 72 | 0 |
| T01 | T17 | 3 | 2.390 | 3 | +15.254 pp | 118 | 46 | 0 |
| T24 | T26 | 4 | 4.000 | 4 | +0.000 pp | 118 | 41 | 0 |
| T28 | T28 | 3 | 3.000 | 3 | +0.000 pp | 72 | 72 | 0 |
| T32 | T38 | 1 | 1.000 | 1 | +0.000 pp | 72 | 23 | 0 |
| T32 | T39 | 3 | 3.000 | 3 | +0.000 pp | 72 | 72 | 0 |
| T40 | T44 | 4 | 4.000 | 4 | +0.000 pp | 118 | 59 | 0 |
| T40 | T46 | 3 | 3.000 | 3 | +0.000 pp | 118 | 118 | 0 |

[Source records](../experiments/visible-flank-profiles/results.json)

## Next decision

Eligible for a feasibility check · Freeze the existing aligned candidate scores. Estimate unsigned local contour tangents from visible upper and lower image neighborhoods using a fixed structure tensor. At each existing corresponding position compute cos(2 times the tangent-angle difference), averaging over positions with the existing response weights. Rank candidates by the equal-weight mean of their within-field baseline and orientation-agreement percentile ranks. Freeze neighborhood scale, zero-confidence handling and tie-breaking before scoring. Never expose concealed pixels to feature extraction.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Does alignment retain an advantage on independent acquisitions after controlling for spatially correlated background? Preregister four reviews per field and compare aligned, nonwrapping displaced and original final rankings on identical valid support. Match background texture and stain intensity, include artifact-rich negative controls, and obtain blinded native-edge annotations separately from recognition drawings. Require replication across regions and report paired gains and losses. Reserve anatomical continuity claims for independent serial-section verification.](../literature/agenda.md#after-visible-flank-profiles)

Existing clean images and nine drawings support this distinct retrospective test if registered masks, candidate coordinates, frozen scores, region assignments and sufficient matched permutations are recoverable. Verify these before execution. Leave all 64 undrawn windows unscored. Independent acquisitions, blinded native-edge labels and artifact-rich controls remain necessary for validation.

## Worklog

### Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 22:20 UTC · Evidence review · [Full entry](../cycles/journal.md#visible-flank-profiles-screening)

Final reached 21 of 36 against 20 for late averaging. The pool permits 25.

### Assess Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 22:20 UTC · Investigator · [Full entry](../cycles/journal.md#visible-flank-profiles-assignment)

The controlled question isolates spatial correspondence beyond flank strength. W, middle, final and late achieved 5, 19, 21 and 20 hits respectively in 36 reviews, with 521, 2564, 2790 and 2606 marked pixels. Late improved over W in all five regions, yet lost one net hit against final. Final still missed four attainable hits below the ceiling of 25. All 13 fields permit nonzero shifts. Frozen censored maps, exhaustive circular shifts and the original final ranking provide appropriate competing controls. The earlier export failure committed no predictions and supplies no scientific evidence. Retain its charged costs and require the prescribed receipt and order checks.

### Test positional agreement between visible profiles

2026-12-17 · 22:20 UTC · Registration · [Full entry](../cycles/journal.md#visible-flank-profiles-registration)

At four reviews per field, same-column scoring will outperform the within-field mean across all nonzero shifts in both pooled recognition and equally weighted regional recognition, with different selections on at least one drawn field.

### Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 22:23 UTC · Measured result · [Full entry](../cycles/journal.md#visible-flank-profiles-result)

Aligned reached 21 of 36 slots. Across displacements the field-weighted expectation was 20.390 hits (+1.695 pp pooled).

### Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 22:24 UTC · Interpretation · [Full entry](../cycles/journal.md#visible-flank-profiles-interpretation)

Support the registered prediction. At four reviews per field, aligned recognition was 0.58333 (21/36) versus 0.56638 under exhaustive nonzero shifts, Δ +0.01695. Equal-region recognition was 0.67500 versus 0.66483, Δ +0.01017. Both differences were strictly positive and selections changed. The original final ranking matched aligned recognition in every field, with pooled and regional Δ 0. Historical pooled recognition was 0.13889 for the initial representation, 0.52778 for the intermediate representation and 0.55556 for the late representation, giving respective differences of +0.44444, +0.05556 and +0.02778. These historical contrasts do not isolate alignment.

### Test positional agreement between visible profiles · propose

2026-12-17 · 22:25 UTC · Literature review · [Full entry](../cycles/journal.md#visible-flank-profiles-followup)

Test whether compatible local contour orientations across the concealed strip add recognition beyond the existing aligned ranking. Anisotropic completion (18834903), orientation correlation (17116405) and structural coherence (24625523) motivate this hypothesis. The strongest counterevidence is that the previous alignment advantage came entirely from one field and disappeared when its region was omitted. The original final ranking already matched aligned recognition in every field. Directional artifacts (1901.08001v1) could also satisfy an orientation test.

### Eligible for a feasibility check · Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 22:25 UTC · Source decision · [Full entry](../cycles/journal.md#visible-flank-profiles-inputs)

The test requires recoverable results from the supplied observations and enough matched candidates for the permutation control. Shuffling existing orientation descriptors creates a derived control. The independent acquisitions, native-edge labels and artifact-rich controls are reserved for later validation and are not required for this retrospective measurement.

## Related questions

- [Can visible flanks rank hidden TEM windows that contain a marked course?](censored-tem-ranking.md)
- [Do matching positions across the visible flanks help find marked windows?](visible-flank-alignment.md)
