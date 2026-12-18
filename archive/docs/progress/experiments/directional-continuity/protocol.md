# Does following local tangents preserve the image profile?

The [paired depth investigator](../../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json) proposed a spatial test after depth fusion increased overlap and worsened profile fidelity. The [later controls](../../cycles/model-investigations/fusion-controls/encoder-depth-repeat/report.json) failed to attribute the overlap change to contrast gating. This study asks whether moving information along the putative membrane can localize the response better. A second investigator may decline this design before any score is computed. The harness owns admission and the outcome.

## Who and what enter

Use the two released coordinate draws and the eight original validation images from the four development regions outside T28. A drawing belongs to the same partition as in the source predictor. Keep both draws together. Verify both sets of logits against the original fitted heads, thresholds and receipts. Run no new fits. Inspect the [source ledger](../../maps/directional-sources.md) for the partitions and calibration details.

```mermaid
flowchart TD
    A[Signed literature proposal and failed fusion controls] --> B{Two verified draws and investigator approval?}
    B -->|No| C[Record the missing condition and stop]
    B -->|Yes| D[Register every arm and decision rule]
    D --> E[Project only the training fields with each frozen middle head]
    E --> F[Replay the original calibration and rank four aligned settings]
    F --> G{Complete training support for a setting in each fold?}
    G -->|No| H[Report the unresolved folds]
    G -->|Yes| I[Lock settings and emit all clean validation maps]
    I --> J[Verify all prediction receipts before evaluation]
    J --> K[Measure each arm at its frozen operating cutoff]
    J --> L[Bracket the median positive score on every drawing]
    L --> M{Is the common recall attainable for every arm and field?}
    M -->|No| N[Mark the mechanism unresolved]
    M -->|Yes| O[Compare profile error, reach and Dice in each draw]
    O --> P[Apply six paired comparisons and the T40 consistency check]
    P --> Q[Commission an interpretation with exact counterexamples]
    K --> Q
    N --> Q
    H --> Q
```

## Operator and training choices

Block 6 is the untreated anchor. Keep the original gated blocks 6 and 9 as a second reference. Propagate block 6 logits once using the [image-only operator](../../maps/directional-filter.md). Rotate the direction by 90 degrees, shuffle the axes with the numeric field seed while retaining each pixel's confidence, average around the circle or weight the circle by contrast alone. Give those four controls the aligned operator's support, confidence, total mixing weight and border rule.

For each draw and held region, calibrate **only** on its original training fields. Verify their original sweep and sample identities. Use the two Phase 4 physical scales, 50 and 100 nm. At full confidence mix equal parts centre and neighbours or use neighbours alone. Zero mixing reproduces the frozen anchor. For each of the four settings measure the aligned map at the common recall below. Exclude any setting with an unsupported training field. Minimize the equal-region mean of field errors. Break ties by higher equal-region Dice, then smaller strength, then smaller radius. An empty choice in any fold leaves the comparison unresolved. Freeze all eight selections before predicting any validation map.

## Two distinct readings

1. **Primary diagnostic at 50% marked recall.** Use the median marked-pixel rank on each field, a central quantile fixed independently of all achieved recalls. At each distinct positive-pixel logit include every pixel at or above that value. This gives the smallest mask reaching that step without splitting ties. Use an exact point or interpolate the endpoint measurements linearly between the two adjacent attainable recalls. Save both cutoffs, counts and weights. Never extrapolate, drop a difficult field or synthesize a fractional mask. This diagnostic uses the held drawing. Its thresholds cannot be deployed.
2. **Frozen operating point.** Apply the unchanged training cutoff of the middle head to every propagation and the anchor. Apply the adjacent head's own original training cutoff. Verify that the original references reproduce their published pixel counts. Report Dice, marked precision, recall and placement separately. Do not use these outcomes to change the common recall or select settings.

Use the existing 100 nm normal search on drawn profiles. Among reached sites, measure the median absolute change of 100 nm image contrast between the reference centre and the admitted score peak, in original grey levels. Report displacement and reach alongside it. Use the arm's threshold for admission. The historical top-area rule would answer a different question. Also compare errors on the intersection of reached sites across all contributing endpoints for each pair. An empty intersection is explicitly unavailable. This sensitivity check cannot override the primary test.

## Fixed decision and limits

For each draw, compute aligned minus comparator on every field, then average the eight field differences. Require a **strictly negative** mean error difference against all four controls and both frozen references. Also require no loss of equal-region Dice against block 6. Give equal weight to regions after averaging fields within each region. Report both field and region means and the relative Dice change. Both draws must pass. Separately reject consistent field benefit if error rises against block 6 on either T44 or T46 on either draw. Do not promote an unresolved or inconsistent result. Expose per-field deltas, achieved recall, profile counts and mixed outcomes even on rejection.

The two draws change training coordinates on previously inspected fields. They do not replicate tissue sources. Image contrast is a placement proxy. No anatomical false-positive rate, thickness accuracy, generalization, adaptive holdout result or five-region leaderboard position can be inferred. A favorable diagnostic requires a separate prospective operating-point test before transfer. The signed review may request a new controlled question supported by the scores. The investigator cannot change the decision or authorize extra fits.
