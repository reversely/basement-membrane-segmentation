# Which stretches did the improved mask preserve?

**Decision — keep the overlap result and reject automatic gap filling.** The evidence supports testing whether broad brush strokes dominate training. A second question concerns the direction along which a measurement is taken. Both proposals require prospective review. Neither has run or supplied a score.

## What changed in the lung fields?

With T28 excluded, the [paired development measurements](../../../../artifacts/reports/inner01/grid-interventions.json) show a mean Dice gain of 2.07 percentage points for W+E with overlapping tiles. Precision rose 2.72 points and recall rose 1.29. Preference for the drawn route fell 1.18 points, while retrieval of faint stretches in ten review slots fell 3.125 points. Different images explain those losses.

| Field | Change in Dice | Observation on the same field | Implication |
|---|---:|---|---|
| T38 | +4.48 points | Route preference fell 7.14 points over 14 routes. The loss disappeared on the high-bend subset, low-overlap subset and shifted partition. | The evidence for a bend-specific failure is weak. |
| T17 | −9.63 points | Route preference fell 11.11 points over nine routes. The three narrower checks again showed no loss. | Keep the segmentation failure visible even when its cause is uncertain. |
| T46 | +7.31 points | Faint-site reach gained 11.05 points. One of two review targets was lost at suppression. Median absolute contrast error rose 0.812 grey levels on 435 shared sites. | A change to how proposals are suppressed and a change to placement address different errors. |

These are first-draw observations on previously studied images. A decline in ten-slot retrieval in T40 combines a gain of one target out of four in T44 with a loss of one out of two in T46. Treating the two target counts as interchangeable would hide the decline under the prescribed equal-field weighting.

## What the literature adds

### A continuous trace can be wrong

