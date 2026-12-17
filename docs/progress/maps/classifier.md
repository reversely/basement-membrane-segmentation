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
