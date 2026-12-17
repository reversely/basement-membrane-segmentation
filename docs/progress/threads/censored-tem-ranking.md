# Can visible flanks rank hidden TEM windows that contain a marked course?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=censored-tem-ranking)

**Supported** · Late reached 20 of 36 slots against 5 for W. Equal-region hit rate 17.50% → 65.00% (+47.500 pp, +271.43% relative). Strict regional gains in 5 groups. Decision under cutoff ties · support.

## What would distinguish the explanations?

At four slots per field, late will gain more hits than it loses against W, improve the equal-region mean, improve at least three regions and retain positive means after omitting each region, even under adverse cutoff ties.

Keep each W winner fixed. Compare late averaging with W, middle and final rankings.

## Why this comparison was opened

- W reached 5 of 36 slots (13.89% pooled, 17.50% with equal region weights).
- No marked windows in T01, T28.
- Late averaging scored 52.30% Dice on whole images. The hidden-window result is separate.
- Censor all target bands together. Seal every ordering before reading any new outcome.

[Evidence and literature](../maps/context-selection.md) · [Study protocol](../cycles/context-ranking/protocol.md)

[Trial protocol](../experiments/censored-tem-ranking/protocol.md) · [Matched inputs](../experiments/censored-tem-ranking/registration.json) · [Measurements](../experiments/censored-tem-ranking/results.json)

[Score-triggered screening and next intervention](../cycles/context-ranking/selection/screening.json)

## Observed outcomes

Hits per four review slots. Gains and losses compare late with W. The ceiling counts the most hits possible in the available pool.

| Region | Field | W | Middle | Final | Late | Gains | Losses | Ceiling |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T01 | T05 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| T01 | T11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T01 | T17 | 0 | 2 | 3 | 3 | 3 | 0 | 3 |
| T24 | T26 | 2 | 4 | 4 | 4 | 4 | 2 | 4 |
| T28 | T28 | 0 | 3 | 3 | 3 | 3 | 0 | 4 |
| T32 | T38 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |
| T32 | T39 | 1 | 3 | 3 | 3 | 2 | 0 | 4 |
| T40 | T44 | 0 | 4 | 4 | 4 | 4 | 0 | 4 |
| T40 | T46 | 1 | 2 | 3 | 2 | 2 | 1 | 4 |

[Source records](../experiments/censored-tem-ranking/results.json)

## Next decision

