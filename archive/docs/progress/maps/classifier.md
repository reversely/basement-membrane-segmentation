# Can a nonlinear classifier use the same features better?

[Research map](../research-map.md) · [Dashboard](http://127.0.0.1:8765/research?area=classifier) · [Five selected abstracts](../literature/classifier/README.md) · [Training protocol](../experiments/nonlinear-head/protocol.md)

**The original linear classifier reached 37.280% mean Dice.** These [first-draw results](../../../artifacts/reports/inner01/inner-receipts.json) exclude T28. Each of four remaining regions validates in turn. Fields have equal weight within regions and regions have equal weight overall.

| Features | Dice | Precision | Recall |
|---|---:|---:|---:|
| W · Native statistics | 16.867% | 11.276% | 37.423% |
| E · Frozen encoder | 36.540% | 33.341% | 44.504% |
| W+E · Both | 37.280% | 33.760% | 46.679% |

Adding W to E gained 0.741 Dice points overall but lost 1.799 in T32. A linear head gives the same weight to a native edge everywhere. A nonlinear head could vary that response with learned context. The region differences alone cannot establish that explanation.

## Controlled comparison

```mermaid
flowchart TD
    X["393 original features per pixel<br/>Eight fields and four folds"] --> P["Original logistic regression"]
    X --> H["16 hidden units<br/>Same initialization and samples"]
    H --> A["Identity activation<br/>Linear control"]
    H --> B["Tanh activation<br/>Nonlinear candidate"]
    P --> Q{"Does tanh beat both controls<br/>on equal-region Dice?"}
    A --> Q
    B --> Q
    Q -.->|Yes| Y["Check recall, faint reach,<br/>route and retrieval losses"]
    Q -.->|Only original| N["Optimization remains plausible"]
    Q -.->|Original ties or wins| R["Reject nonlinear advantage"]
```

The [operator](../../../src/nomad_harness/head_trial.py) reuses the 224-pixel grid and frozen encoder cache. The [classifiers](../../../src/nomad_harness/head_models.py) share 12 epochs of identical shuffled pixels. Each training field contributes 4,096 drawn and 4,096 unmarked pixels. Compute eight fits, 48 training calibration maps and 16 validation predictions. Verify dense logits on every sampled row before calibration.

**Draw one passed both controls.** With T28 excluded, the logistic head reached 37.28% mean Dice, the identity network 39.99% and tanh 40.48%. The gain over logistic regression was +3.201 points (+8.59% relative). Only +0.488 points separated the activations. T40 lost 0.649 points against logistic regression and 3.865 points against identity. Recall fell 1.032 points against identity even as precision rose 3.398 points. See the [measurements](../threads/nonlinear-head.md), [repeat](../threads/nonlinear-head-repeat.md) and [five-region trial](../threads/five-nonlinear-head.md). [Tile overlap](context.md#overlap-on-two-draws) and [brightness](robustness.md#six-matched-arms) have different controls.

## Two separate questions about the recall loss

```mermaid
flowchart TD
    A["Same activation gain across both development draws"] --> B["T40 recall fell against identity on both draws"]
    B --> C["Keep weights fixed and recalibrate both heads"]
    C --> D["Compare original, global, contour and shuffled band"]
    D --> E{"All required Dice contrasts positive twice?"}
    E -->|Yes| F["Recalibrate the five fixed models"]
    E -->|No| G["Record the failed contrasts"]
    H["Five-region tanh · 45.79%"] --> I["Match training recall"]
    I --> J["Long omissions persist"]
    J --> K["Investigator submits a centerline penalty"]
    K --> L["Isolated training and zero-weight reproduction"]
    L --> M["Control logit differs on T11"]
    M --> N["Restore matrix layout and repeat both inference grids"]
    N --> O["46.78% Dice with shorter mean omissions"]
    O --> P["Test whether any count-matched foreground sample helps as much"]
```

The [boundary test](../threads/contour-nonlinear-head.md) asks whether existing scores suffice. The [repeat](../threads/contour-nonlinear-head-repeat.md) uses a second training draw. Both exclude T28. The [common transfer](../cycles/model-investigations/spatial-transfer.md) only opens after strictly positive matched gains on both.

The [training objective](../threads/loss-five-nonlinear-head-layout.md) changes the weights. It improved mean Dice by 0.986 percentage points (2.15% relative) over zero weight with the same seed and updates. Ten-slot retrieval fell by 2.22 points. Mean longest omission fell by 148.17 nm across regions. T39 contributed a 1,041.39 nm reduction, and T40 experienced a 37.85 nm increase. The [failure receipt](../experiments/loss-five-nonlinear-head-layout/transport.json) explains why the first attempt was blocked. The controls had to reproduce every original logit before any evaluation.

## Does the choice of sites explain the gain?

The [investigator](../cycles/model-investigations/specificity/five-nonlinear-head/review.json)
screened nine distinct abstracts from [two searches](../cycles/model-investigations/specificity/five-nonlinear-head/queries.json).
The two directly relevant papers discuss skeleton recall. Neither establishes
that training on centerlines outperforms training on the same number of
uniformly sampled painted sites on these drawings. The [registered test](../threads/foreground-five-nonlinear-head.md)
changes only the sites. A sampled pixel may coincide with the centerline.

```mermaid
flowchart TD
    C["Each training drawing"] --> S["Thinned sites · keep previous fit"]
    C --> P["All painted positions"]
    S --> N["Count sites per drawing"]
    P --> U["Uniform sample without replacement"]
    N --> U
    U --> F["Five new fits · unit weight and matched updates"]
    F --> X["Seal original and overlap predictions"]
    S --> X
    X --> M{"Centerline minus foreground<br/>mean omission below zero?"}
    X --> D{"Foreground Dice beats all four<br/>overlap references?"}
    M -->|Yes| Y["Shorter omissions than this sample"]
    M -->|No| R["Reject centerline specificity"]
    D -->|Yes| B["Eligible in the five-region table"]
    D -->|No| L["Show the failed contrasts"]
    Y --> H["Check every field and leave out one region at a time"]
    R --> H
```

The omission test averages fields within each region before weighting the
five regions equally. Its sign is the opposite of the foreground arm's
Dice comparison. Leaving out a region checks sensitivity. It cannot
change either primary decision.

## What changed with the same number of positive sites?

The [registered comparison](../threads/foreground-five-nonlinear-head-grids.md)
used identical inputs, update order and penalty weight. On overlap, uniform
foreground reached 46.05% Dice, 49.76% precision and 51.43% recall. It gained
2.464 Dice points against archive (+5.65% relative) and 0.258 against tanh.
It lost 0.727 points against centerline (−1.55% relative), with losses in all
five regions. It improved ten-slot retrieval by 4.19 points against centerline.

| Centerline minus foreground, mean longest omission | Original grid | Overlap grid |
| --- | ---: | ---: |
| T01 | −64.29 nm | −159.19 nm |
| T24 | −84.05 nm | −22.98 nm |
| T28 | −66.89 nm | −127.85 nm |
| T32 | −97.70 nm | −108.82 nm |
| T40 | −27.77 nm | +13.92 nm |
| Equal regions | **−68.14 nm** | **−80.99 nm** |
| Equal fields | −66.08 nm | −90.91 nm |

Centerline shortened omissions in seven of nine fields on overlap. The
exceptions are T44 (+20.30 nm) and T46 (+7.54 nm). Removing each region in
turn leaves a negative mean between −104.71 and −61.43 nm. These are repeated
analyses of the same observations. The [investigator](../cycles/model-investigations/specificity/five-nonlinear-head/report.json)
requests independent training draws with matched initialization to test repeatability.

The [interaction protocol](../cycles/model-investigations/objective-matrix.md)
opened a [centerline experiment](../threads/centerline-joint-t28-0.md) and
closed [foreground eligibility](../threads/foreground-joint-t28-0.md).
There are six admitted combinations. The additional difficult-examples
plus head crossing is only a shared comparator. The primary comparison
adds centerline supervision to the 48.40% untreated model. Its Dice must
improve on every registered removal. To establish positive interaction
the gain also needs to exceed the exact objective-alone gain of about
0.986 points. The investigator's 158.48 nm forecast uses field weighting.
The paired regional reference is 148.17 nm.

## Does centerline supervision still help the strongest classifier?

The [signed investigation](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json)
closed on 17 December after 35 fits. The [complete comparisons](../threads/centerline-joint-t28-0.md)
include every untreated parent, shared control and single removal. Each row
below measures the change from adding the penalty to that row's **own**
model on overlapping tiles. All models include the nonlinear head. Negative
length changes mean shorter longest missed stretches. The interaction
subtracts the +0.9856 point effect on the head alone from each paired gain.

| Other components | Dice change (pp) | Interaction (pp) | Gap, equal regions (nm) | Gap, equal fields (nm) | T40 gap (nm) | Beat all controls |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Course, depth, examples | +0.408 | −0.577 | −10.99 | −7.27 | −11.30 | Yes |
| Course, depth | −0.010 | −0.996 | −15.63 | −27.70 | −20.94 | No |
| Course, examples | +1.045 | +0.060 | −208.19 | −129.73 | +179.80 | No |
| Course | +0.696 | −0.290 | −112.16 | −114.68 | +99.49 | No |
| Depth, examples | +0.404 | −0.582 | −15.54 | −30.29 | −28.26 | Yes |
| Depth | +0.367 | −0.618 | −17.91 | −31.64 | −39.72 | No |

The primary reached 48.81% Dice. Precision rose 0.778 points over the
48.40% parent and recall rose 0.170. The only row with positive interaction
failed the complete comparison and lengthened gaps in T40. The experiment
supports incremental overlap gains on these fields. It does not establish
synergy or a cause for the smaller gain. On the original grid the primary
interaction was also negative (−0.320 points).

Against archived overlap the primary shortened the longest omission by
430.78 nm with equal region weights and 369.13 nm with equal field weights.
T40 omissions shortened 105.29 nm while recall lost 13.22 points and Dice
lost 2.76 points. The [review](../cycles/model-investigations/objective-matrix/centerline-joint-t28-0/report.json)
therefore requests a precision-matched test on new drawings with repeated
training, zero weight and count-matched foreground controls. The ongoing
[paired draws](../cycles/paired-draws/protocol.md) address seed variability
on the simpler head, on the same drawings.
