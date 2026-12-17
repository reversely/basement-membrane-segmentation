# From an investigator's proposal to a paired test

[Machine contract](refinements.json) · [Development decisions](decisions) · [Screened methods](reviews) · [Journal](../journal.md) · [Scoring definitions](../../../NOMAD_Phase_4.md)

A regional failure can recur even when a model improves the mean. This extension tests the methods proposed after the independent training draws. It uses development evidence alone. It has no access to the five-region releases for method selection.

```mermaid
flowchart TD
    D["Two positive draws against both original controls"] --> V["Reconcile the investigator decision, Valency receipt and included papers"]
    V --> A{"Do inputs and an operator exist?"}
    A -->|No| N["Defer with the missing measurement"]
    A -->|Yes| R{"Same region loses Dice and recall twice?"}
    R -->|No| X["Close without a trial"]
    R -->|Yes| Q["Investigator checks both scores and the entire recipe against the proposal"]
    Q -->|Different question or missing data| N
    Q -->|Exact and feasible| L["Freeze both draws and every matched control"]
    L --> B["Boundary calibration on fixed logits"]
    L --> F["Local contrast fusion of frozen representations"]
    B --> C["Score all fields, original models, shuffled and active controls"]
    F --> C
    C --> P{"Beats every required Dice control on both draws?"}
    P -->|Yes| T["Separate common five-region assignment"]
    P -->|No| S["Stop promotion"]
    T --> U["Investigator examines mechanism, failures and measurement costs"]
    S --> U
    U --> H["Two targeted Valency searches and a recorded next test or closure"]
```

## Admission and scope

Require a repeat ordered by a signed investigator decision, the registered second draw, positive Dice effects against both original controls on both draws, and a subsequent decision to research with a screened, sourced proposal. Inspect all such proposals in completion order. A proposal without its required data or operator is deferred. In particular, an unmarked location has no independent anatomical judgment here.

For an eligible operator, identify regions with strictly worse Dice **and** recall on both draws against its regional control. Choose the largest mean recall deficit, resolving exact ties by group ID. In that region identify fields losing Dice to the field control twice. Use the largest mean deficit for the field-specific prediction, resolving ties by field ID. Require a recurring field for fusion. Report all fields of the selected region. The area investigator sees the original two results, labels available, proposal, references and complete recipe. It must establish exact correspondence or defer. It cannot change thresholds, models or eligibility.

Each comparison keeps the four original folds. Exclude the search region throughout. Within each fold use only its three training regions for fitted quantities, including thresholds. The other region supplies the test fields. Use both existing coordinate draws. A drawing marks positives. Outside it a prediction consumes area in Phase 4 Dice and has unknown anatomical identity. Efficacy is mean field Dice within a region, then the unweighted mean across regions. Show absolute percentage-point and relative changes, precision, recall, route preference, faint reach, profile error and Q10. Report any structural cost even on a positive mask decision. The repeated draws probe training sensitivity on previously studied fields.

## Classifier · local decisions at the original boundary

Reuse the fitted identity and tanh heads without training. Verify the original fit and prediction receipts. Project each training field with that fold's state. The target is identity's original equal-region training recall. Independently for each head compare the original threshold, a global recall-targeted threshold, two recall-targeted thresholds on a contour band and the same fit on a shuffled band. The shuffled band has exactly the original area in each field.

Find the inner contour of the original positive prediction with eight-connectivity. Treat outside the image as background. Dilate the contour by one frozen encoder patch pitch (14 native pixels) using Euclidean distance. Use a full permutation of flattened pixels by NumPy PCG64 seeded by the numeric field ID, shared across heads and draws. No drawing supplies the band. Test the same grid around each head's original logit threshold, from −4 to +4 logits in 1/32 increments including zero shift. Include the training minimum and the first float32 above the training maximum for full and empty endpoints. Global calibration uses a common threshold inside and outside. Local calibration permits the inside threshold to be lower or equal. Maximize equal-region training Dice subject to reaching the target recall. On numerical ties within 1e−12 prefer the higher outer threshold then the higher inner one. Freeze both values for the test field. Spatial ranking uses the logit minus its assigned threshold. Global ranking uses the unchanged logit.

Measure spatial tanh against original tanh, global tanh, shuffled tanh and spatial identity. Require strictly better Dice than all four to advance a draw. The localization prediction specifically requires improved mean and target-region Dice over global tanh, a smaller target-region recall deficit against the corresponding identity calibration than before, and better mean Dice than spatial identity and shuffled tanh. A retained structural cost remains unresolved. A score increase cannot by itself identify the mechanism.

## Representation · contrast-weighted fusion

Reuse the source's aligned original-grid block 6, 9 and 12 features with the same final LayerNorm applied separately to each block. At every native pixel measure the Euclidean distance of its feature vector from the mean vector of its eight neighbors. Reflect at the field edge. Derive the empirical percentile of each block's contrast using that fold and draw's actual training pixels only, with half weight on equal values. Assign block 12 its percentile divided by the sum of its and block 6's percentiles. Give each one half when both vanish. Mix aligned vectors at their original 384-channel width, then fit the same standardized linear W+E model on exactly the original pixels. Keep all nine native channels.

Compare single blocks 6 and 12, uniform 6+12, gated 6+12, identically gated 6+9 and a within-field permutation of the 6+12 weights. Use the same permutation convention as the boundary study. Fit four new models per fold and draw. Verify the two original parent masks against the released counts. Use the original equal-region training Dice cutoff policy. Separately sweep for the nearest achievable training recall to block 6 at its original threshold, preferring better training Dice then the higher threshold on ties, for all six arms. For recall, a newly reached painted pixel is the only event that can change the rate. Among cutoffs with that recall the highest cutoff maximizes Dice. This permits a sweep over distinct painted scores with all predictions counted at each cutoff. Report residuals and realized validation recall. This test cannot force equality of held-out recall.

Advancement requires higher original-policy Dice than all five controls. Spatial selection additionally requires retained advantages against the single, uniform and shuffled controls at matched training recall, better target-region recall and target-field Dice than block 6, and no decline in route preference against block 6. Block 12 specificity requires beating the gated 6+9 control both before and after recall matching. Report those two judgments separately.

## Dispatch and closure

Reserve both draws before dispatch, at most 32 new development fits in total. Each draw has its own ledger, finite resource caps and complete prediction barrier. Neither can change the other's design. The controller admits a separate common comparison only for a positive Dice decision on both draws. It must preserve every required control and an unchanged common archive. Its results remain outside the development interpretation. After each completed pair an investigator must identify the largest failure, distinguish a failed mechanism from a useful score, and formulate a mechanism search and a contrary-evidence search. Screen all returned IDs before proposing a distinct method. The controller allows a single investigator and at most three numeric trials across the entire cycle. A blocked lease is visible and cannot authorize a result.
