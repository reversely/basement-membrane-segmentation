# Does emphasizing difficult unmarked tissue improve precision?

**Prediction.** Reassigning unmarked training weight toward the pixels
most likely to be called painted by the original W+E classifier will
increase whole-field Dice and precision against both uniform weights
and a within-field permutation. [Literature review](../../literature/examples/README.md)
and [design limits](design.json).

```mermaid
flowchart TD
    A["Original W+E head for each fold"] --> B["Uniform · Saved original predictions"]
    A --> C["Rank unmarked rows in each training field"]
    C --> D["Permuted · Four new fits"]
    C --> E["Hard · Four new fits"]
    B --> F["Compare held-out masks on the original grid"]
    D --> F
    E --> F
```

## Training assignment

Exclude T28. Rotate T01, T24, T32 and T40 as validation regions in
`inner01`. Use the identical first-draw 4,096 painted and 4,096 unmarked
rows per training field, the nine native W features, frozen encoder on
224-pixel cores, unweighted scaler and L2 logistic classifier with C = 1,
L-BFGS and 1,000 iterations maximum. Check the supplied parent head's
digest and reproduce its scaler from the training rows.

For each training field, compute the matching parent head's raw scores
on those same rows. These in-sample scores identify residual difficulty.
They cannot verify tissue identity. The intervention is one refit with
fixed weights. No validation image or drawing enters the ranking.

- **Hard.** Consider drawing two of the N unmarked rows uniformly with
  replacement and retaining the higher-scoring one, splitting ties evenly.
  Use the exact expected counts for N such draws so the coordinates stay
  fixed. For ascending rank r starting at one, the weight is (2r − 1)/N.
  Use average rank within ties. Each row keeps positive weight below two.
  The sum is N. Every painted row keeps weight one.
- **Permuted.** Shuffle exactly that unmarked vector within its field,
  keeping row order. Use PCG64 with the first child of SeedSequence
  initialized by the original numeric field seed. Recompute the score
  ranks for the corresponding fold. Keep the same permutation of row
  positions each time the field recurs. This matches class mass,
  dispersion and effective sample size.
- **Uniform.** Use the original committed W+E maps and training cutoffs.

Record per-field weight and logit digests, effective unmarked sample
count, unweighted and both weighted mean logits, training coordinate
digest, feature hashes, iterations and head identity. Select each new
threshold by maximizing equal-region Dice on complete training fields.
Use only the original grid for calibration and clean-image prediction.

## Decision before evaluation

Average fields within each region, then regions equally. Report Dice,
precision and recall changes in percentage points and relative Dice
gain against both controls. Inspect predicted pixels outside the drawing
(predicted minus intersection), missed paint (painted minus intersection),
faint-site reach and review losses by field. Keep opposing regional
effects visible.

Require higher mean Dice against **both** controls to advance. Require
higher precision against both to support the precision prediction.
Fewer predicted unmarked pixels at the cost of lost recall can indicate
mere contraction. Report that trade-off even with higher precision. A
permutation matching the gain leaves the importance of example choice
unproven. Missing arms, changed coordinates, changed scaler or failure
to converge invalidate the comparison. No anatomical specificity or
independent replication is claimed.
