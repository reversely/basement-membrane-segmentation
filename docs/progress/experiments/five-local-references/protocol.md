# Can local training references recover the right membrane course?

17 December 2026 · [Plan](../../cycles/training-references/plan.json) · [Evidence and Valency searches](../../maps/reference-recognition.md) · [Method](../../../INTERPLANE.md) · [Competing depth readouts](../../maps/depth-readouts-result.md)

## When to open the comparison

Use the [matched training panel](../../experiments/centerline-joint-t28-0/results.json).
The frozen block 6 classifier with hard-example weights (M) scored 48.81%
five-region Dice. The same head without those weights (B) scored 48.08%.
The supervisor reconstructs their paired scores from native field counts.
Require positive mean Dice change and at least two regions where precision
rose while recall and route preference P both fell. T01, T28 and T32
qualify. P compares a drawn course with its reflection without using the
operating cutoff. T40 improved and remains in every comparison. The
investigator must address the strongest counterexample and decide
whether this particular experiment is supported.

**Prediction.** A local collection of painted and unmarked examples will
recover some missed routes without sacrificing whole-field localization.
The [late depth average](../../experiments/five-split-depth/results.json)
reached 52.30% on this panel. Include it as a required control. A gain over
the parent alone cannot establish the added value of local retrieval.

## What the reference bank can see

Use the five registered held groups, nine TEM drawings and training
coordinates of M and B. No newly fitted classifier, encoder pass, serial
data, target prompt or target pseudo-label is authorized. Authenticate
the supervision patch, weights, inputs, trained states and overlap grid.
Construct unit-length vectors from the 384 middle-block channels of
each sampled training row. Within each 224 px core form a unit centroid
for each present class. Ignore the original example weights when forming
centroids. Keep field, region, pitch, coordinates, labels and checksums.

Exclude the held group from all training operations. When projecting
a training query, also exclude its entire acquisition region from the
bank. The original classifiers retain their recorded training exposure.
For each clean query token compute cosine similarity to the permitted
prototypes. In each field subtract the maximum unmarked similarity from
the maximum painted similarity. Share exact ties at float32 precision.
Average fields within source region, then regions equally. Use the
registered 18 × 18 crop, bilinear pixel-centre placement and averaging
over 224 px cores on a 112 px stride. This gives N. Compute G with
the same descriptors and mean similarity per class in place of maxima.

Preserve the winning prototypes through every interpolation and overlap,
including all ties. Retain source pitch and matching-pitch fields for
each target. T05 has no same-pitch source. A similar feature vector
cannot by itself establish boundary placement or scale invariance.

## What competes on the same native pixels?

Let R be the within-image fractional midrank, with a tie assigned its
mean rank minus 0.5, divided by pixel count. Addition below means an
equal average of the two ranked maps. Cutoffs for new maps maximize
equal-region training Dice separately in each fold.

| Arm | Map | What it tests |
|---|---|---|
| local, primary | R(M) + R(N) | Nearest local support |
| mean | R(M) + R(G) | Whether nearest selection adds value |
| shift | R(M) + R(half-field roll of N in both axes) | Spatial correspondence |
| paired | R(M) + R(B) | Another native classifier with identical fusion |
| rank | R(M) | Normalization alone |
| nearest | N | Retrieval without a fitted readout in the score |

Retain raw M, B, the logit average of the frozen middle and final heads,
and the overlap archive with their own original cutoffs. Reproduce M
and B calibration on each training set. Reject mismatched projections,
features, masks, source identities, comparison thresholds or counts.

```mermaid
flowchart TD
  A[Paired M and B counts in five regions] --> B{Recurrent recall and route losses}
  B -->|No| C[Close without fitting]
  B -->|Yes| D{Independent admission}
  D -->|Defer| E[Keep evidence and reason]
  D -->|Compare| F[36 fold-specific banks]
  F --> G[36 training queries excluding both groups]
  G --> H[Check two anchors and calibrate six maps per fold]
  H --> I[Seal nine held fields including source traces]
  I --> J[Independent evaluation with nine controls]
  J --> K{Higher Dice than every control}
  K -->|No| L[Reject the proposed gain]
  K -->|Yes| M{Two triggered regions recover recall and route together}
  M -->|No| N[Report a mixed result]
  M -->|Yes| O[Retain for controlled confirmation]
  L --> P[Investigate the strongest alternative]
  N --> P
  O --> P
```

## Decision and cost

Keep original scores and count each field equally within a region, then
each region equally. Require strictly higher unrounded five-region Dice
than **every** control and improvement over M in both recall and P within
at least two of the triggered regions. Report absolute points, relative
change, regional signs, precision, omission, fixed-area recovery, faint
reach and route preference. Keep the original prediction on failure.
The registered primary cannot be swapped for a diagnostic after scoring.

The T01 calibration rehearsal processed six training fields in 227.12 s,
206.72 CPU s and 806,907,342 stored bytes. It used no held query. The
full limit covers 36 bank jobs, 36 training projections, 40 calibrations,
nine sealed predictions and nine evaluations. Reserve up to six elapsed
hours, 20 CPU hours and 24 GB. Allow two attempts per job and zero fits.

After release, the investigator interprets evidence against its forecast
and requests two distinct Valency searches covering the mechanism and
its competing explanation. Preserve both records and a controlled
successor, deferral or closure. Reused drawings support a development
comparison. They cannot establish prospective performance, an external
ranking or the physical width of basal lamina.

[Signed admission](../../cycles/training-references/references/assignment.json)
