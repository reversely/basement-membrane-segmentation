# Repeat course weighting on the second training draw

**Decision — replicate before combining.** The [registered prediction](protocol.md)
held on the first draw in [inner01](results.json), with T28 excluded.
On overlap, course weighting raised equal-region Dice from 39.35% to
39.78% and shortened the mean longest omission by 15.38 nm. Two of the
four regions gained Dice. Three had shorter omissions.

| Overlap comparator | Dice change | Relative Dice | Precision | Recall | Mean longest omission |
|---|---:|---:|---:|---:|---:|
| Uniform | +0.425 pp | +1.08% | −0.038 pp | +0.879 pp | −15.38 nm |
| Permuted | +0.635 pp | +1.62% | +0.131 pp | +1.266 pp | −23.06 nm |

## Where the mean conceals losses

| Region | Dice vs uniform overlap | Omission vs uniform overlap | Observed reversal |
|---|---:|---:|---|
| T01 | −0.050 pp | −9.26 nm | T05 and T11 improved length. T17 lost 11.88 nm. |
| T24 | +0.842 pp | −94.37 nm | T26 still missed 197.06 nm more than the original uniform grid. |
| T32 | +0.996 pp | −32.80 nm | T39 gained 2.07 Dice points while its omission grew 1.10 nm. T38 shortened its omission by 66.70 nm but lost 0.08 Dice points. |
| T40 | −0.086 pp | +74.91 nm | T44 gained 0.78 Dice points. T46 lost 0.95 points and its omission grew 151.74 nm. |

T46 also lost 2.55 precision points while gaining 0.77 recall points.
This is compatible with broader predictions missing the intended course.
The [preceding length audit](../../literature/morphology/rounds/missed-course/README.md)
found recurring losses in T01 and T24 after introducing overlap. The new
weighting only partly recovered those losses. Each T01 field still had
a longer mean omission than on the original uniform grid.

## How much did overlap help the weighting?

On the original grid the weighting gained 0.351 Dice points over uniform
and 0.462 over permuted. Subtracting those gains from the corresponding
overlap gains gives interactions of **+0.074 and +0.173 pp**. Adding
overlap to course weighting gained 2.148 pp. Most of that gain was
already present with uniform weights. The measured direction supports
using both changes together, with weak evidence for amplification.

[Segment-level retinal supervision](https://pubmed.ncbi.nlm.nih.gov/29993396/)
supports asking about location. [Weighted foreground losses](https://pubmed.ncbi.nlm.nih.gov/38544244/)
can favor true positives with similar average performance. The
[prior review](../../literature/morphology/README.md) documents competing
sensitivity and false discovery effects in tracer histology and residual
component errors at high overlap in CT. None establishes anatomical
continuity in these drawings.

## Next discrimination

Use the [recorded second draw](../../../../artifacts/reports/inner01/grid-repeat.json)
with seed offset 10,000, keeping T28 excluded. Fit the two original
assignments on identical new rows in four folds, preserving the original
features, unweighted scaler, solver and class mass. Reuse each matching
uniform comparator. Recalibrate each stride independently. This checks
sensitivity to sampling and a fresh permutation on the same eight fields.

Predict higher Dice and shorter average longest omissions against **both**
overlap controls. A tie or loss on Dice blocks advancement. A tie or loss
on omission length defeats the mechanism even if Dice improves. Keep the
original-grid interaction secondary. Check whether T46 again loses course
and whether T39 still supplies the T32 Dice gain. A repeat on these fields
cannot establish generalization to new tissue.

[Machine-readable decision and exact evidence](investigation.json)
