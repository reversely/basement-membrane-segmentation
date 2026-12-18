# How a private model reaches an independent score

[Research map](README.md) · [Decision policy](study-policy.md) · [Finalist](finalist.md) · [Worker checks](../../../tests/test_study_roles.py)

The experiment asks whether a change improves equal-region Dice on four
development folds. The first engineering check is narrower. Given the
same clean fields, drawing roles, coordinates, frozen features and solver,
can an isolated build reproduce one archived prediction exactly?

```mermaid
flowchart TD
    A["One registered comparison"] --> B["One ledger row per arm and split"]
    B --> C{"Requires training?"}
    C -->|Yes| D["Anonymous training planes, masks, pitches, coordinates and approved tokens"]
    C -->|No| E["Verify frozen head, ordered training fields and coordinates"]
    D --> F["Fit scaler and head inside a single-use container"]
    F --> G["Restore bounded arrays and score training fields"]
    E --> G
    G --> H["Independent grouped cutoff sweep over every tied score"]
    H --> I{"Exact match and converged?"}
    I -->|No| J["Record failed attempt and cost"]
    I -->|Yes| K["Commit fit or calibration and queue every target"]
    J --> L{"Attempts available?"}
    L -->|Yes| B
    L -->|No| M["Mark incomplete and withhold selection"]
    K --> N["Fresh process for one clean plane, pitch and model"]
    N --> O["Check native score, mask, cutoff, lineage and time"]
    O --> P{"Every drawing and repeat returned?"}
    P -->|No| N
    P -->|Yes| Q["Evaluator opens private drawings and repeat transforms"]
    Q --> R["Commit scored split and head and score archive identities"]
    R --> S{"Whole matched comparison terminal?"}
    M --> S
    S -->|No| B
    S -->|Yes| T["Issue one assessment lease"]
    T --> U["Reconstruct eligibility from complete signed evidence"]
```

## Evidence from T28 with T01 excluded

17 December 2026. The [test](../../../tests/test_study_roles.py) used the
original W+E split, its three training regions and the 2048 × 2048 T28
image. The isolated fit received no T01 or T28 image. The prediction
container received no drawing. The evaluator checked the original
[development record](../../../artifacts/reports/inner01/inner-receipts.json).

| Observation | Result |
|---|---|
| First attempt | Two BLAS threads reproduced the scaler, iteration count, cutoff and entire mask. The largest absolute raw score error was 0.0000076294. A total of 867,322 scores differed. |
| Diagnosis | The largest fitted coefficient discrepancy was 0.00000017829. The original runtime used 16 BLAS threads. |
| Matched solver | The package now declares and verifies the BLAS thread count. With 16 threads all coefficients, the intercept and all 4,194,304 raw scores matched exactly. |
| Agreement with the drawing | Dice 44.8376%, precision 54.3429%, recall 38.1625%. The cutoff was 2.9573116302490234. The mask contained 118,216 pixels. Of those, 64,242 intersected 168,338 painted pixels. |
| Recovery | The attached check closed and reopened the ledger after the fit. It resumed at inference, refused duplicate delivery, rechecked the fitted state and score archives, and issued one assessment lease. |
| Separate map check | The 50 nm smoothing run reused the W head, recalibrated on training fields and reproduced every native score, the 1.3384771347045898 cutoff and the 16.7840% Dice score on T28. |

The first complete matched run passed two checks in 115.54 seconds.
The attached recovery test passed two checks in 114.12 seconds. The
separate frozen W comparison passed in 168.26 seconds. The recovery
run recorded 60.12 seconds for the isolated fit and 42.00 for inference
including process setup. These are measured costs on this host. They
do not by themselves forecast an entire investigation.

## Source, execution and replay

* [Numeric package](../../../src/nomad_harness/study_build.py) exports
  explicitly listed kernels from the same definitions used in the
  benchmark. The package excludes ledger, reference, network and study
  readers. It hashes every source file before staging. An approved
  feature revision occupies only its two authorized source paths.
* [Procedure](../../../src/nomad_harness/study_recipe.py) records training
  branch, physical pitch, token grid and smoothing. It supplies exact array
  shapes. The [worker](../../../src/nomad_harness/study_worker.py) restores
  the scaler and weights numerically. It loads no pickled objects.
* [Grants](../../../src/nomad_harness/study_roles.py) verify the partition,
  clean inputs, token hashes and cutoff. Every grant uses an independent
  process. Frozen feature arrays are the only per-image representation
  shared across splits. The comparison owns all fitted objects.
* [Dispatch](../../../src/nomad_harness/study_dispatch.py) separates the
  requested role from [evaluation](../../../src/nomad_harness/study_products.py).
  The evaluator receives numeric objects and receipts. A repeat view has
  route and profile agreement on common coordinates and contributes no
  additional drawing to the primary score.
* [Queue](../../../src/nomad_harness/study_queue.py) records the lease
  fence, attempt cost, result digest and newly authorized steps in the
  same transaction. A late result cannot replace a committed one.
  The monitor reads the original jobs and decisions tables.

This check exercised a single real split and a frozen calibration. The
full adaptive release, crash recovery with an active worker, positive
orientation and N branches and a cross-search release still require
separate evidence. The scores above are reproductions, with no new
claim about performance on unseen tissue.
