# Does the centerline advantage survive a new training draw?

[Investigator request](../cycles/model-investigations/specificity/five-nonlinear-head/report.json) · [Original site protocol](../experiments/foreground-five-nonlinear-head/protocol.md) · [Signed training objective](../cycles/model-investigations/implementations/five-nonlinear-head/submission.json) · [Training operator](../../../src/nomad_harness/replication_fit.py) · [Checks](../../../tests/test_replication_fit.py)

The existing [paired comparison](../experiments/foreground-five-nonlinear-head-grids/results.json)
favored centerline supervision over an equal number of uniformly sampled
painted positions. On the overlap grid the longest omission shortened
by 80.986 nm and Dice rose 0.727 percentage points on average, weighting
the five regions equally. T40 moved in the opposite direction for
omission, increasing by 13.919 nm. The corresponding original-grid
T40 difference was −27.774 nm. Both grids used one training draw.

The signed follow-up asks whether the omission advantage persists
under repeated paired training. One draw changes the sampled examples,
the random painted positions and the classifier initialization. Every
arm in that draw shares the ordinary training examples and update order.
The question concerns training variability on these same fields. New
draws provide no additional tissue or independent validation regions.

## Four fits per fold, three comparisons to score

| Fit | Training signal on the common binary examples | Additional supervision | Verification |
|---|---|---|---|
| Ordinary tanh | Binary cross-entropy | None | Independent reference from the original head implementation |
| Unchanged | Binary cross-entropy | Accepted zero-weight function on the full centerline | Must reproduce every reference loss and the entire fitted checkpoint |
| Centerline | Binary cross-entropy | Accepted unit-weight objective on each complete thinned drawing | One value per drawing, equal weight across nonempty drawings |
| Foreground | Binary cross-entropy | Same objective on a count-matched sample drawn without replacement from painted pixels | Only the supervised positions differ from the centerline arm |

The reference consumes a separate fit and has a separate ledger entry.
It supplies the model layout, optimizer checks and independent zero-weight
comparison. The three objective fits go through the numerical sandbox.
Only those three arms continue to both-grid calibration and prediction.
The controller reserves all twenty fits for a complete five-region draw.

```mermaid
flowchart TD
    A["Controller binds accepted revision, draw and budget"] --> B["Resolve training drawings and frozen W+E features for one fold"]
    B --> C["Sample painted and unmarked coordinates"]
    B --> D["Thin each training drawing and count sites"]
    D --> E["Draw the same count uniformly from paint and record intersections"]
    C --> F["Fit standardization on the sampled examples"]
    F --> G["Record exact training arrays, scaler and field lengths"]
    D --> G
    E --> G
    G --> H["Independent ordinary tanh fit and sealed positions"]
    H --> I["Check reference state, initialization and twelve permutations"]
    I --> J["Zero-weight tanh"]
    I --> K["Full centerline objective"]
    I --> L["Matched painted-foreground objective"]
    J --> M["Verify worker values and restore reference array layout"]
    K --> M
    L --> M
    M --> N{"Every training identity and control matches?"}
    N -->|No| X["Block the dependent comparison"]
    N -->|Yes| O["Calibrate on the training fields independently for both grids"]
    O --> P["Seal held-out score maps before measurement"]
    P --> Q["Controller pairs field effects and averages within region and draw"]
```

## What stays matched

* The controller supplies `draw`. The training example seed is the
  native field number plus `offset`. The distinct foreground stream
  uses the field number plus `foreground`. The torch seed is exactly
  `initialization`. The operator never selects a draw. All three
  values are recorded separately.
* The original sampler selects up to 4,096 painted and 4,096 unmarked
  positions per training drawing. The model uses nine native features
  and 384 frozen encoder channels. The scaler sees the sampled training
  examples only. Its mean and scale apply to both auxiliary supports.
* The foreground sampler uses the existing PCG64 rule and row-major
  sorting. A centerline pixel remains eligible. Keep each drawing's
  painted population, centerline count, overlap of the two supports
  and intersections with the binary training sample. Stable hashes
  enforce the same selection whenever a field recurs in another fold
  of the draw.
* The [registered head](../../../src/nomad_harness/head_models.py) uses
  16 tanh units and twelve epochs of AdamW. A fresh generator seeded
  with the initialization seed sets the permutation order. Independent
  replay checks initial weights, all twelve permutations and update
  count against each fit.
* The [accepted loss](../cycles/model-investigations/implementations/five-nonlinear-head/validation.json)
  uses one minus mean sigmoid probability in each nonempty drawing.
  The isolated worker receives standardized rows and drawing lengths.
  Its C-order output remains in `wire.npz`. The registered
  [decoder](../../../src/nomad_harness/loss_transport.py) restores
  the reference strides in `state.npz` while preserving parameter
  bytes. The verifier checks both files.

## Controller interface

1. Construct `Training(data, draw, patch, invoke, active)` with the
   verified `loss_inputs.Inputs` of the registered nonlinear head,
   the controller's draw, accepted patch, numeric sandbox invocation
   and active `NumericTrial`. The invocation may be bound after the
   ordinary reference stage. The operator checks the scoped accepted
   sources for both objective roles.
2. Lease `reference(g, directory)` for every fold. Keep its
   `state.npz` and `positions.npz`. For each field the latter contains
   `<field>_examples`, `<field>_centerline` and `<field>_foreground`.
   Call `bind_reference(g, path, receipt)` on each committed result.
3. Lease `fit(g, arm, directory)` for each entry in `ARMS`. Pass
   `verify(g, fits)` the dictionary of arm names to committed
   `(path, receipt)` pairs. The returned evidence includes `draw`,
   `samples`, `support`, `schedule`, `coordinate_digest`, `scaler`,
   `feature_hashes`, standardized array hashes and all four state
   identities. On replay the verifier reconstructs inputs without
   optimizing another model.
4. The [trial controller](../../../src/nomad_harness/replication_trial.py)
   binds the correct sampling offset for the direct-versus-dense check
   and scores each arm as the tanh variant. The
   [replication decision](../../../src/nomad_harness/replication_design.py)
   owns admission, equal-region overlap omission, uncertainty across
   draws, the original-grid comparison, T40 monitoring and Dice.

## Evidence checked before dispatch

The focused replay used the ordinary T01-excluded fit and the three
corresponding committed objective fits. The six training fields supplied
49,152 binary examples and 25,925 positions per auxiliary support.
The two supports shared 1,134 positions. The verifier reconstructed
training coordinates, cached feature identities, all standardized row
digests, the permutation schedule and the saved state layouts. The
zero-weight checkpoint matched ordinary tanh. Crossing the two
supervised supports failed verification.

The [earlier development redraw](../experiments/nonlinear-head-repeat/design.json)
used a sampling offset of 10,000 while retaining initialization seed
zero. Both its coordinate digest and update schedule serve as an
independent check that these inputs remain distinct. These are
historical receipt checks. New replication effects require separately
authorized and completed draws.
