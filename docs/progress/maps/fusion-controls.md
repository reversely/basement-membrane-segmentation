# Which part of block 6 + 9 fusion helps?

[Representation review](../cycles/model-investigations/reviews/encoder-depth-repeat.json) ·
[Original assignment](../cycles/model-investigations/refinements/encoder-depth-repeat/assignment.json) ·
[Original rules](../cycles/model-investigations/refinements.md) ·
[Numeric operator](../../../src/nomad_harness/secondary_fusion.py)

## What the two draws measured

On 17 December 2026, the [first draw](../threads/fusion-encoder-depth.md) and
[repeat](../threads/fusion-encoder-depth-repeat.md) tested gated blocks 6 + 12.
Their spatial shuffle beat that gate on both draws. The
[paired decision](../cycles/model-investigations/refinements/encoder-depth-repeat/decision.json)
stopped promotion. The subsequent [literature review](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json)
proposed a separate question about directional continuity.

Both trials included gated 6 + 9 as a comparator. The following figures come from
the published maps. Each region contributes equally after averaging its fields.
Both draws use the same eight fields across four regions, excluding T28.

| Training offset | Block 6 | Block 9 | Gated 6 + 12 | Gated 6 + 9 | 6 + 9 vs 6 | Relative change vs 6 | At matched training recall vs 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [0](../experiments/fusion-encoder-depth/results.json) | 39.727% | [35.862%](../experiments/encoder-depth/results.json) | 40.354% | 41.388% | +1.662 pp | +4.18% | +1.602 pp |
| [10,000](../experiments/fusion-encoder-depth-repeat/results.json) | 39.054% | [35.915%](../experiments/encoder-depth-repeat/results.json) | 39.524% | 40.920% | +1.867 pp | +4.78% | +1.475 pp |

The first four score columns show whole-field Dice at each arm's training-selected
cutoff. The last column uses the closest training recall to block 6, which allows
different recall on held-out fields. Differences are computed before rounding.
The original fusion releases store gated 6 + 9 as
`comparisons.adjacent.estimate.parent` and block 6 as
`comparisons.middle.estimate.parent`. The corresponding recall-matched results
are `matched.adjacent.parent` and `matched.middle.parent`. Block 9 is the
`late` control in the linked single-block releases.

| Gated 6 + 9 minus block 6 | Dice at offset 0 | Dice at offset 10,000 |
| --- | ---: | ---: |
| T01 | +2.027 pp | +2.813 pp |
| T24 | −1.568 pp | −3.954 pp |
| T32 | −0.270 pp | −2.495 pp |
| T40 | +6.458 pp | +11.103 pp |
| T40 field T44 | +8.132 pp | +12.315 pp |
| T40 field T46 | +4.783 pp | +9.891 pp |

The largest gain came from T40. Both T24 and T32 lost Dice twice despite recall
gains. T24 precision fell by 7.231 and 9.975 percentage points. Treat these
contrasts as exploratory. These fields already influenced the question, unmarked
anatomy is uncertain, and neither draw measures generalization to new images.

## The missing controls

The original uniform and shuffled arms used blocks 6 + 12. They leave open how
much of the 6 + 9 gain comes from averaging the representations or from assigning
weights to specific pixels. The operator below supplies the two corresponding
6 + 9 controls if the controller authorizes that question. This page records no
new fit, registration, advancement decision or five-region result.

```mermaid
flowchart TD
    A[Released single blocks and fusion on both draws] --> B{Controller authorizes a paired test?}
    B -- No --> C[Retain observations only]
    B -- Yes --> D[Verify the registered draw, study and exact source receipts]
    D --> E[Four folds per draw, T28 excluded]
    E --> F[Reuse block 6 and block 9 tokens at the original sampled pixels]
    E --> G[Reuse held-out maps for block 6, block 9 and gated 6 + 9]
    E --> H[Reuse 6 + 9 gate from each fold and field]
    F --> I[Uniform mixing with equal weights]
    F --> J[Mix with shuffled weights]
    H --> J
    I --> K[Fit the same linear head separately for each control]
    J --> K
    K --> L[Select cutoffs on training fields only]
    E --> M[Reuse block 6 recall target and both original gate cutoffs]
    M --> L
    L --> N[Seal both controls on all eight held-out fields]
    G --> O{All maps and receipts verified?}
    N --> O
    O -- No --> P[Stop before evaluation]
    O -- Yes --> Q[Compare gated 6 + 9 to each of the four controls]
    Q --> R[Whole-field Dice, precision, recall and regional effects]
    Q --> S[Recall-matched effects and realized recall]
    Q --> T[Seams, interiors, placement and route diagnostics]
    R --> U[Return each draw to the controller]
    S --> U
    T --> U
```

