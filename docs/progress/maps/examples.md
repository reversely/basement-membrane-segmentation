# Training examples and predictions outside the drawing

[Research map](../research-map.md) · [Dashboard](http://127.0.0.1:8765/research?area=examples) · [Review](../literature/examples/README.md) · [Protocol](../experiments/example-selection/protocol.md)

**Can the same W+E classifier make fewer predictions outside the drawing?**
With T28 excluded, the [original-grid baseline](../../../artifacts/reports/inner01/inner-receipts.json)
had 37.28% mean Dice, 33.76% precision and 46.68% recall. In pooled
pixel counts, **645,714 of 942,588 predictions** fell outside the drawing.
A further 380,940 of 677,814 painted pixels were missed. The means give
each region equal weight. The counts sum pixels directly.

## Where the errors occur

| Validation region | Field | Predicted outside paint | Missed paint | Precision |
|---|---|---:|---:|---:|
| T01 | T05 | 141,355 | 45,183 | 10.44% |
| T01 | T11 | 57,872 | 33,283 | 34.36% |
| T01 | T17 | 21,757 | 36,234 | 29.45% |
| T24 | T26 | 98,742 | 49,784 | 46.86% |
| T32 | T38 | 114,511 | 11,295 | 18.15% |
| T32 | T39 | 75,519 | 35,455 | 21.34% |
| T40 | T44 | 79,140 | 105,412 | 46.51% |
| T40 | T46 | 56,818 | 64,294 | 40.86% |

T05 and T38 account for 255,866 unmarked predictions. T44 already
misses more painted pixels than it predicts outside the drawing.
A uniformly smaller mask could be harmful there. These development
counts motivate the question. They do not enter the training weights.

## What changes in training

```mermaid
flowchart TD
    A["Original W+E head<br/>One per validation fold"] --> U["Uniform weights<br/>Archived baseline"]
    A --> S["Rank only unmarked training rows<br/>Within their own field"]
    S --> H["Hard · More influence for higher scores"]
    S --> P["Permuted · Same weights shuffled"]
    H --> F["Four fits per new arm<br/>Original grid and fresh training cutoff"]
    P --> F
    U --> E["Compare predictions on eight fields"]
    F --> E
```

The [operator](../../../src/nomad_harness/example_trial.py) assigns each
unmarked row the expected influence of drawing two rows with replacement
and retaining the higher score. For ascending rank r among N rows the
weight is (2r − 1)/N. Average ranks split ties evenly. Every row retains
positive weight and no weight reaches two. The [matched design](../experiments/example-selection/design.json)
preserves all coordinates, painted weights, class mass, feature scaling
and solver settings. The control permutes the same weights among each
field’s unmarked rows. [Tests](../../../tests/test_example_trial.py)
check the probabilities by counting pair outcomes on archived scores.

## How to judge the result

```mermaid
flowchart TD
    A{"Dice above both controls?"} -.->|No| B["Stop · A smaller mask alone is insufficient"]
    A -.->|Yes| C{"Precision above both controls?"}
    C -.->|No| D["Keep segmentation gain<br/>Precision explanation unsupported"]
    C -.->|Yes| E["Check recall, faint reach<br/>and regional reversals"]
    E -.-> F["Consider a separate combination only<br/>with both single changes retained"]
```

**Draw one passed both controls.** Hard examples improved Dice by 0.279 points (+0.75% relative) against the uniform reference and 0.779 points against shuffled weights. All four regions improved over uniform weights, while T24 lost 1.229 points against the shuffled control. Precision rose 0.208 points over uniform weighting. Ten-position retrieval fell 10.42 points. Keep that loss visible alongside the [mask gain](../threads/example-selection.md), [draw sensitivity](../threads/example-selection-repeat.md) and [five-region study](../threads/five-example-selection.md).

[Hard-example training](../literature/examples/findings.json)
and [incomplete-label evidence](../literature/examples/screening.json)
support competing explanations. Unmarked tissue is uncertain. The
[drawn-course experiment](morphology.md#course-weighting) changed the
influence of painted pixels. This experiment isolates unmarked weights
on the original stride before considering any interaction with course
weighting or [overlapping inference](context.md#overlap-on-two-draws).
