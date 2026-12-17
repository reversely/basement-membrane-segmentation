# Does equal weight along a drawn course reduce long omissions?

[Original proposal](../../literature/agenda.md#course-weighting) · [Observed lengths](../../literature/morphology/rounds/missed-course/lengths.json) · [Overlap thread](../../threads/overlap.md) · [Design](design.json)

## Why this trial

With T28 excluded from `inner01`, overlap improved mean Dice by 2.07
percentage points on the first draw. The [registered length comparison](../../literature/morphology/rounds/missed-course/protocol.md)
found longer missed sections of the drawn course in two of the four
development regions. The mean of the longest omission per chain rose
128.17 nm in T01 and 291.43 nm in T24. The same regions lost 124.59 and
336.32 nm respectively on the second draw. T24 gained Dice on both draws.
The same tissue appears twice. This is a check on the sample draw.

A wide region of paint can give one location many more sampled positive
rows than another. The hypothesis is that allocating equal weight to each
represented location will recover missed stretches and improve mask
overlap. [Retinal segment-level loss](https://pubmed.ncbi.nlm.nih.gov/29993396/)
motivates the question. [A controlled comparison of weighted losses](https://pubmed.ncbi.nlm.nih.gov/38544244/)
warns that true positives can improve while the overall result changes
little. Neither study demonstrates this particular intervention in lung TEM.

## Matched design

```mermaid
flowchart LR
    A[Same training rows] --> B[Uniform weights, saved parent]
    A --> C[Permuted weights, four fits]
    A --> D[Course weights, four fits]
    B --> E[Original and overlapping grids]
    C --> E
    D --> E
    E --> F[Compare masks and missed lengths]
```

Exclude T28. Rotate T01, T24, T32 and T40 through validation, leaving three
training groups per fold. Use only the original training draw with field
number as seed. Bind its coordinate digest to the archived W+E receipt.
Every arm uses the same 4,096 painted and 4,096 unmarked samples per
training field. Keep the nine native W features, frozen encoder features
on the original 224-pixel grid, unweighted feature standardization and
L2 logistic head with C = 1, L-BFGS and a 1,000-iteration ceiling. Change
only the row weights passed to the classifier.

1. **Uniform** uses the two committed W+E predictions in each fold.
2. **Course** thins each training drawing using the existing Zhang–Suen
   routine. Assign each sampled painted pixel to its nearest skeleton
   pixel on the same eight-connected painted component. Use Euclidean
   distance and resolve ties by row then column. The two calibrated axes
   have equal pitch in each eligible field. For N painted rows representing
   K distinct skeleton pixels, a row assigned to a pixel with n sampled
   rows receives weight N/(K × n). The positive weights sum to N.
   Every unmarked row retains weight one.
3. **Permuted** reassigns exactly the same positive weights over the
   positive rows of the same field, in their original sampled order.
   NumPy PCG64 uses the first child of SeedSequence(field number) for
   this permutation. Reuse the same assignment whenever that training
   field recurs in a different fold. This matches weight dispersion,
   field mass, class mass and effective sample size while breaking the
   intended association with location.

Record represented and unrepresented skeleton counts, weight ranges,
effective sample size, assignment digests and optimizer iterations.
Unequal weights across components remain possible. This tests sampled
site occupancy, with no claim of equal weight per component or per
physical nanometre. A missed unsampled location receives no training row.

## Predictions and release

Use each fitted head twice. Predict the original 224-pixel grid and the
overlapping 112-pixel grid with the same frozen features used by the
corresponding parent. Average coincident scores on the overlapping grid.
For each arm and stride, independently choose the threshold maximizing
equal-region Dice on complete training images. Preserve both cutoffs.
Inference receives the clean validation image and calibration only.
Seal all eight fits and both score maps for each of 16 validation
appearances before comparing them to the evaluation drawings.

## Decision rule

The primary comparison is **course versus uniform with overlap**. The
matched attribution check is course versus permuted with overlap. Report
the change in whole-field Dice, precision and recall for both comparisons.
Calculate relative Dice gain as the paired mean difference divided by
the comparator mean. For all differences, average fields within each region
and then give each region equal weight.

For the mechanism check, record the longest consecutive section missed by
the calibrated mask along each reference chain. Each chain point contributes
half of each incident physical step. Include a zero when the entire chain
is covered. Average chain maxima within the field before the same paired
regional aggregation. Report field and region reversals. Retain the
original reference skeleton recovery, faint-site reach, route preference,
profile error and review retrieval as explanatory measurements where
available. A mask omission is an algorithmic error against a drawing.
It supplies no diagnosis of a tissue interruption.

| Observed outcome | Interpretation |
|---|---|
| Mean Dice rises and mean longest omission falls against both controls | Supports the predicted effect of assigning weight by location. Preserve any contrary regional effects. |
| Mean Dice rises against uniform but the permutation matches or exceeds it | No demonstrated gain from the geometric assignment. |
| Mean Dice rises without shorter omissions against both controls | A segmentation gain can remain useful. The proposed mechanism lacks support. |
| Omissions shorten while mean Dice fails to rise against uniform | Record the local trade-off. The candidate does not advance on segmentation. |
| Missing comparison, unmatched rows, changed features or failed fit | Incomplete or invalid evidence. Never select from a partial pair. |

Measure the interaction by subtracting the original-grid course effect
from the overlapping-grid course effect against the same comparator.
Show the analogous contrast against permuted weights and compare the
combined method with course weighting on the original grid. These
comparisons cannot replace the primary result after release.

Eight new fits cover both arms. The [resource limits](design.json) cover
two attempts per job, four CPU hours, two elapsed hours and 8 GB. This is
a prospective development comparison of a new weighting rule. Preserve
all earlier decisions and keep outer scores out of this experiment.