In human alveolar walls, [Takaro and colleagues](https://pubmed.ncbi.nlm.nih.gov/7103257/) found regions without basal lamina in 17 of 25 specimens. Serial sections showed that epithelium often continued across those gaps. A model that follows a nearby uninterrupted line could therefore recover a plausible route while switching structures. This is a reason to preserve original evidence at breaks. It does not identify any particular break in these images.

[Ambegoda and Cook](https://arxiv.org/abs/2002.01036) refined boundary probabilities in neuronal electron micrographs by explicitly enforcing continuity. This reduced topological errors for neuronal compartments. Applying the same constraint everywhere in alveolar tissue would conceal the distinction above.

An alternative is to change how much a missed course costs during training. [Liu and colleagues](https://arxiv.org/abs/2404.18539) used skeleton-based weighting together with a correction term for boundary errors, including in neuronal EM. [Kirchhoff and colleagues](https://arxiv.org/abs/2404.03010) targeted skeleton recall on five datasets. Neither abstract isolates the contribution of the simple linear-model weighting proposed below.

The trade-off is measurable. [Shit and colleagues](https://arxiv.org/abs/2003.07311) reported better connectivity and volumetric scores using soft-clDice. In a [frozen-encoder study of tracer histology](https://arxiv.org/abs/2609.04454), the best bundle recall and best Dice came from different training objectives. In another comparison in that study, combining two topology models raised validation sensitivity from 0.818 to 0.933 and false discovery rate from 0.296 to 0.509. Test an eventual combination against both inputs and retain precision.

Even two high overlap scores can miss a break. In [Adhikary and colleagues’ held-out CT analysis](https://pubmed.ncbi.nlm.nih.gov/43083645/), 51 of 81 predictions with Dice and clDice both above 0.85 differed from the reference in component count. The references were algorithmic. [Berger and colleagues](https://arxiv.org/abs/2412.14619) also found that connectivity definitions and reference artifacts affected method rankings. Preserve the existing chain rules and inspect missed stretches directly.

### Width changes with the measurement protocol

Two renal TEM pilots reported errors against a pathologist of [36 ± 11 nm using active contours](https://pubmed.ncbi.nlm.nih.gov/19225841/) and [12 ± 9 nm using split-and-merge](https://pubmed.ncbi.nlm.nih.gov/19760293/). Each reports 34 images from six patients with overlapping authors. Their abstracts do not establish independent cohorts or an isolated comparison between the two methods. Subtracting the reported errors would overstate the evidence.

Two studies by Wu and colleagues separated localization from edges. One starts with a [manual centreline and fits envelopes on both sides](https://pubmed.ncbi.nlm.nih.gov/19646774/). The other [limits local radii using image barriers](https://pubmed.ncbi.nlm.nih.gov/20675608/). Both motivate looking at the original image even when the mask is fixed. A [mouse kidney TEM study](https://pubmed.ncbi.nlm.nih.gov/40223818/) illustrates why downstream measurements need their own comparison. The group with higher membrane overlap still had a discrepancy in automated versus manual foot process width.

In [31 renal biopsies](https://pubmed.ncbi.nlm.nih.gov/8672019/), a shortcut using 16 selected measurements and an orthogonal-intercept method gave means of 202 and 282 nm on the same sections. More sampling improved repeatability while bias remained. In [38 other patients](https://pubmed.ncbi.nlm.nih.gov/35012461/), correction for non-perpendicular sectioning brought estimates close to 289 and 287 nm. A [14-biopsy equipment comparison](https://pubmed.ncbi.nlm.nih.gov/34387014/) found differences in three paired comparisons. These studies concern measurement sensitivity. They provide neither an expected lung width nor a correction for unknown section angle.

## Two proposed tests

### 1. Give represented training locations equal weight

**Trigger.** Require recurring losses of continuous marked length in at least two development regions for the same accepted parent. The three field observations above alone do not establish this trigger. Introduce this training change only in a new approved policy.

**Intervention.** For each sampled positive training pixel, find the nearest skeleton pixel on its own painted component by physical distance, breaking ties by row then column. Divide a location's unit weight equally among the sampled positives mapped to it. Rescale within each field to the original positive weight total. Unmarked examples keep their original weight. Report the number of represented skeleton sites and the unrepresented fraction. No training example is added. This tests sensitivity to how much paint surrounds a location. It cannot reconstruct missing annotations.

**Controls and cost.** Compare the accepted W+E overlap parent with this weighting and a permutation of the same positive weights within each training field, using a recorded independent random stream. Freeze coordinates, scaling, classifier settings, feature extraction and inference. Recalibrate each head on the training regions. Two additional arms across four splits cost eight fits per qualifying search. Skip a condition if all weights are identical.

**Decision.** The predicted result is higher mean Dice over each control and shorter longest missed runs along the drawn chains. Show precision, recall, skeleton recovery, route preference, profile error and unmarked area. A similar benefit from permuted weights weakens the geometric explanation. Better recall with worse Dice cannot advance the segmentation. This weighting is a proposed adaptation, distinct from the published neural losses.

### 2. Check the direction used for apparent edge spacing

**Trigger.** Consider this measurement study when the same segmentation leaves unstable transverse profiles at corresponding sites. Use only the eligible repeat views of that evaluation group. If the same parent lacks repeat maps, record the missing prerequisite.

**Intervention and control.** Preserve the frozen parent mask and positions. Carry each predicted centre into the other view using the registered displacement. Compare the predicted chain normal and the clean-image tensor normal at the same location. For the repeat chain, require a unique nearest eligible chain within 100 nm. Account for absent or ambiguous chains in the denominator. Use the same 10 nm image smoothing, native pixel pitch and symmetric ±250 nm sampling window. On each side of a dark centre seek the strongest opposing gradient away from the centre. Mark a missing, tied or window-edge maximum as unresolved. The distance between accepted peaks is an apparent image spacing. Preserve each original profile for inspection.

**Decision and cost.** Report the proportion of usable paired profiles for both methods, then signed and absolute differences between views in nm on shared sites. Show the effect of shifting each centre by one pixel in either direction. Lower error with fewer usable profiles fails the prediction. Effects within placement sensitivity or opposite signs across groups leave the direction question unresolved. The mask and its Dice stay fixed. Two measurements per eligible site and view need no refit. Anatomical thickness accuracy would require independent edge annotations and a defined sectioning protocol.

## Search and screening

Valency MCP 0.12.6 returned 96 records from eight requests on 16 December 2026 in Toronto. The [protocol](protocol.md) specified six initial requests and two optional follow-ups. The edge follow-up looked for an independent way to localize a boundary. The topology follow-up sought counterevidence to a connectivity gain. [Exact calls](queries.json) and [per-search receipts](searches/) preserve the sources, timestamps, warnings and response digests.

| Search | Records | New IDs in query order |
|---|---:|---:|
| [Lung anatomy and width](searches/lung-width.json) | 12 | 12 |
| [Basement membrane segmentation](searches/basement-segmentation.json) | 12 | 12 |
| [Renal agreement](searches/renal-agreement.json) | 12 | 10 |
| [Intercept bias](searches/intercept-bias.json) | 12 | 11 |
| [EM continuity](searches/em-continuity.json) | 12 | 12 |
| [Thin structures](searches/thin-paths.json) | 12 | 12 |
| [Edge measurements](searches/membrane-edges.json) | 12 | 4 |
| [Topology failures](searches/topology-failures.json) | 12 | 10 |

The 83 unique IDs comprise 56 PubMed and 27 arXiv records. The [screening log](screening.json) includes 16 records in the synthesis, retains 40 for context, excludes 26 and counts one duplicate publication. The [conference report](https://pubmed.ncbi.nlm.nih.gov/19163353/) shares the authors, sample counts, method and reported results of the split-and-merge journal article. Most excluded hits involved genetics, unrelated anatomy, or endpoints requiring a different input. The title search warned of weak matches, particularly articles about segmental renal disease. One unrelated collagen record lacked an abstract.

The [source and proposal records](findings.json) identify which abstract supports each claim. Full texts were outside the retrieved evidence. This bounded search can miss relevant papers. None of the included records establishes independent accuracy for automatic human alveolar membrane thickness or interruption detection.
