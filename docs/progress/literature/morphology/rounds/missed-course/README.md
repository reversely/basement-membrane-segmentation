# Does more overlap leave longer gaps in the drawing?

[Review brief](brief.json) · [Registered protocol](protocol.md) · [Registration](registration.json) · [Field and chain measurements](lengths.json) · [Matched training design](../../../../experiments/course-weighting/protocol.md)

**Yes in two development regions, despite higher mean Dice.** Excluding T28
from `inner01`, the overlapping grid increased the average longest missed
section of the drawing in T01 and T24. The same two regions lost ground on
a second draw of the training pixels. That meets the [predefined trigger](protocol.md)
for investigating the existing [course-weighting proposal](../../../../literature/agenda.md#course-weighting).
The observation identifies a failure to investigate. It does not identify
what caused it or establish that changing the training weights will help.

## What changed on the existing W+E maps

[The measurement script](measure.py) read committed predictions, checked
matching heads and training fields, and applied each grid’s recorded
training cutoff. No model was fitted or threshold selected for this review.
The first draw’s overlap lengths agreed chain by chain with the archived
diagnostics. Both draws reproduced the archived mask counts and scores.

The reference has **68 chains across eight fields**. Within each chain,
sum consecutive missed points using half of each incident physical step.
Take the longest such sum, including zero for complete coverage. Average
chain maxima within each field, fields within each region and regions
equally. Positive length changes mean a longer omission. Dice changes are
percentage points (pp). Each comparison subtracts the original grid from
the overlapping grid. The two draws share the same fields.

| Validation region | Fields | Chains | First Dice (pp) | First gap (nm) | Second Dice (pp) | Second gap (nm) |
|---|---|---:|---:|---:|---:|---:|
| T01 | T05, T11, T17 | 46 | −2.00 | +128.17 | −1.62 | +124.59 |
| T24 | T26 | 3 | +2.10 | +291.43 | +2.42 | +336.32 |
| T32 | T38, T39 | 8 | +3.99 | −177.19 | +4.74 | +18.72 |
| T40 | T44, T46 | 11 | +4.21 | −23.98 | +3.84 | +214.23 |
| **Equal-region mean** | **8 fields** | **68** | **+2.07** | **+54.60** | **+2.35** | **+173.46** |

- **First draw.** Mean Dice went from 37.28% to 39.35%, a 5.56% relative
  gain. Precision rose 2.72 pp and recall 1.29 pp. The mean longest
  omission rose from 894.41 to 949.01 nm. Across all 68 chains, 27 had
  longer omissions, 23 shorter and 18 unchanged. Completely missed
  components increased from 10 to 11.
- **Second draw.** Mean Dice went from 37.05% to 39.39%, a 6.33% relative
  gain. Precision rose 3.63 pp and recall 0.25 pp. The mean longest
  omission rose from 851.75 to 1,025.22 nm. Across chains, 30 had longer
  omissions, 20 shorter and 18 unchanged. Completely missed components
  increased from 9 to 11. Differences use unrounded values.
- **Where those averages mislead.** Every field in T01 and T24 had
  longer mean omissions on both draws. In T24 all three chains worsened
  on both draws, even as Dice rose. That region represents one field.
  T32 and T40 reversed direction between draws. Both regions still had
  less total missed length on the second draw, down 895.76 and 568.94 nm
  per field respectively. Several short recoveries can coexist with a
  longer single miss. Across all regions, total missed length increased
  by 15.98 nm per field on the first draw and 130.66 nm on the second.

These are errors against the marked course. The drawings cannot confirm
an anatomical break, a true edge location or membrane thickness. A
[review target lost during suppression](../../../../threads/retrieval.md)
is a separate failure. The trigger here is based on calibrated masks.
No outer result or other development search entered the decision.

## What the literature supports

The four [registered Valency queries](queries.json) ran on 17 December
2026 UTC using version 0.12.6. Every search requested PubMed, arXiv and
bioRxiv. Their warnings report several near matches. Two searches also
flag low DOI coverage. Every ID was screened. Rank and DOI availability
were never inclusion criteria.

| Query receipt | Hits | New IDs within round | Retained at first appearance |
|---|---:|---:|---:|
| [Fixed pixel classifier and weighting](searches/pixel-weighting.json) | 10 | 10 | 2 |
| [Width and centreline weighting](searches/width-weighting.json) | 10 | 9 | 3 |
| [Balancing and operating point](searches/class-calibration.json) | 10 | 10 | 5 |
| [Component size bias](searches/size-bias.json) | 10 | 8 | 4 |
| **Total** | **40** | **37** | **14** |

There were 19 PubMed and 18 arXiv IDs. Three IDs appeared in two queries.
Five preprint and journal pairs matched on authors, method and reported
comparisons, or shared a DOI. The [screening register](screening.json)
retains each pairing. Of the 37 IDs, 14 informed the synthesis, 8 provided
background, 10 were excluded and 5 were duplicate versions. Two background
records had already appeared in the [prior review](../../README.md).
The other 35 source IDs are new to this area. The excluded records mainly
changed architectures, input features, contour evolution or decision
rules without isolating training weights.

**Evidence level.** All 14 [source notes](findings.json) use abstracts.
Seven are arXiv records and seven are PubMed records. None demonstrates this
exact intervention on a fixed logistic classifier or on lung TEM. The
following contrasts motivate controls, with no imported effect size.

| Evidence | Consequence for the experiment |
|---|---|
| [Joint segment and pixel loss](https://pubmed.ncbi.nlm.nih.gov/29993396/) improved retinal vessel segmentation across network depths. [Inverse lesion volume weights](https://arxiv.org/abs/2007.10033) improved detection in the authors’ comparisons. | Test whether reducing the dominance of densely sampled locations helps. A single lesion and a location along a branching course are different units. |
| [Dilated class weighting](https://pubmed.ncbi.nlm.nih.gov/41742043/) outperformed ordinary class balancing. [Voxel class balancing](https://pubmed.ncbi.nlm.nih.gov/33969487/) alone also improved vessel sensitivity and Dice. | Preserve class mass exactly. Compare the same distribution of weights with and without its spatial assignment. |
| [VessMAP](https://pubmed.ncbi.nlm.nih.gov/40424440/) reports Dice from 0.59 to 0.85 as training images change. A [CT sampling study](https://arxiv.org/abs/2605.20405) traced a low-data advantage to unequal iteration budgets. | Match every coordinate, feature, training field and solver setting. Report convergence and iteration counts. |
| [Dice calibration experiments](https://pubmed.ncbi.nlm.nih.gov/36474089/) show that thresholds change the precision and recall trade-off. [Lesion operating points](https://arxiv.org/abs/2107.12978) can enlarge large predictions while recovering small ones. | Select each cutoff independently on training fields. Retain whole-mask precision, recall and Dice. Shorter misses alone could come from a wider response. |
| [Resolution experiments](https://pubmed.ncbi.nlm.nih.gov/42469489/) found up to a 15.8 pp thin-vessel sensitivity loss despite relatively stable Dice. [Low-salience recall](https://arxiv.org/abs/2406.13128) typically trailed aggregate recall by about 20 pp. | Evaluate missed course directly. Sparse sampling and faint contrast need separate interpretation. |
| [Component-wise evaluation](https://arxiv.org/abs/2410.18684) shows how large objects dominate aggregate scores. [Inverse-size weights](https://arxiv.org/abs/2604.24276) can raise rare-class Dice while degrading detection. | Keep regional and field reversals visible. Record concentration of the weights. A longer structure can still have more represented sites. |
| [A fixed U-Net comparison](https://pubmed.ncbi.nlm.nih.gov/38544244/) found similar average performance despite more true positives. [Component-wise losses in nnU-Net](https://arxiv.org/abs/2511.17146) produced dataset-specific precision costs. | Test the primary segmentation prediction against both controls. Preserve adverse effects even if recovery improves. |

## What the next trial can establish

The [separate training protocol](../../../../experiments/course-weighting/protocol.md)
specifies eight fits for the existing proposal, four validation regions
and two weight assignments. Use the archived unweighted W+E maps as the
common baseline. Leave every unmarked weight at one. Within each training
field, associate each sampled painted pixel with its nearest skeleton
pixel in the same connected drawing. Equalize total positive weight
across the represented sites. This leaves the field’s total positive
weight unchanged.

The control uniformly permutes the identical vector of positive weights
over that field’s sampled positives, preserving row order, field mass,
class mass and weight concentration. Generate the permutation once per
field and draw using the first child of NumPy SeedSequence seeded by field
number plus draw offset, with the PCG64 generator. Recurring fields
receive the same assignment across folds. Unrepresented locations
receive no training row. Sites with only one sampled pixel can have large
individual weights. A single permutation cannot estimate the full
distribution of random assignments.

Evaluate both grid strides from each fitted head. The primary comparison
uses overlap. Higher Dice and shorter omissions against **both** uniform
and permuted weights would support the location hypothesis. A gain
matched by the permutation leaves the role of location unresolved.
Performance on the original grid indicates whether the effect changes
when overlapping views are added. All numeric changes above concern the
earlier grid comparison. The training experiment has its own record.
