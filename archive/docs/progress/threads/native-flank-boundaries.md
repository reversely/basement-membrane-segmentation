# Can two flanks predict the native edges between them?

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=native-flank-boundaries)

**Unresolved** · 18 of 52 sites support every comparison. No common sites in T17, T25

## What would distinguish the explanations?

The primary sloping-band search will predict lower reserved-row mean absolute intensity error than all three controls and higher joint entry-fall and exit-rise support than both band controls, without fewer supported pairs across all 52 windows.

Hold the sites fixed. Compare the original gradients, flat band and line without a band.

## Why this comparison was opened

- fusion-encoder-depth · at matched recall, direction versus shuffle changed Dice by +1.909 pp and contrast error by +0.304 grey levels.
- fusion-encoder-depth-repeat · at matched recall, direction versus shuffle changed Dice by +1.013 pp and contrast error by +0.125 grey levels.
- T38-1 · mismatched pixels fell from 63.56% to 41.92%, while overlap with the marked course fell from 74 to 39 of 74 pixels.

[Evidence and literature](../maps/native-boundary-evidence.md) · [Study protocol](../cycles/flank-boundaries/protocol.md)

[Trial protocol](../experiments/native-flank-boundaries/protocol.md) · [Matched inputs](../experiments/native-flank-boundaries/registration.json) · [Measurements](../experiments/native-flank-boundaries/results.json)

[Score-triggered screening and next intervention](../cycles/flank-boundaries/boundaries/screening.json)

## Observed outcomes

Error, edge signs and apparent width use common sites with equal region weights. Counts include every site. The original segmentation is unchanged.

| Method | MAE | Both signs | Width (nm) | Available | Abstentions | Supported |
| --- | --- | --- | --- | --- | --- | --- |
| Original gradient | Unavailable | Unavailable | Unavailable | 19 | 33 | 5 |
| Flat band | Unavailable | Unavailable | Unavailable | 50 | 2 | 16 |
| Sloping band | Unavailable | Unavailable | Unavailable | 52 | 0 | 18 |
| Line only | Unavailable | Unavailable | Unavailable | 52 | 0 | — |

[Source records](../experiments/native-flank-boundaries/results.json)

## Next decision

Excluded by the acquisition rule · The investigation requires fabricated competing bands and imposed offsets that alter acquired pixels. Matching and permuting those distractors does not remove their fabricated origin. The unchanged images and baseline measurements are permissible, but the synthetic competition violates the stated input restrictions. Independent anatomical references and new fields are needed only for later claims and are excluded.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Withheld** · [Does slope-based selection preferentially recover the intended structure when adjacent dark tissue competes for the same boundaries? Prospectively sample independent fields with blinded anatomical tracing from serial sections. Freeze recognition, flank distances, search bounds and readout. Compare all four estimators on reserved profiles and independently assess whether predicted pairs bracket the traced structure or a neighbour. Prespecify field coverage, retain abstentions and require common comparisons in every field. A selective gain in target localization under background asymmetry would support the mechanism. Gains confined to neighbouring structures would favor the alternative.](../literature/agenda.md#after-native-flank-boundaries)

Requires admissible acquired evidence.

## Worklog

### Can two flanks predict the native edges between them?

2026-12-17 · 18:18 UTC · Evidence review · [Full entry](../cycles/journal.md#native-flank-boundaries-screening)

fusion-encoder-depth · at matched recall, direction versus shuffle changed Dice by +1.909 pp and contrast error by +0.304 grey levels.

### Assess Can two flanks predict the native edges between them?

2026-12-17 · 18:19 UTC · Investigator · [Full entry](../cycles/journal.md#native-flank-boundaries-assignment)

The controlled protocol asks a distinct question about predicting reserved native profiles with recognition fixed. Both draws gained Dice against shuffling (+1.909 and +1.013 percentage points) while field contrast error rose (+0.304 and +0.125 grey levels). Shared-site errors also rose. Against frozen block 6, both aggregate measures improved, although T39 lost contrast fidelity twice. At T38-1, gradients reduced mismatch from 63.56% to 41.92% while retaining only 39 of 74 marks, down from 74. Guidance retained 50 at 46.03% mismatch. This was the sole unguided change among 36 assessed windows. These losses justify testing placement independently of overlap. The 52 locked windows and reproduced archived decisions on all 104 flanks support the comparison. Flat selection isolates the slope effect, archived gradients provide the existing comparator, and the line-only fit tests whether a band adds predictive value. All band arms share the affine readout.

### Flank-only native profile prediction

2026-12-17 · 18:19 UTC · Registration · [Full entry](../cycles/journal.md#native-flank-boundaries-registration)

The primary sloping-band search will predict lower reserved-row mean absolute intensity error than all three controls and higher joint entry-fall and exit-rise support than both band controls, without fewer supported pairs across all 52 windows.

### Can two flanks predict the native edges between them?

2026-12-17 · 18:21 UTC · Measured result · [Full entry](../cycles/journal.md#native-flank-boundaries-result)

18 of 52 sites support every comparison. No common sites in T17, T25

### Can two flanks predict the native edges between them?

2026-12-17 · 18:23 UTC · Interpretation · [Full entry](../cycles/journal.md#native-flank-boundaries-interpretation)

Unresolved. Only 18 of 52 windows supported a common comparison, and two fields had none. The prespecified region-weighted effects on image error and transition support are therefore unavailable. Across all windows, the sloping band yielded 18 supported pairs (0.346), versus 5 (0.096) for gradients and 16 (0.308) for flat selection. The respective differences were +13 (+0.250) and +2 (+0.038). Availability was 52, 19 and 50, respectively. The line-only control covered all 52 and predicts no transitions. The supported-count condition was met, but efficacy remains unresolved.

### Flank-only native profile prediction · propose

2026-12-17 · 18:24 UTC · Literature review · [Full entry](../cycles/journal.md#native-flank-boundaries-followup)

Test whether a coherent neighbouring dark band captures the apparent edge estimator more often than an equally dark but spatially incoherent distractor. Biological TEM reconstruction uses continuity cues alongside human proofreading and encounters ambiguous locations (18834903). This motivates a controlled susceptibility test. Neither abstract establishes the proposed effect.

### Excluded by the acquisition rule · Can two flanks predict the native edges between them?

2026-12-17 · 18:28 UTC · Source decision · [Full entry](../cycles/journal.md#native-flank-boundaries-inputs)

The investigation requires fabricated competing bands and imposed offsets that alter acquired pixels. Matching and permuting those distractors does not remove their fabricated origin. The unchanged images and baseline measurements are permissible, but the synthetic competition violates the stated input restrictions. Independent anatomical references and new fields are needed only for later claims and are excluded.

## Related questions

- [Does following local tangents improve profile localization?](directional-continuity.md)
