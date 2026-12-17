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
