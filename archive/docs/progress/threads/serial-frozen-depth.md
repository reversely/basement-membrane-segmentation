# Do the TEM localization gains transfer to the marked serial face?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=serial-frozen-depth)

**Measured** · Face 0031 · 0.00% primary Dice. The primary missed its joint rule.

## What would distinguish the explanations?

On 0031, middle-block half-core overlap will exceed the archived serial Dice of 9.2634%, final-block overlap and middle-block original spacing. Measure both block contrasts, both spacing effects and their interaction. Report precision, recall, predicted area and paired marked-pixel gains and losses.

Hold every source cutoff fixed. Cross both encoder readouts with both tile layouts. Open the single drawing only after all clean predictions are sealed.

[Trial protocol](../experiments/serial-frozen-depth/protocol.md) · [Matched inputs](../experiments/serial-frozen-depth/registration.json) · [Measurements](../experiments/serial-frozen-depth/results.json)

## Observed outcomes

Single marked SBF-SEM face. Changes are against the prior serial detector. These arms are separate from the five-region TEM ranking.

| Arm | Dice | Precision | Recall | Dice Δ | Relative | TP | FP | FN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prior | 9.26% | 5.08% | 52.51% | Reference | — | 71501 | 1336051 | 64678 |
| block-6-original | 0.00% | 0.00% | 0.00% | -9.26 pp | -100.00% | 0 | 147 | 136179 |
| block-6-overlap | 0.00% | 0.00% | 0.00% | -9.26 pp | -100.00% | 0 | 107 | 136179 |
| block-12-original | 2.42% | 5.59% | 1.54% | -6.85 pp | -73.93% | 2097 | 35388 | 134082 |
| block-12-overlap | 0.73% | 2.64% | 0.42% | -8.54 pp | -92.14% | 575 | 21199 | 135604 |

[Source records](../experiments/serial-frozen-depth/results.json)

## Next decision

Replace the prior binary depth-by-overlap experiment with a paired continuous-score ranking diagnostic at fixed original spacing. Freeze both existing models and extract scores before thresholding. Compute non-interpolated average precision separately on each independently annotated face, then average paired differences within specimens and weight specimens equally. No retraining or target cutoff selection.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Trigger absent** · [On independently marked serial faces, do frozen middle-block continuous scores retain comparable precision–recall area to final-block scores despite near-zero recall at the source cutoff? Preserved ranking would favor miscalibration, while consistently poorer ranking would support loss of discriminative information.](../literature/agenda.md#after-serial-frozen-depth)

Existing clean images support score extraction and distribution checks only. Obtain frozen continuous-score access, independently sampled held-out lung specimens with serial faces, exhaustive blinded positive and negative adjudication within predefined evaluation regions, and specimen identifiers. Prespecify a specimen count adequate for the decision margin using independent pilot variance. Defer confirmatory testing until these requirements are met.

## Worklog

### Do the TEM localization gains transfer to the marked serial face?

2026-12-17 · 17:34 UTC · Evidence review · [Full entry](../cycles/journal.md#serial-frozen-depth-screening)

The frozen TEM primary scored 48.81% on five regions. Reading the middle block changed Dice by +1.42 pp against the final block.

### Admit a transfer test on the serial stack

2026-12-17 · 17:35 UTC · Investigator · [Full entry](../cycles/journal.md#serial-frozen-depth-assignment)

The registered frozen comparison is eligible. Exploratory five-region TEM Dice improved by 5.22 percentage points over the archive and 1.42 points over the matched final block. Compare blocks 6 and 12 at original and half-core spacing, holding the centerline objective, training examples, exclusions, five folds, frozen heads, source cutoffs and native inference conditions paired. Seal all seven planes before evaluation. Use the existing serial mask without refitting or tuning.

### Transfer both readouts without adaptation

2026-12-17 · 17:35 UTC · Registration · [Full entry](../cycles/journal.md#serial-frozen-depth-registered)

Freeze every decision across 7 serial planes before opening the drawing.

### Do the TEM localization gains transfer to the marked serial face?

2026-12-17 · 20:01 UTC · Measured result · [Full entry](../cycles/journal.md#serial-frozen-depth-measured)

Face 0031 · 0.00% primary Dice. The primary missed its joint rule.

### Where did recognition transfer?

2026-12-17 · 20:02 UTC · Interpretation · [Full entry](../cycles/journal.md#serial-frozen-depth-interpret)

The registered prediction is falsified. Middle-block overlap scored zero Dice, precision and recall, predicting 107 pixels, all false positives (coverage 0.00000567). Against the evaluation-exposed prior, Dice fell 0.092634, precision 0.050798 and recall 0.525052, with 71,501 marked pixels lost and none recovered. Against final-block overlap, the respective losses were 0.007281, 0.026408 and 0.004222, with 575 lost and none recovered. Middle-block original spacing tied on all three scores, with zero lost or recovered and 147 false positives.

### Serial recognition · defer

2026-12-17 · 20:03 UTC · Literature review · [Full entry](../cycles/journal.md#serial-frozen-depth-followup)

The next hypothesis is that frozen middle-block scores retain useful target-domain discrimination comparable to final-block scores despite failure at the TEM cutoff. Cross-acquisition visual correspondences make this plausible (31603817). The strongest local counterevidence is that both middle-block grids recovered zero marked pixels, while final-block original spacing retained 2,097 that middle-block original spacing lost. Persistent sparsity across six fields strengthens concern about representation failure. The positive overlap interaction arose from deterioration in the final block and provides no evidence of middle-block recovery.

## Related questions

- [Can centerline supervision improve the joint classifier?](centerline-joint-t28-0.md)
