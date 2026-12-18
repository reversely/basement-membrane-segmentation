# Can one head use two depths without losing T40?

[Eligibility](../../cycles/shared-readouts/representation/screening.json) · [Investigator admission](../../cycles/shared-readouts/representation/assignment.json)

The fixed 8+8 split will beat the parent and every required comparator on unrounded equal-region overlap Dice. Against the parent, T38 and T46 recall will increase under both calibration rules, T46 Dice will improve, and neither T32 nor T40 will lose regional Dice. Reversed assignment will retain a positive gain over the parent.

# Joint classifier follow-ups on the five reused regions

[Execution budget](../../cycles/shared-readouts/plan.json) · [Shared parent](../../experiments/centerline-joint-t28-0/registration.json) · [Independent evaluation](../../experiments/centerline-joint-t28-0/results.json) · [Depth evidence](../../maps/frontier-representation.md) · [Sampling evidence](../../maps/frontier-sampling.md)

The comparison asks whether a better model can recover marked membrane lost by
a useful change. It uses the same nine human lung TEM drawings, the same five
region exclusions and the same initial pixel draw as the joint classifier.
These are exploratory comparisons. They cannot supply an independent-specimen
estimate or replace the private searches. The request for new drawings remains open.

## Admission and interpretation

```mermaid
flowchart TD
    A["Recompute native counts for the supported joint parent"] --> B["Remove one factor with and without centerline supervision"]
    B --> C{"Positive mean Dice in both and recurring recall loss in two or more regions?"}
    C -->|No| Z["Record the failed criterion and stop this branch"]
    C -->|Yes| D["Investigator reads the matched effects, Valency screen and counterevidence"]
    D -->|Defer| Z
    D -->|Compare| E["Freeze protocol, rows, code, arms, controls and resource reservation"]
    E --> F{"All required manipulations valid?"}
    F -->|No| U["Keep unresolved, no score and no promotion"]
    F -->|Yes| G["Fit, calibrate on training fields, seal all maps"]
    G --> H["Independent native counts, omissions, matched recall and route evidence"]
    H --> I["Score reviewer states finding and falsifier and requests two Valency searches"]
    I --> J["Investigator screens articles and records a distinct next test or closes the question"]
    J --> K{"Both registered primaries beat their required controls?"}
    K -->|No| L["Keep each finding visible, no joint fit"]
    K -->|Yes| M["Review the interaction, using both measured singles and shared parent"]
    M -->|Admit| N["Fit five joint heads and measure the difference of differences"]
    N --> I
```

The source is the centerline-supervised tanh head with the course weight,
the middle encoder block and hard-example ranks. The controller recomputes
all native contrasts from released counts. Each single factor must raise
mean equal-region overlap Dice with and without centerline supervision
and reduce recall in at least two of the same regions under both objectives.
This recurrence rule uses distinct exclusions from the *same* images. The
literature maps document the review of the observed deficits before the test.
These questions and regional checks are informed by the parent results.

An arm may run only after an investigator reviews the exact score packet
and screened method, including the cases against it. The investigator
must accept both fit and data availability and specify a falsifier.
No fit is commissioned for a negative admission decision. Reviewers never
choose arm order, field identity at inference, thresholds, scores or
eligibility. An admitted job runs in the attached desk. Only one investigator
turn is active. The controller admits one comparison from this plan at a
time, subject to global capacity. The 30-fit ceiling includes 15 depth
fits, ten rank fits and five conditional combination fits. Every completed
comparison returns the actual effects and costs for a separate interpretation.
A pair of contrasting public Valency queries and a screen of each distinct
hit are required before recording a successor proposal. A proposed method
outside these registered operations needs a new controlled test.

## Constants for every arm

Recover the signed training loss from the verified implementation store.
Freeze all input images, calibration, native W channels, encoder features,
sampling coordinates, labels, class weights, drawing skeletons, training row
order and seeds except the explicitly named intervention. Validate both
scalers, input identities, site counts and digests against the released
fits. Every new training run uses the same 393 by 16 first matrix, 16 biases,
one output and its bias, with 6,321 trained parameters. Use the original
AdamW settings, 12 epochs, batch size 1,024, and the same initialization
and permutation fingerprints. The training-only centerline term is the mean
of the per-drawing mean missed probability, with coefficient one. Validate
native predictions against direct projection at the sampled training rows.

Use the two recorded token grids. Primary inference averages coincident
logits after applying the tanh model per view at 112-pixel stride. Retain
224-pixel stride as the original-grid check. For each arm, grid and fold,
choose the tied-score cutoff maximizing equal-region Dice on the other
regions, preferring the higher cutoff. Verify that calibration reproduces
the parent. Separately set the primary arm's cutoff to come closest to the
parent's training recall, using higher training Dice and then higher cutoff
to resolve ties. Report the achieved rate and residual. This diagnostic
does not select the ranked operating point. Seal every prediction before
the independent evaluator opens the held drawings.

## Three registered questions

1. **Depth.** Project frozen block 6 into units 1–8 and block 12 into units
   9–16 of the same head. Both receive the same native features and share the
   output and loss. Require higher overlap Dice than the active parent,
   its full registered control set including the alternate depth, a single
   head trained on the channelwise arithmetic mean of the two raw inputs,
   and an equal average of the two released single-depth logits calibrated
   on training images. The latter has twice as many fitted parameters.
   Reverse the assignment of the initialized columns as a sensitivity test.
   A nonpositive gain from that reversal makes assignment stability fail.
   It is never a replacement primary. For recovery require higher T38 and
   T46 recall under both calibration rules, higher T46 Dice and no regional
   Dice loss in T32 or T40 at the primary operating point.
2. **Ranking.** Keep the complete set of actual unmarked rows and teacher
   weights. Group by original 224-pixel core including clipped edges.
   Order the rows by within-core midrank percentile, then teacher score,
   then native pixel index. Reassign the original sorted weights in that
   order. Compare with the same rule applied to equally sized groups in
   sample order, the parent and all its controls including removal of hard
   weighting. Preserve the marked weights. Before fitting, require distinct
   assignments and a lower average total variation between core row and
   weight shares than both ordered and original assignments in every fold.
   Report weighted teacher logits. The observed drop in difficulty is a
   competing explanation. Require higher mean recall than both the active
   and sample-order controls and an increase over the active model in at
   least two regions with recurring losses. Report any loss of T40 Dice or
   recall, route preference or mean longest omission as a trade-off.
3. **Combination.** After both registered singles beat every required control,
   present their actual results and costs for a separate admission. Combine
   the original split and spatial ranks. Compare against both single changes,
   their common parent and the parent's controls. For each metric report
   joint minus split minus spatial plus common parent globally and per region.
   A positive Dice interaction is evidence of greater-than-additive change
   on these drawings. A higher joint Dice alone cannot establish that.

For all three questions, the fixed score is the unrounded mean of five
region means. Average fields equally within regions. Advancement requires
strictly higher primary overlap Dice than every required control. Keep
mechanism checks separate from the mask result. Report field effects,
five regional signs, five leave-one-region-out changes, percentage points
and relative changes, precision, recall, profile error, faint reach, route
preference, longest missed length and review retrieval on both grids.
Missing evidence cannot support advancement. Unmarked pixels have unknown
biological status. Do not infer anatomical specificity from agreement with
these incomplete drawings.
