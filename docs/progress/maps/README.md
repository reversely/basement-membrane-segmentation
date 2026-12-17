# INTERPLANE research maps

Start with [the scientific question and evidence map](interplane.md) and
the [eight source studies](interplane-literature.md). The [document of
record](../../INTERPLANE.md) defines the method, controls and interface.

## Where can the segmentation improve?

The [orientation result](orientation-result.md) separates cutoff effects
from recognition. The [visible-profile comparison](alignment-result.md)
locates the only field sensitive to shifting a flank. The [route counts](route-counts-result.md)
distinguish accepted bends from those able to settle a preference.
The [neighborhood result](spatial-result.md) tests learned spatial
context against matched pointwise learning. The [equal-area comparison](axis-budget-result.md)
tests whether the better ranking generalizes across regions. The
[route audit](route-dependence-result.md) counts alternative paths
remaining after deletion of dominant groups.

[Measured comparisons](../research-map.md) · [Area investigations](../cycles/journal.md) · [Original chronology](../research-journal.md) · [Screened literature](../literature/papers.md) · [Live workspace](http://127.0.0.1:8765/research)

The challenge uses marked basal lamina in lung TEM. The common result is mean whole-field Dice, averaging images within each acquisition region and then the five regions equally. Precision, recall and measurement quality put that number in context. A gain on four regions with another region excluded is a reason to run the common comparison. It cannot be added to a five-region score.

The map covers the path from input and supervision through the model to review and measurement. Each linked area has a decision tree. The coverage table also lists questions without an experiment. An open branch has no efficacy estimate.

The [paired training map](replication-fit.md) traces the matched centerline
and painted-site controls. The [replication decision tree](../cycles/paired-draws/protocol.md)
shows how evidence from all five new draws will be combined.
The [directional comparison](directional-continuity.md) connects the
[frozen sources](directional-sources.md) and [operator](directional-filter.md)
to the shuffled-control failure and field inspector.

The [context selection map](context-selection.md) follows 208 withheld
TEM windows from selection to the four review slots per field. The
[ranking result](context-ranking-result.md) follows the change from
5 to 20 hits and the three earlier hits displaced. The
[flank alignment map](flank-alignment.md) asks whether the positions
of strong responses matter when each side's strengths stay fixed. The
[serial identity map](serial-identity.md) asks how to distinguish a
tracked membrane course from a common shift of the image. Both maps
separate what the archives establish from tests proposed for the next run.
The [serial transfer result](serial-transfer-result.md) shows why most
of the TEM detector's response disappeared at its original cutoff.

The [straight-path result](directional-gaps-result.md) follows two
recovered pixels back to the intensity control and explains the T28
abstention. The [orientation proposal](orientation.md) tests a different
question about recognition. Does transposing the same encoder window
add useful information after restoring its axes? The
[screening notes](../literature/orientation/README.md) include evidence
for benefit and for harm.
Both [the orientation comparison](../cycles/axis-exchange/protocol.md)
and [the curved-route census](../cycles/route-opportunity/protocol.md)
have independent admissions. The [geometry map](curved-routes.md)
shows why a pair can be informative even when neither route is chosen.
The [released census](curved-routes-result.md) found choices touching
77 of 283 bounded misses on overlap. The reviewer deferred scoring
pending an explicit link between those paths and the original acquisitions.
The [provenance review](route-provenance.md) recovered all 18 frozen
field and grid records. Scoring still needs independent admission.
The [path preference design](route-preference.md) specifies the
denominator and a leakage risk in using one fold's predictions to
train another. A separate [counting protocol](../cycles/route-denominators/protocol.md)
keeps the identities of the better paths hidden while checking
whether all ten region and grid cells permit a comparison.

The [spatial training map](spatial-head.md) follows the gain in Dice
and longer omissions after combining depths. The [two-stage protocol](../cycles/spatial-readout/protocol.md)
tests whether sampling the neighboring responses adds anything beyond
the same number of center-only weights, averaging and fixed smoothing.
The first admission is for cost measurement on the largest fold.

The [field-calibration map](field-calibration.md) examines opposite
errors in predicted area at the same pixel pitch. The [protocol](../cycles/field-calibration/protocol.md)
reuses the frozen parent projections from the two training stages.
It compares centering with the raw response, adding the same offset
and a per-field rank transformation. No additional fit is planned.

Three investigations follow the results on 17 December.

- [Encoder depths and longer omissions](depth-readouts-result.md) checks
  the 15 training records, explains why averaging reached 52.30% and
  identifies the evidence still needed for a gap experiment.
- [Reference recognition](reference-recognition.md) tests whether matching
  annotated training examples can recover lost recall and route preference.
- [Native boundary evidence](native-boundary-evidence.md) separates
  predicting the acquired intensity profile from agreeing with a drawing.

The [ranking result](ranking-result.md) traces the failed 48.55% comparison
to changes in both dispersion and difficulty. The [profile result](flank-result.md)
shows why only 18 sites support the common comparison. The separate
[depth-pairing map](depth-pairing.md) asks which part of the 52.30% control
gain remains when every comparison uses two heads.

Two numerical prerequisites connect the proposals to the next decision.
The [weight bound](../cycles/difficulty-check/protocol.md) checks whether
the requested spatial redistribution is mathematically attainable.
The [omission inventory](../cycles/omission-check/protocol.md) checks both
the original optimizer inputs and the presence of bounded missed spans.
Keep the two measurements outside the segmentation leaderboard.

The [private selection and confirmation map](finalist.md) covers the
separate question of which procedure to carry into a sealed region.
It traces the two training draws, paired evidence, ties, replay and
fallback decisions.
The [live study map](live-study.md) follows all eight branches into the
[selection and confirmation rule](study-selection.md). The
[timing study](study-timing.md) records real operation costs.
The [private dispatch map](study-policy.md) explains whole-comparison
reservations. Follow an [isolated fit and prediction](study-roles.md),
[worker recovery](study-execution.md) and [matched assessment](study-assessment.md)
through the [independent evaluator](study-evidence.md) and
[review worklist](study-review.md) to see how measurements produce
the next question.
The [brightness and direction planner](study-native-plan.md) shows how
signed losses lead to paired training, a single-region probe, or closure.
The [implementation channel](study-backend.md) separates assignment,
source validation, tool permissions and numeric grants.
The [encoder planner](study-encoder-plan.md) compares tile shifts and
seams before permitting a new grid or a channel-count control. The
[sampling planner](study-sampling-plan.md) assigns probes only where
fine fields permit a measured coarsening and round trip.
The [placement planner](study-placement-plan.md) keeps the mask, routing
and review results of smoothing together. The [worklist planner](study-worklist-plan.md)
tests tracing and ranking separately before considering a combined list.

## From evidence to a decision

```mermaid
flowchart TD
    raw["Native grayscale field and pitch"] --> input["Intensity, physical scale and sampling"]
    input --> native["Native moments and direction"]
    input --> tokens["Encoder, depth and token resolution"]
    tokens --> grid["Core placement, borders and overlap"]
    native --> features["Which evidence reaches a pixel?"]
    grid --> features
    paint["Training drawing"] --> rows["Sampling, incomplete labels and weights"]
    rows --> fit["Classifier, objective and optimization"]
    features --> fit
    fit --> logit["Validation logits from clean images"]
    fit --> train["Training-only calibration per grid"]
    logit --> mask["Predicted mask"]
    train --> mask
    paint --> coarse["Few-shot dense coarse prediction"]
    raw --> coarse
    coarse --> prompts["Native component gates and automatic prompts"]
    prompts --> decoder["Point-guided mask decoder"]
    decoder --> mask
    logit --> ranking["Fixed-area ranking and faint reach"]
    mask --> quality["Whole-field Dice, precision and recall"]
    mask --> gaps["Gaps along the drawn course"]
    ranking --> route["Route and placement at shared sites"]
    ranking --> proposals["Trace, suppress, rank and review"]
    quality --> result["Matched decision with field losses"]
    gaps --> result
    route --> result
    proposals --> result
    result --> trial{"Positive Dice change against both controls?"}
    trial -->|Yes| common["Assign the area investigator the five-region comparison"]
    trial -->|No| failure["Record the limiting region and alternative explanation"]
    result --> draw["Independent training draw under the declared rule"]
    draw --> cross["Eligible combinations with all single changes"]
    common --> benchmark["Common fixed score on the observed fields"]
    failure --> review["Screen Valency sources for a distinct next question"]
    review --> gate{"Covered by an approved operator and remaining resources?"}
    gate -->|Yes| work["Register controls and all folds"]
    gate -->|No| hold["Keep a proposal with the unmet requirement"]
    work --> fit
```

## Scientific coverage

| Area | What has been measured or registered | Next distinction to resolve |
|---|---|---|
| [Acquisition and input](robustness.md) | Native pitch, digital coarsening and repeat acquisitions. Local and global brightness channels. Affine and histogram encoder input. | A sampling loss, a change in tissue composition and a change in acquisition are distinct explanations. |
| [Training examples](examples.md) | Balanced original pixel draws, weights on difficult unmarked rows and a matched permutation. | Separate precision gained by contraction from error reduction that preserves true drawing coverage. |
| [Painted coverage](morphology.md#course-weighting) | Equal training influence along the drawn course against uniform and shuffled weights, on both grids and two draws. | Does the same gain survive in the five-region comparison and with a different classifier? |
| [Native support](context.md) | L and W intensity neighborhoods. [Directional support](directional-support.md) uses the image tensor and a rotated control. | Use the [brightness and direction decision tree](native-triggers.md) to separate rank losses from displacement before changing support. |
| [Representation](representation.md) | Native versus learned features. Single frozen reads at blocks 6, 9 and 12 and controlled layer fusion. | The [encoder decision tree](encoder-triggers.md) separates grid sensitivity from the [matched native expansion](capacity-control.md). Other encoders and backbone adaptation need new controls. |
| [Classifier](classifier.md) | Logistic regression, a factorized identity network and the matched tanh network. | Decompose optimizer, regularization, epoch count and nonlinear contribution. A spatial decoder changes the receptive field as well as capacity. |
| [Few-shot and prompt segmentation](prompting.md) | Native CoFi eligibility checks across the nine drawings, separated from coarse recognition and decoding. | Measure which errors survive prompt selection, where removed foreground becomes negative evidence, and whether the decoder helps over the same source mask. |
| [Objective and sampling](examples.md) | Per-example loss weights and equal-mass controls, with the scaler left fixed. | A changed loss function, changed draw, changed class mass and changed decision cutoff need independent contrasts. |
| [Grid and inference](context.md) | Original, translated and overlapping cores. Seam, interior and matched center-edge diagnostics. | Identify whether the benefit depends on added views, averaging, regional coverage or classifier. A measured trade-off withheld center weighting. |
| [Threshold and confidence](context.md) | Exact training Dice sweep, frozen and recalibrated cutoffs, fixed-area comparisons. | Distinguish ordering, score calibration and precision-recall trade-offs before changing thresholds or combining maps. |
| [Geometry and continuity](morphology.md) | Skeleton recovery, missing runs, route preference, [placement after smoothing](placement-triggers.md) and repeats. | A shorter gap, a correct bend and a valid measurement can disagree. Shared-site estimates require a nonempty matched set. |
| [Review workload](morphology.md#where-faint-targets-disappear) | Tracing, suppression, ordering, diversity and fixed review budgets. | An absent prediction cannot be recovered by reranking. Track the first stage at which each target disappears. |
| [Quantification](morphology.md#anatomical-limits) | Repeat reach and original-image contrast at shared positions. | Independent anatomical boundaries, true thickness and external validity require additional evidence. Brush width cannot supply it. |
| [Interactions and generalization](harness.md) | Two training draws, retrospective brightness combinations, course by stride and classifier by stride. | Compare new combinations against each single and the common parent. Protect acquisition groups, proposal budgets and original adaptive release. |

## Reading the results

```mermaid
flowchart LR
    root["One registered intervention"] --> a["Development draw 1"]
    a --> b["Draw 2 on identical images"]
    a --> c["Five-region fixed comparison"]
    a --> d["Mechanism and measurement checks"]
    b --> e["Sensitivity to training pixels"]
    c --> f["Common exploratory score"]
    d --> g["What improved and what got worse"]
    protected["Original adaptive searches"] --> h["Independent decisions in five protected scopes"]
    h --> i["Only a joint release after closure"]
```

The [controller contract](harness.md) separates executed transitions from the remaining work. The [five-region policy](../cycles/model-investigations/five-region.md) applies to all complete, paired first-draw comparisons. The first three releases predate that rule. Keep that timing visible when interpreting apparent gains.
