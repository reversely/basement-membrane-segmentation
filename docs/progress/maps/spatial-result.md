# Does the local neighborhood improve recognition?

**Decision on 17 December 2026 at 22:55 UTC.** Keep the frozen mean.
The learned spatial filter scored **52.1574%** on the overlap grid,
**0.1464 percentage points below** the two frozen scores averaged at
each pixel (−0.280% relative). Its control with the same capacity and
only pointwise inputs also beat it. Only T40 gained Dice.

[Registered comparison](../experiments/five-spatial-head/protocol.md) ·
[All fields and thresholds](../experiments/five-spatial-head/results.json) ·
[Review](../cycles/spatial-readout/neighborhood/interpretation.json) ·
[Screened follow-up](../cycles/spatial-readout/neighborhood/followup/review.json) ·
[Inspect the maps](http://127.0.0.1:8765/research?area=representation&thread=five-spatial-head)

## What changed

We asked whether nearby responses carry information for following a thin
membrane beyond what the two score maps already encode. Each held region
kept its original models and exclusion. The filter used neighbors sampled
near 50 nm with the actual acquisition pitch. The experiment retained
pointwise learning, fixed averaging and three smoothing controls to
separate access to neighbors from extra fitted parameters.

| Method | Original Dice | Overlap Dice | Spatial minus method on overlap | Spatial minus method, mean longest miss |
|---|---:|---:|---:|---:|
| Frozen mean | 50.694% | 52.304% | −0.146 pp | +64.63 nm |
| Learned pointwise | 50.657% | 52.267% | −0.109 pp | +36.40 nm |
| **Learned spatial** | **50.719%** | **52.157%** | — | — |
| Uniform | 48.761% | 49.523% | +2.635 pp | −118.14 nm |
| Gaussian 50 nm | 46.764% | 46.963% | +5.195 pp | −259.97 nm |
| Gaussian 100 nm | 40.323% | 40.785% | +11.372 pp | −418.89 nm |
| Archive | 41.040% | 43.586% | +8.572 pp | −294.82 nm |

These are comparisons on the same nine TEM drawings. Average fields
equally within a region and then the five regions equally. A positive
omission change means that more of a drawn course went undetected.

## Where the forecast failed

Against the frozen mean, overlap recall rose 0.125 pp while precision
fell 0.171 pp. The overlap Dice changes by region were −0.377 pp in T01,
−0.391 in T24, −0.071 in T28, −0.063 in T32 and +0.170 in T40.
T01 recovered more marked pixels and lost Dice. T28 gained 0.745 pp
on the original grid and lost on overlap. Omitting any one region left a
deficit between 0.085 and 0.225 pp. Matching training recall also left
a 0.149 pp overlap deficit. Seven of thirteen conditions failed.

```mermaid
flowchart LR
  P["Two frozen depth maps"] --> B["36 training field and fold pairs"]
  B --> A["Pointwise fit"]
  B --> S["Spatial fit"]
  P --> F["Frozen mean and fixed filters"]
  A --> H["Lock all held scores"]
  S --> H
  F --> H
  H --> V["Compare both grids and cutoffs"]
  V --> N["Spatial lost to both learned pointwise and frozen mean"]
  B --> C["Check ledger, file hashes and exclusions"]
  C --> R["Independent cutoff-transfer review"]
```

## What can be reused

The main trial committed 111 jobs in 1,547.47 seconds with 1,502.64 CPU
seconds and 3.73 GB recorded storage. Its eight new fits complemented
two from the [cost fold](../threads/spatial-head-cost.md). Replay
reproduced the released digest. The spatial mechanism failed its test.
The fold-specific training projections remain useful for the separately
motivated [cutoff-transfer hypothesis](field-calibration.md). That study
uses the raw scores and can proceed only with verified inputs and a
separate admission.
