# Does a single training cutoff travel between fields?

The [plan](../../cycles/verified-field-calibration/plan.json) concerns basal lamina recognition. The mechanism is
a displacement of the **entire field's score distribution**. The strongest
alternative is real variation in tissue prevalence or annotation coverage.
The detector may also rank the wrong structures regardless of the cutoff.

## Why this is an exploratory comparison

The late control combines two frozen depth maps at each native pixel.
We inspected all nine published fields before choosing the trigger. On
both grids require selected area at least 3/2 of painted area in the same
fields in two regions and at most 2/3 in fields in two others. Require four
different regions overall and one opposite pair across groups at identical
physical pitch. Recompute the rates and use integer inequalities on counts.
Selection after inspecting results makes this a hypothesis test on reused
tissue. The two grids are measurements of the same acquisitions.

## Fixed inputs and cutoffs

Use the original group splits and both raw heads. The spatial comparison
publishes a reusable bank of both training projections. Wait for its cost
fold and remaining projection jobs to publish. Whether the spatial filter
improves Dice has no role in eligibility. Match every job to its ledger
and published hash. No residual scorer enters this comparison. Each of
the 36 training field and fold pairs must use the two heads that excluded
the current group, even if a prediction for the same field already exists
under a different group. Do not rerun the encoder or fit another head.

For each clean native field separately let Z be the late map stored in
float32. Let m be its median over all pixels, averaging the two central
values in float64. Use precisely four transformations.

| Arm | Value before float32 storage | Interpretation |
|---|---|---|
| Late | Z | Frozen unmodified comparator |
| Centered | Z − m | Sole primary. Subtract a possible field displacement. |
| Opposite | Z + m | Test the opposite direction on the same scale. |
| Midrank | (number below Z + half the number equal) / field pixel count | Control for selecting about the same area per image. |

Do this independently on the original and overlap grids. For each arm,
grid and excluded region maximize mean training Dice, with equal region
weights and equal weights within each region. Keep score ties together
and use the higher threshold for tied optima under the registered sweep.
Commit all 40 cutoffs. Reproduce the ten raw thresholds, all training
rates and all raw training logits. Preserve the late field byte for byte
on deployment. No per-site, held-group or label-dependent adjustment.

```mermaid
flowchart TD
  A["Released late field counts"] --> B{"Two directions and a shared pitch?"}
  B -->|No| C["Close this screen"]
  B -->|Yes| D["Verify 36 frozen projection pairs"]
  D --> E{"Independent admission?"}
  E -->|Defer| F["Record the unresolved requirement"]
  E -->|Compare| G["Fit zero heads and calibrate 40 training cutoffs"]
  G --> H{"Raw cutoff and rate match in all ten cells?"}
  H -->|No| I["Stop and diagnose the changed source"]
  H -->|Yes| J["Seal 9 held fields with both grids and four methods"]
  J --> K["18 paired evaluations of the native fields"]
  K --> L{"All overlap comparisons and safeguards pass?"}
  L -->|No| M["Keep every loss and close the forecast"]
  L -->|Yes| N["Consider independent replication"]
```

## Measurement and decision

Freeze the full set of nine predictions and worklists before revealing
any held drawing for this comparison. Retain the original mask. Report
selected divided by painted area, recovered and lost marks, added and
removed unmarked pixels, precision, recall and longest missed course in nm.
Recheck precision on T38 and recall on T46 regardless of the result.

A monotone transformation cannot change the order of untied scores
except by merging levels at storage precision. Verify all equal-score
blocks. Account for cutoff changes in float32 relative to float64 and
show any resulting changes in equal-area skeleton recovery at 1%, 2%
and 4%. A different interpolated profile is possible under a nonlinear
rank transformation. Inspect the separate placement metrics.

Region-balanced overlap Dice must strictly exceed late, opposite and
midrank. Its gain over late must remain positive on the original grid and
after dropping each region once on overlap. Overlap precision and recall
cannot fall and mean longest omission cannot increase against late.
Keep the archive comparison separate. Stop on failure without adjusting
the offsets. A positive result warrants replication and supplies no claim
about edge accuracy, independent generalization or biological prevalence.

[Signed admission](../../cycles/verified-field-calibration/centering/assignment.json)
