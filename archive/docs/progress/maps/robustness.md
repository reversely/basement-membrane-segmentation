# Brightness, faint stretches and physical scale

[Research map](../research-map.md) · [Dashboard](http://127.0.0.1:8765/research?area=robustness) · [Journal](../research-journal.md)

**Local scaling raised native Dice in five searches and reduced recall in all five.** Under half contrast it reached fewer faint sites than the unchanged native model in every search. Adding the same channel beside the frozen encoder lost to both controls. The [new trial](#changing-the-encoder-input) changes what the encoder sees. The [pixel pitch branch](#pixel-pitch-or-lost-detail) stopped after only one region showed a loss specific to the working grid.

[1. Eligibility](#which-losses-opened-a-test) · [2. Native features](#native-brightness) · [3. Six arms](#six-matched-arms) · [4. Faint sites and review](#faint-sites-and-review) · [5. Sampling](#pixel-pitch-or-lost-detail) · [6. Encoder trial](#changing-the-encoder-input) · [7. Tissue coverage](#tissue-coverage) · [Sources](#evidence-trail)

## Which losses opened a test?

The [development study](../../../artifacts/reports/inner01/) uses nine annotated fields in five regions. Each search excludes one region. Of the four remaining regions, three train the head and one validates it, rotating through all four. Each field has equal weight within its region. Each region has equal weight within a search. The five searches reuse tissue. A recurring trigger requires the same condition in **two distinct validation regions in one search**.

- **L** uses intensity and local moments at 50 and 100 nm half-widths. **W** adds 250 and 500 nm. **E** uses frozen DINOv2 ViT-S/14 features. **W+E** fits a single logistic head on both.
- **Dice, precision and recall** measure the calibrated whole-field mask against the drawing. Changes are in percentage points (pp). Relative change divides the unrounded Dice change by the comparator mean.
- **Faint reach** uses the lowest quarter of reference sites by original transverse contrast. It asks whether the top 2% of the score map reaches a site along its normal within ±100 nm. **Route preference** compares a drawn bend with its reflection. **Retrieval** requires an independently generated review point to find a faint 1 µm interval.

```mermaid
flowchart TD
    A["More Dice with less recall"] --> B{"Who reaches a lost faint site<br/>at the same 2% area?"}
    B -->|Candidate reaches it| C["Check threshold sensitivity"]
    B -->|Neither reaches it| D["No paired evidence<br/>of lost high rank"]
    B -->|Only the parent| E{"Where is the candidate's<br/>above-cutoff response?"}
    E -->|Within 250 nm but beyond 100 nm| F["Displaced course<br/>Check geometry"]
    E -->|Absent in the wider window| G["Lost rank<br/>Check brightness"]
    G --> H{"Rank losses predominate<br/>in two regions of one search?"}
    H -->|Yes| I["Five W searches<br/>One W+E search"]
    H -->|No| J["Keep the local observation<br/>No brightness refit"]
    K["W+E beats E in some regions<br/>and loses in others"] --> L["Probe digital sampling<br/>on the same fine fields"]
    classDef test fill:#e4f6ed,stroke:#267251,color:#123c2e
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    class I,L test
    class D,J stop
```

The [loss records](../../../artifacts/reports/inner01/losses-evidence.json) compare the fraction of persistent low-contrast losses due to rank with the fraction due to displacement, averaging fields with qualifying losses. A nonzero tie opens both questions. The table lists individual rank triggers. Only groups meeting the recurrence rule entered the [brightness plans](../../../artifacts/reports/inner01/trials-evidence.json).

| Region excluded | Validation fields | W versus L · regions with rank loss | W+E versus W · regions with rank loss | Models tested |
|---|---:|---|---|---|
| T01 | 6 | T32, T40 | T24 | W |
| T24 | 8 | T01, T32 | T40 | W |
| T28 | 8 | T32, T40 | T40 | W |
| T32 | 7 | T01, T28, T40 | T40 | W |
| T40 | 7 | T01, T32 | T24, T28 | W and W+E |

E alone lacks the native branch required for this intervention. W+E versus E supplied at most one qualifying region per search. The original [direction and alignment checks](context.md#model-comparisons) and [review failures](../threads/retrieval.md) follow separate decisions.

## Native brightness

The [native experiment](../threads/brightness.md) retained all nine W features. One added channel subtracts the mean in the 500 nm window and divides by its standard deviation, floored at one gray level. The matched control uses the whole field for the extra channel. All heads use the same sample coordinates, regularization and training-only threshold procedure. Two changed arms × four folds × five searches required **40 fits**.

| Excluded | W Dice | Local Dice | Δ Dice | Relative | Δ Precision | Δ Recall | Regions gaining Dice |
|---|---:|---:|---:|---:|---:|---:|---:|
| T01 | 17.051% | 17.774% | +0.724 | +4.243% | +0.821 | −3.257 | 3/4 |
| T24 | 12.781% | 12.851% | +0.070 | +0.548% | +0.092 | −2.178 | 3/4 |
| T28 | 16.867% | 17.060% | +0.193 | +1.146% | +0.201 | −0.387 | 3/4 |
| T32 | 18.257% | 18.337% | +0.080 | +0.440% | +0.056 | −0.005 | 2/4 |
| T40 | 13.647% | 14.032% | +0.385 | +2.820% | +0.287 | −0.073 | 4/4 |

**How much did locality matter?** The global control improved mean Dice over W only with T01 excluded. Local scaling beat global scaling in every search. Its gains over global are larger where the global control itself lost Dice. The last two columns compare local with unchanged W at equal selected area.

| Excluded | Global Dice | Global Δ Dice vs W | Local Δ Dice vs global | Relative vs global | Local wins vs global | Δ Faint reach vs W | Δ Route preference vs W |
|---|---:|---:|---:|---:|---:|---:|---:|
| T01 | 17.348% | +0.297 | +0.426 | +2.458% | 3/4 | +1.915 | −3.399 |
| T24 | 11.906% | −0.875 | +0.945 | +7.941% | 2/4 | +0.721 | −1.704 |
| T28 | 16.220% | −0.647 | +0.840 | +5.180% | 3/4 | +2.195 | +0.497 |
| T32 | 17.108% | −1.149 | +1.229 | +7.186% | 3/4 | +0.642 | −0.601 |
| T40 | 12.696% | −0.951 | +1.336 | +10.522% | 2/4 | +1.007 | +3.153 |

**Follow the omissions.** In seven native regional comparisons with higher Dice and lower recall, [91 faint site appearances](../research-journal.md#2026-12-16--2155-et--what-happened-to-the-faint-sites-that-left-the-mask) left the calibrated mask. Neither method reached any of those 91 at 1% or 2% selected area. At 4%, local scaling reached two. The remaining 89 supplied no evidence for a paired rank loss. Route checks against W singled out T32 with T01 excluded and T01 with T24 excluded. Those observations fall in different searches, so they cannot release a directional refit.

**Reproduction.** An [independent execution](../../../artifacts/reports/inner01/operator-evidence.json) of the T01-excluded native trial repeated eight fits and matched all 12 score maps, thresholds and masks. These jobs verified implementation. They add zero fields to the comparison.

## Six matched arms

The [joint trial](../threads/joint-brightness.md) added eight fits with T40 excluded. This was the only search containing all six methods on the [same training draws](../../../artifacts/reports/inner01/inner-receipts.json). The [interaction](../threads/interaction.md) subtracts the Dice change on W from the change on W+E. This calculation reused existing fits.

```mermaid
flowchart TD
    W["W<br/>13.647% Dice"] -->|Local| L["W with local channel<br/>14.032%"]
    W -->|Global| G["W with global channel<br/>12.696%"]
    W -->|Add E| J["W+E<br/>37.211%"]
    L -->|Add E| JL["W+E with local channel<br/>37.175%"]
    G -->|Add E| JG["W+E with global channel<br/>37.278%"]
    J -->|Local| JL
    J -->|Global| JG
    JL --> R["Discard local addition<br/>Lost to both controls"]
    JG --> T["Small Dice gain<br/>Less recall and faint reach"]
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    classDef trade fill:#fff3d6,stroke:#92691e,color:#523c15
    class JL,R stop
    class JG,T trade
```

| Joint model · T40 excluded | Δ Dice | Relative | Δ Precision | Δ Recall | Δ Faint reach | Δ Route preference | Regions gaining Dice |
|---|---:|---:|---:|---:|---:|---:|---:|
| Local vs W+E | −0.036 | −0.097% | −0.075 | +0.069 | −0.429 | −0.806 | 1/4 |
| Global vs W+E | +0.066 | +0.178% | +0.575 | −1.345 | −0.413 | −0.893 | 3/4 |
| Local vs global on W+E | −0.103 | −0.275% | −0.650 | +1.415 | −0.016 | +0.086 | 1/4 |

| Validation region | Local Δ Dice on W | Local Δ Dice on W+E | Local interaction | Global interaction |
|---|---:|---:|---:|---:|
| T01 | +0.084 | −0.015 | −0.098 | −0.302 |
| T24 | +1.339 | −0.156 | −1.496 | +3.126 |
| T28 | +0.015 | +0.042 | +0.026 | +1.384 |
| T32 | +0.101 | −0.015 | −0.116 | −0.139 |
| **Mean** | **+0.385** | **−0.036** | **−0.421** | **+1.017** |

The local effect shrank in three of four regions, especially T24. The global effect moved from −0.951 points on W to +0.066 on W+E. Redundancy with learned features, a change in calibration and sensitivity upstream of the head all remain plausible. [The proposed wider combination](../research-journal.md#2026-12-16--2237-et--pausing-a-combination-study-before-training) paused before training. The specific unresolved question is whether the encoder input matters.

**Why stop adding channels?** Against W, the joint local model still had the original rank-loss trigger in T24 and T28. Against its immediate parent W+E, only T01 raised a brightness question in the [post-fit assessment](../../../artifacts/reports/inner01/assessment-evidence.json). Repeating the same intervention would leave the earlier failure unexplained.

## Faint sites and review

The [contrast probe](../../../artifacts/reports/inner01/contrast-evidence.json) reconstructed the original score arrays, halved contrast about gray level 127.5 and rounded back to 8 bits. It kept each head, threshold and original reference site fixed. For joint methods both branches received the changed image. The 43 comparisons comprise 36 native field appearances and seven joint appearances.

**Read across each row.** The first three columns compare local with global. Retention is the local advantage at half contrast minus its advantage on the original. The last two columns change the comparator to the unchanged parent. A positive first column followed by a negative second column is a reversal.

| Parent · excluded region | Local Δ faint reach vs global · original | Half contrast | Retention | Local Δ vs parent · original | Half contrast |
|---|---:|---:|---:|---:|---:|
| W · T01 | +2.018 | +5.127 | +3.109 | +1.915 | −1.683 |
| W · T24 | +1.450 | −0.704 | −2.154 | +0.721 | −0.934 |
| W · T28 | +3.962 | +7.618 | +3.657 | +2.195 | −2.504 |
| W · T32 | +2.032 | +7.293 | +5.261 | +0.642 | −1.912 |
| W · T40 | +2.212 | +5.436 | +3.224 | +1.007 | −2.152 |
| W+E · T40 | −0.016 | −0.859 | −0.844 | −0.429 | −0.292 |

```mermaid
flowchart TD
    H["Hold fitted models fixed<br/>Halve contrast"] --> N["Native W<br/>Five searches"]
    H --> J["Joint W+E<br/>One search"]
    N --> G{"Local beats global on clean<br/>sites and improves retention?"}
    G -->|Four searches| A["Supports resilience relative<br/>to the extra global channel"]
    G -->|T24 excluded| B["Advantage reverses<br/>Retention down 2.154 pp"]
    N --> U{"Local still beats W<br/>at half contrast?"}
    U -->|Zero of five| C["No general advantage over W<br/>under this edit"]
    J --> D["Local loses faint reach<br/>to both controls on both inputs"]
    D --> E["Check sensitivity of unchanged W+E<br/>before changing the encoder input"]
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    classDef test fill:#e8efff,stroke:#425b9d,color:#243765
    class B,C,D stop
    class E test
```

**The review task changed the ordering.** The [ten-slot worklists](../../../artifacts/reports/inner01/review-evidence.json) used the same eligible faint intervals for each method in a row. These are raw counts of interval appearances. A field contributes repeatedly across native searches. They have different denominators from equal-region mean changes and from faint-site reach, which uses a supplied position and normal.

| Scope | Field appearances | Review slots per method | Unchanged hits | Local hits | Global hits |
|---|---:|---:|---:|---:|---:|
| Native · five searches | 36 | 360 | 1/220 | 2/220 | 4/220 |
| Joint · T40 excluded | 7 | 70 | 9/49 | 8/49 | 10/49 |

On the joint model, local scaling lost 2.262 points of mean ten-slot retrieval against unchanged W+E and 5.387 against global. A method can rank a pixel highly near a supplied site and still miss the interval during proposal generation or ranking. [Follow the retrieval branch](../threads/retrieval.md).

## Pixel pitch or lost detail

The [fixed-pitch operator](pitch-control.md) implements the original Phase 5
comparison. The recorded grid-specific loss occurred in one region of one
search. It did not meet the two-region rule. The separate encoder-only
proposal below keeps a different part of the pipeline fixed.

W+E gained over E in three regions and lost 3.479 Dice points in T32 with T01 excluded. Each other search also contained gains and losses. The [sampling probe](../threads/sampling.md) asked whether changing the grid alone could reproduce a relative loss. It reused the four fine fields T17, T26, T44 and T46 wherever they were eligible, giving 16 field appearances in 12 region comparisons.

```mermaid
flowchart TD
    I["Original fine image<br/>3.377 nm per pixel"] --> A["Identity resample<br/>Verify original scores"]
    I --> B["Area average over the same extent<br/>1255 × 1255 at 5.511 nm"]
    B --> C["Predict on the coarse grid"]
    B --> D["Interpolate back to 2048 × 2048<br/>before predicting"]
    A --> E["Compare W+E minus E Dice<br/>at original pixel centers"]
    C --> E
    D --> E
    E --> F{"Smaller advantage<br/>on the coarse grid?"}
    F -->|No · 9 of 12| G["No coarse loss"]
    F -->|Yes · 3 of 12| H{"Loss also survives<br/>the return to native pitch?"}
    H -->|Yes · 2| J["Loss of detail remains plausible"]
    H -->|No · 1| K["Grid sensitivity in T01<br/>with T40 excluded"]
    K --> L["No second region in that search<br/>Defer pitch refit"]
    classDef stop fill:#fcece6,stroke:#a34d30,color:#622d1b
    classDef open fill:#fff3d6,stroke:#92691e,color:#523c15
    class L stop
    class J,K open
```

**Each cell below is a change in the W+E advantage over E**, in Dice points relative to the identity path. Each pair shows **coarse / returned to the native grid**. It can be positive even if both individual methods lost Dice. T01 uses its fine field T17 only. T24 uses T26. T40 averages T44 and T46. No eligible fine field occurred in T28 or T32.

| Excluded | T01 · T17 | T24 · T26 | T40 · T44 and T46 | Grid-specific losses |
|---|---:|---:|---:|---:|
| T01 | Excluded | +1.512 / +1.129 | +0.402 / −0.119 | 0/2 |
| T24 | +1.151 / +2.036 | Excluded | **−0.540 / −0.508** | 0/2 |
| T28 | +2.695 / +1.973 | +0.531 / −1.269 | +0.971 / −0.378 | 0/3 |
| T32 | +1.167 / +2.267 | +1.093 / −0.962 | +1.925 / −0.457 | 0/3 |
| T40 | **−0.447 / +0.742** | **−2.458 / −1.508** | Excluded | 1/2 |

**Deferred.** A [future pitch comparison](../literature/agenda.md#encoder-pitch) needs two regions in one search with a loss confined to the coarse grid. If eligible, keep W native and change only E during training and inference. Compare the same area-averaged input at coarse pitch and interpolated back to the original grid against unchanged W+E. Use original physical sample locations and recalibrate on training fields. Eight changed fits would be required. Reject a coarser-grid benefit unless it beats both controls in mean Dice. Record faint reach, displacement and missed length. Resampling cannot recreate a change in microscope acquisition. [Tile origin](context.md#grid-shifts) tests a different variable.

## Changing the encoder input

**The prediction failed.** The [registered comparison](../experiments/encoder-alignment/registration.json) used the seven original fields from the T40-excluded search. Original W+E reached 37.211% Dice, affine scaling 36.999% and histogram alignment 31.054%. Histogram alignment lost 6.157 points against W+E and 5.945 against affine scaling. It lost against the parent in all four regions. Faint reach fell 0.908 and 2.562 points respectively. See the [field evidence](../threads/encoder-alignment.md) and [decision to close](../cycles/model-investigations/decisions/encoder-alignment.json).

**Why test now?** On unchanged W+E, the frozen half-contrast probe reduced both Dice and faint reach in two of the four regions. T28's Dice gain masked a loss of faint reach. T32's two fields moved in opposite directions. The shared response in T01 and T24 motivates this test. Halving contrast changed both branches and cannot tell us which one caused the change.

| Validation region | Marked fields | W+E Δ Dice under half contrast | W+E Δ Faint reach under half contrast | Both fell |
|---|---|---:|---:|---|
| T01 | T05, T11, T17 | −1.352 | −0.666 | Yes |
| T24 | T26 | −1.362 | −1.650 | Yes |
| T28 | T28 | +2.424 | −1.835 | No |
| T32 | T38, T39 | +0.463 | +3.112 | No |

```mermaid
flowchart TD
    T["Clean training images<br/>Three regions per fold"] --> R["Mean 256-bin distribution<br/>Equal fields then equal regions"]
    I["One clean field"] --> W["Original native W features"]
    I --> P["Verified first-draw W+E<br/>unchanged input"]
    I --> A["Affine control<br/>Match mean and spread"]
    I --> H["Histogram candidate<br/>Match cumulative midranks"]
    R --> A
    R --> H
    A --> E["Re-extract frozen E<br/>Original tile grid"]
    H --> E
    W --> F["Fit each joint head on the same pixels<br/>Calibrate on training fields"]
    E --> F
    F --> V["Seal both arms on all four folds<br/>Score on original drawings"]
    P --> V
    V -.-> D{"Histogram beats both controls<br/>on mean Dice and faint reach?"}
    D -.->|Yes| Y["Support a distribution effect<br/>Check route and profile costs"]
    D -.->|No or tie| N["Reject the joint benefit<br/>Keep separate gains and losses"]
    D -.->|Missing endpoint| M["Mechanism unresolved"]
    classDef active fill:#e8efff,stroke:#425b9d,color:#243765
    classDef waiting fill:#f4f4f4,stroke:#787878,color:#343434
    class A,H,E,F,V active
    class D,Y,N,M waiting
```

**Controlled change.** Each original field supplies its own unlabeled histogram to the [mapping](../../../src/nomad_harness/intensity_reference.py). The target comes only from that fold's training fields. Both transformations act before tiling. The [operator](../../../src/nomad_harness/intensity_trial.py) holds W, physical locations, encoder weights and grid fixed. Each head uses the verified 4,096 marked and 4,096 unmarked training pixels per field. The [protocol](../experiments/encoder-alignment/protocol.md) requires eight fits, 56 field encodings, 42 training calibration maps and 14 validation maps. These counts describe planned work.

**Measured before fitting.** The [seven original fields](../literature/robustness/rounds/encoder-intensities/README.md#can-the-proposed-maps-separate-explanations) yielded different transformations. Distance below is the sum of absolute cumulative probability differences in gray levels. Clipping counts values outside the valid range before rounding. A merger occurs when distinct occupied levels collapse into the same output level.

| Input | Distance to training distribution | Fields with clipping | Occupied levels lost per field |
|---|---:|---:|---:|
| Original | 7.144–19.576 | Unchanged | 0 |
| Affine | 3.263–8.735 | 5/7 | 16–68 |
| Histogram | 0.277–0.360 | 0/7 | 34–74 |

Affine clipped 201,693 of 4,194,304 pixels on T17 (4.81%). On T11 and T28 it clipped zero but lost 55 and 44 gray levels through rounding. Histogram mapping merged more levels than affine in all seven fields. A closer distribution establishes that the operation took effect. Whether faint membrane remains visible to the model requires the paired scores.

**Decision after completion.** A gain over the original alone leaves linear exposure correction plausible. If both mappings lose Dice, retain unchanged W+E for this comparison. A gain confined to fields with affine clipping leaves clipping as an alternative explanation. Report all region effects, precision, recall, route preference and profile error on shared sites. An incomplete arm cannot win. No result from this trial establishes performance on new tissue.

## Tissue coverage

Large homogeneous interiors contribute many pixels to a whole-field histogram. A change in their area can therefore resemble a brightness shift. [Sintorn et al.](https://doi.org/10.1111/j.1365-2818.2010.03415.x) found that including gradients helped normalization as object density varied. [Dima et al.](https://doi.org/10.1002/cyto.a.21079) found segmentation sensitivity to edge sharpness and geometry. Strong edges here could belong to neighboring structures.

```mermaid
flowchart TD
    A["Wait for paired histogram and affine results"] -.-> B{"Histogram closer to training distribution<br/>but worse Dice and faint reach<br/>in two regions of one search?"}
    B -.->|No| C["No weighting trial"]
    B -.->|Yes| D["Inspect clipping and merged levels<br/>Require a separate registration and budget"]
    D -.-> E["Weight histogram by local<br/>gradient magnitude"]
    D -.-> F["Control with the same weights<br/>shifted half a field on both axes"]
    E -.-> G{"Beat displaced weights, ordinary mapping,<br/>affine and original W+E<br/>on both mean endpoints?"}
    F -.-> G
    G -.->|No or tie| H["Reject the proposed benefit"]
    G -.->|Yes| J["Local correspondence helps<br/>Tissue identity still unknown"]
    classDef waiting fill:#f4f4f4,stroke:#787878,color:#343434
    class A,B,C,D,E,F,G,H,J waiting
```

This [conditional proposal](../literature/robustness/rounds/encoder-intensities/findings.json) would keep the images, drawings and sample positions fixed. Only weights used for binning would move in the control. Two additional four-fold arms would require eight more fits. No compartment labels identify what caused a change in the histogram. Even a positive result could reflect edge contrast or noise.

## Evidence trail

| Question | Primary record | Interpretation |
|---|---|---|
| What counts as improvement? | [Original observations](../../NOMAD_Phase_2.md) · [Objective](../../NOMAD_Phase_3.md) · [Evaluation](../../NOMAD_Phase_4.md) · [Decision rules](../../NOMAD_Phase_5.md) | [Wider context](../threads/native.md) · [Frozen encoder](../threads/encoder.md) |
| Which models qualified? | [Losses](../../../artifacts/reports/inner01/losses-evidence.json) · [Plans](../../../artifacts/reports/inner01/trials-evidence.json) · [Fitted arms](../../../artifacts/reports/inner01/adaptive-receipts.json) | [Native brightness](../threads/brightness.md) · [Joint brightness](../threads/joint-brightness.md) |
| Did the gain transfer? | [Paired outcomes](../../../artifacts/reports/inner01/assessment-evidence.json) · [Six-arm calculation](../../../src/nomad_harness/factor_design.py) | [Interactions](../threads/interaction.md) · [Combined interventions](../threads/interactions.md) |
| Did the same sites survive? | [Half contrast](../../../artifacts/reports/inner01/contrast-evidence.json) · [Review lists](../../../artifacts/reports/inner01/review-evidence.json) | [Contrast decision](../research-journal.md#2026-12-16--2125-et--the-brightness-effect-depends-on-the-parent) · [Retrieval](../threads/retrieval.md) |
| Was physical sampling responsible? | [All resamples](../../../artifacts/reports/inner01/sampling-evidence.json) · [Implementation](../../../src/nomad_harness/sampling.py) | [Sampling thread](../threads/sampling.md) · [Pitch proposal](../literature/agenda.md#encoder-pitch) |
| What motivated the next test? | [First screening](../literature/robustness/screening.json) · [Follow-up screening](../literature/robustness/rounds/encoder-intensities/screening.json) | [Acquisition review](../literature/robustness/README.md) · [Encoder intensities](../literature/robustness/rounds/encoder-intensities/README.md) |
| What is currently registered? | [Design](../experiments/encoder-alignment/design.json) · [Bound inputs](../experiments/encoder-alignment/registration.json) · [Real-field checks](../../../tests/test_intensity_trial.py) | [Protocol and rejection rules](../experiments/encoder-alignment/protocol.md) |

Across both Valency reviews, **13 searches returned 137 hits, 115 distinct provider identifiers and 18 retained abstracts**. The [first review](../literature/robustness/README.md) found that renal TEM studies changed multiple parts of their pipelines. [Resolution experiments](https://doi.org/10.1038/s41467-026-77930-1) in other microscopy motivate paired training but cannot establish the right pitch here. The [second review](../literature/robustness/rounds/encoder-intensities/README.md) found competing evidence on linear and histogram scaling. [Volume EM restoration](https://doi.org/10.1093/mam/ozae098) warns that equalization can change relative contrast. No retained abstract isolates this frozen-encoder intervention on lung TEM.