Eligible for a feasibility check · Freeze the final readout. Censor each candidate before inference, including any image-dependent preprocessing. Average membrane probabilities across the width of each opposing visible strip to obtain two equal-length profiles in common spatial coordinates. Rank by their mean pointwise product. This changes spatial scoring alone and requires no retraining or readout averaging.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Does spatial alignment between flanks improve hidden-mark recognition beyond visible mark density? On independently drawn acquisition groups, compare aligned bilateral ranking with a within-field permutation of opposite flanks matched for visible coverage and strength. Freeze candidates, censoring and review budget. Measure paired recognition gains and separately assess native edge localization against blinded edge annotations.](../literature/agenda.md#after-censored-tem-ranking)

Existing clean images and registered incomplete drawings support this distinct retrospective test if candidate coordinates, censoring geometry and frozen inference are reproducible and profiles contain multiple positions. Verify that hidden pixels cannot influence either profile. Defer independent confirmation until acquisition-disjoint fields have blinded drawings. Require separate native-edge annotations before claiming localization or anatomical continuation.

## Worklog

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 20:13 UTC · Evidence review · [Full entry](../cycles/journal.md#censored-tem-ranking-screening)

W reached 5 of 36 slots (13.89% pooled, 17.50% with equal region weights).

### Assess Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 20:13 UTC · Investigator · [Full entry](../cycles/journal.md#censored-tem-ranking-assignment)

Admit the controlled exploratory comparison. The distinct question is whether reranking improves access to drawn marks under the unchanged review budget. The verified depth comparison meets eligibility. Late Dice was 0.5230, with gains of 0.0350 over middle, 0.0491 over final, 0.0053 over split, 0.0042 over reversed and 0.0096 over early. T01, T24 and T32 met the common regional criterion. W reached only 5/36 slots (13.89% pooled, 17.50% equal-region), with 521/15,660 marked pixels and no hits in T01 or T28. Replay recovered all 52 selections and censored hashes. The 144 drawn opportunities support paired comparison. Keep the 64 repeat opportunities descriptive. W remains the active control, middle and final diagnostic controls, and late versus W the sole primary.

### Rank censored TEM windows using opposing flanks

2026-12-17 · 20:13 UTC · Registration · [Full entry](../cycles/journal.md#censored-tem-ranking-registration)

At four slots per field, late will gain more hits than it loses against W, improve the equal-region mean, improve at least three regions and retain positive means after omitting each region, even under adverse cutoff ties.

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 21:06 UTC · Measured result · [Full entry](../cycles/journal.md#censored-tem-ranking-result)

Late reached 20 of 36 slots against 5 for W. Equal-region hit rate 17.50% → 65.00% (+47.500 pp, +271.43% relative).

### Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 21:06 UTC · Interpretation · [Full entry](../cycles/journal.md#censored-tem-ranking-interpretation)

Support the primary forecast for access to hidden marks. At four reviews per field, the late average reached 20/36 hits versus 5/36 for the original localizer. Pooled recognition increased by 0.4167 and the equal-region mean by 0.4750. Regional changes were +0.2500, +0.5000, +0.7500, +0.2500 and +0.6250. Leave-one-region-out gains ranged from +0.4063 to +0.5313. No cutoff ties occurred. Against the middle readout, the average gained 0.0278 pooled and 0.0167 equal-region. Against the final readout, it lost 0.0278 and 0.0250 respectively. Both diagnostic readouts improved all five regions over the original localizer.

### Rank censored TEM windows using opposing flanks · propose

2026-12-17 · 21:07 UTC · Literature review · [Full entry](../cycles/journal.md#censored-tem-ranking-followup)

Test whether positional agreement across visible flanks adds hidden-mark yield after preserving each flank's entire score distribution. Contextual prediction and gap completion make this plausible. The strongest counterevidence is that the final readout recovered 21/36 versus 20/36 for the average despite the latter's superior whole-image overlap. The average also sampled 2,606 marked pixels versus 521 originally and displaced three original hits. A one-pixel hit rule could reward extensive drawings alone. No supplied abstract establishes this ranking mechanism.

### Eligible for a feasibility check · Can visible flanks rank hidden TEM windows that contain a marked course?

2026-12-17 · 21:07 UTC · Source decision · [Full entry](../cycles/journal.md#censored-tem-ranking-inputs)

The test requires reproducible, leakage-free membrane probability profiles derived from the supplied images and registered drawings. Circular offsets shuffle existing profile values without fabricating examples. Acquisition-disjoint fields and separate native-edge annotations are deferred requirements for independent confirmation or anatomical claims, so they are not inputs to this exploratory test.

### Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 21:32 UTC · Evidence review · [Full entry](../cycles/journal.md#visible-flank-alignment-screening)

Final reached 21 of 36 against 20 for late averaging. The pool permits 25.

### Assess Do matching positions across the visible flanks help find marked windows?

2026-12-17 · 21:32 UTC · Investigator · [Full entry](../cycles/journal.md#visible-flank-alignment-assignment)

The controlled protocol isolates whether column correspondence adds information beyond flank strength. W, middle, final and late recovered 5, 19, 21 and 20 of 36 slots, respectively, with 521, 2564, 2790 and 2606 marked pixels. Their equal-region yields were 17.5%, 63.33%, 67.5% and 65%. Late improved over W in all five regions, yet lost one net hit and 184 marked pixels relative to final. Final remains four hits below the attainable ceiling of 25. These results motivate a distinct spatial comparison without establishing its outcome. The frozen censored maps, original final ranking and exhaustive marginal-preserving shifts provide adequate controls.

### Test positional agreement between visible profiles

2026-12-17 · 21:32 UTC · Registration · [Full entry](../cycles/journal.md#visible-flank-alignment-registration)

At four reviews per field, same-column products will recover more marked windows than the within-field mean over all nonzero circular shifts, both pooled across 36 slots and averaged equally across five regions.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Do matching positions across the visible flanks help find marked windows?](visible-flank-alignment.md)