## What the comparison preserved

- The controller supplies a complete design to
  `secondary_fusion.run(name, action, expected=design)`. The proposal must match
  the approved design and identify the original fusion trial for that draw.
  The original 6 + 12 assignment cannot authorize additional fits.
- The operator reopens committed block 6 and 9 token grids. Each original
  single-block fit, the adjacent fit, training distribution, gate and held-out
  projection must match its receipt. Training coordinates are checked by digest.
- Both controls keep the original native channels and 384 learned channels. The
  uniform arm averages the aligned features equally. The shuffled arm permutes
  that fold's saved 6 + 9 weight map within the entire field using the original
  field-seeded shuffle before selecting training pixels. Each draw requires
  eight new fits, two per fold.
- The operator retains the original block 6 and gated 6 + 9 cutoffs. Block 9
  receives the missing training-recall sweep using its frozen model, and its
  original cutoff must reproduce exactly. Each control uses the same sweep.
- Each new field job seals `uniform.npy`, `shuffled.npy` and their proposal pools.
  All eight jobs must commit and pass verification before scoring begins for
  that draw. Existing predictions are read from their original jobs.
- `fields[field].applied.sources[arm]` identifies the trial, registration,
  fold, ledger method, product, fitted state, product SHA-256, canonical receipt
  digest and receipt file SHA-256. For `adjacent`, the source is the original
  fusion trial's field job and the product is `adjacent.npy`. For `late`, the
  source is the single-block trial's `late-<field>` job and its `score.npy`.
  Native and recall-matched cutoffs are in `applied.thresholds` and `applied.matched`.
- The [read-only checks](../../../tests/test_secondary_fusion.py) use the actual
  published trials, cached training samples and frozen fitted states. They
  compare feature arithmetic and native projections without launching a trial.

## How to read the result

The candidate is `adjacent`. Each comparison uses the candidate minus one
of `middle`, `late`, `uniform` and `shuffled`. Multiply `gains[arm]` by 100
for the Dice difference in percentage points. Multiply
`comparisons[arm].estimate.relative` by 100 for the percentage change against
that comparator, when defined. Read `matched[arm].delta` alongside the stored
training residuals in `fits[fold].arms[arm]` and the actual held-out recall in
`fields[field].matched[arm]`. The controller receives both draws separately
and owns any subsequent research decision.

## Why the gate closed

[First draw](../threads/controls-fusion-encoder-depth.md) · [Second draw](../threads/controls-fusion-encoder-depth-repeat.md) · [Decision](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/decision.json) · [Investigator findings](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/report.json)

Gated mixing scored 41.39% and 40.92% Dice on the four development
regions. Each row measures the gate against a different control. The last
two columns apply thresholds matched on training recall. All point
differences below use equal region weights.

| Control | First, pp | Relative | Second, pp | Relative | Matched first, pp | Matched second, pp |
|---|---:|---:|---:|---:|---:|---:|
| Block 6 | +1.662 | +4.18% | +1.867 | +4.78% | +1.602 | +1.475 |
| Block 9 | +5.526 | +15.41% | +5.006 | +13.94% | +5.573 | +4.911 |
| Equal mixing | +0.080 | +0.19% | −0.035 | −0.09% | +0.052 | −0.055 |
| Shuffled weights | +0.180 | +0.44% | +0.092 | +0.23% | +0.062 | −0.055 |

The visible gain against block 6 was concentrated in T40. The gate
beat block 6 in only two of four regions on each draw. On T26, precision
fell 7.23 and 9.98 points while recall rose 5.91 and 4.40 points. On
T44 the gain over block 6 exceeded eight points on both draws, yet
the comparison with equal mixing reversed. After matching, the change
against shuffled weights also reversed. This leaves no reproducible
evidence that the spatial weights helped. The two draws sampled the
same images. Neither mask eligibility nor the mechanism test passed.
