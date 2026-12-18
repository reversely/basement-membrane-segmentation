# Does the centerline effect survive a new training draw?

[Experiment map](../../maps/README.md) · [Signed request](../model-investigations/specificity/five-nonlinear-head/report.json) · [First control](../../threads/foreground-five-nonlinear-head-grids.md) · [Funding and design](plan.json)

## What would change the conclusion?

In the earlier matched test the centerline objective left shorter missed
stretches on average than an equal number of painted foreground points.
It also scored higher Dice. The comparison used one draw. The investigator
requested new paired training samples and initialization seeds. The same
nine fields are available. The estimand is sensitivity to training randomness
conditional on these images. Independent specimens remain unavailable.

```mermaid
flowchart TD
    A["Signed request and complete five-region result"] --> B{"Centerline beats equal-count foreground on both mean omission and Dice?"}
    B -->|No| C["Record why no replication was authorized"]
    B -->|Yes| D["Investigator proposes two distinct public Valency queries"]
    D --> E["Screen all retrieved records, controls and limits"]
    E -->|Defer| C
    E -->|Compare| F["Freeze all five draws and reserve 100 logical fits"]
    F --> G["In each fold and draw, fit the ordinary tanh reference"]
    G --> H["Reproduce with penalty weight zero"]
    G --> I["Support every training skeleton site"]
    G --> J["Support equally many painted training sites"]
    H --> K{"Same coordinates, initialization, batches and scaler?"}
    I --> K
    J --> K
    K -->|No| L["Block the affected draw, withhold aggregate"]
    K -->|Yes| M["Recalibrate separately on training fields for both grids"]
    M --> N["Verify all nine drawings, both grids and all three scored arms"]
    N --> O{"All five draws verified?"}
    O -->|No| L
    O -->|Yes| P["One paired estimate per draw and a two-sided 95% interval"]
    P --> Q["Investigator explains the result, counterexample and next test"]
```

## Fixed contract

The controller checks the registration, result, investigator packet and
revision before admitting work. One investigator examines the measured
contrast and the strongest rival explanation. Two independent public
search requests go through Valency. The reviewer accounts for every
returned record and can compare or defer. All choices and inputs are
fixed before any new score is known.

Use five fresh paired draws. Derive three independent streams from a
SeedSequence keyed by the namespace, source registration and frozen
policy. One controls the balanced training coordinates, one initializes
the head and its epoch permutations, and one samples distinct painted
support locations. Add the field number to each coordinate and support
offset. Share seeds across arms and fold occurrences of a drawing.
Reserve four fits per held-out region per draw. The independently fitted
ordinary classifier must reproduce under zero extra weight. The primary
arms use unit weight and differ only in the location of the additional
support. All training drawings have the same number of points in those
two arms. No held-out drawing contributes to features, sampling,
calibration or parameter updates.

Use the original nonlinear head, head width, epochs, batch size, scaler,
frozen final encoder features, native channels, accepted loss revision,
label definitions and training-only threshold sweep. Evaluate original
and overlapping token grids. Keep per-field predictions, longest missed
runs, Dice, precision, recall, skeleton recovery, faint reach, route
preference, profile error, ten-slot retrieval and seam diagnostics. Verify
the original archived comparator. Retain the raw and transformed model
states required to reproduce the projection.

## Interpretation

For each draw, subtract the foreground result from the centerline result
on the same fields. Average field differences within each region and
weight the five regions equally. The primary endpoint is longest missed
run in nm on the overlapping grid. Also show the field-weighted estimate,
each omitted-region estimate, original-grid result and paired grid
interaction. Report T40 explicitly and flag repeated adverse effects.

Aggregate **only** the five new paired estimates. The motivating result
is excluded. Use the two-sided Student t interval on the mean across
draws with four degrees of freedom. Its small-sample interpretation
assumes independent, approximately normal draw effects conditional on
these fixed fields. Publish the five observations so this assumption
can be inspected. A nonnegative mean rejects the directional hypothesis.
A negative mean with upper endpoint at or above zero is inconclusive.
Only an interval entirely below zero supports reproducibility across
these draws. Apply the opposite sign rule to Dice separately. Show
absolute points and relative percent. An isolated high score cannot
become the fixed leaderboard winner. No interim look, substitution or
early positive stop is eligible. A failed or missing draw leaves the
aggregate unavailable.
