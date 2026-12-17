# From four predictions to a private research decision

[Phase 5 §§4–5](../../NOMAD_Phase_5.md) · [Evaluator](../../../src/nomad_harness/study_evidence.py) · [Replay checks](../../../tests/test_study_evidence.py) · [Native decisions](native-triggers.md) · [Encoder decisions](encoder-triggers.md) · [Review decisions](review-triggers.md)

Each search excludes one region. In each of the four remaining validation folds, the controller pairs **L** (local moments), **W** (wider moments), **E** (frozen encoder) and **W+E** (both branches). The evaluator receives each original field and its four predictions after the isolated workers have finished. It can explain changes in segmentation, reach, placement and review retrieval without fitting a head or dispatching a trial.

```mermaid
flowchart TD
    A["One private search"] --> B["Four inner folds, one matched fit per method and fold"]
    B --> C["Verify fitted state, prediction objects, field and training threshold"]
    C --> D["Four native score maps and the displaced encoder diagnostic"]
    D --> E["Generate review proposals from the clean image and predictions"]
    E --> F["Seal each pool, then evaluate review against the reference"]
    D --> G["Measure native masks and shared reference geometry"]
    G --> H["Calibrated counts, losses, ranks and 1%, 2%, 4% reach"]
    G --> I["Paired placement, route choices, middle and chord recovery"]
    G --> J["Constant, location, intensity, low-gradient and displacement controls"]
    H --> K["Seal field evidence and private site details"]
    I --> K
    J --> K
    K --> L{"Exactly four matched methods on every development field?"}
    F --> L
    B --> L
    L -->|No| M["Reject the join"]
    L -->|Yes| N["B and D decisions from calibrated and equal-area changes"]
    L -->|Yes| O["G and N decisions from geometry, retrieval and displaced features"]
    L -->|Yes| P["Separate review observations remain available for T and V"]
    N --> Q["Controller checks authorization and budget"]
    O --> Q
    P --> Q
```

## Field contract

`observe(search, fold, field, *, image, truth, pitch, scores, thresholds, displaced)` accepts a clean native uint8 acquisition, its boolean drawing and the common axis step in nm. The manifest binds shape, bytes, painted count, calibration and fold membership. Both dictionaries must contain exactly the four benchmark methods. Each score is a finite, nonconstant native float32 map. Each threshold is the stored training cutoff for that head.

The supervisor verifies the isolated worker's fitted head, score, submitted mask and displacement object before opening them. The W+E worker reconstructs the original logits and shifts **only the encoder contribution** by half the field in both axes, retaining the native contribution and intercept. The evaluator rejects an unchanged map, a rolled whole output or a pair of opposite pixels that both change in the same direction. These are necessary checks. The raw array alone cannot prove which head produced it, so the supervisor retains the numeric receipts.

The returned record is JSON with a SHA-256 `receipt` over its other keys.

| Keys | Meaning and use |
|---|---|
| `search`, `fold`, `field`, `pitch`, `image`, `drawing`, `implementation` | Scope, calibration and identities of the input data and evaluator code |
| `score_hashes`, `masks`, `displaced`, `thresholds` | SHA-256 of C-order float32 logits, boolean mask bytes and displaced logits, plus unchanged cutoffs. Archive and container hashes remain separate |
| `counts` | Per-method full-field painted, predicted and intersection counts with Dice, precision and recall. These must agree with the independent split receipts |
| `methods` | Per-method counts, scores and mask identities, calibrated threshold, recovery R and faint reach F at each area, route preference P and checks, profile errors and biases. Pass `methods[m]` as the metrics for [review evaluation](../../../src/nomad_harness/study_review.py) |
| `loss_counts`, `losses` | Faint-site losses at 2% area and separate calibrated-mask losses with rank, displacement, recovery and missed-by-both counts at all three areas |
| `shared` | Paired placement error and displacement differences on exactly the sites reached by both methods, retaining eligible counts, shared counts and fractions |
| `controls`, `audit` | Four image controls, four rolled output maps, one displaced encoder map, plus the verified image and L/W identities for a possible zero-reach finding |
| `routes` | Sealed reference partition, route choices, subset counts, original and shifted preferences, drawn middle and chord recovery for each method |
| `details` | Base64 of compressed private JSON. Check the decoded gzip bytes against `losses.details` before reading `annotations`, `perturbations` and per-method ranks, profiles and sensitivities |

The calibrated mask uses `score >= threshold`. At equal area, tied pixels get fractional recovery weight. Strict faint reach uses the highest sample within 100 nm on either side of the reference. The wider 250 nm corridor explains displaced peaks. The original faintest quarter remains fixed across methods. An empty denominator stays unavailable. Shared placement compares medians over the same sites, including when no shared site exists and both differences are unavailable.

Under `details.methods[m].diagnostics`, Phase 4 preserves continuity for the calibrated mask and each selected area, the 500, 1,000 and 2,000 nm route partitions, the half-interval shift, the 50 and 150 nm profile checks, and the inclusive cutoff check. Each comparison retains the original site identities and reference strata. The evaluator checks all three area endpoints, the default 100 nm profile records and the two 1,000 nm route partitions against the primary measurements. Under `details.perturbations`, each rolled prediction reuses its own parent's threshold. The shifted encoder control uses the W+E threshold.

## Joining the search

`diagnose(search, *, observations, native, reviews)` requires complete dictionaries. Supply `observations[fold][field]` from the field step and `reviews[fold][field][method]` from the separate review evaluator's `observation` member. The latter retains the worklist, target strata and actual per-budget retrieval. The join requires matching map and mask bytes, field, search, fold, method, endpoint values and target identities.

`native` contains exactly the 16 keys `inner/{search}/{fold}/{method}/0`. Supply [compact split records](../../../src/nomad_harness/study_products.py) with the method, fold, seed offset, training and validation field lists, whole-field counts under `fields`, threshold, coordinate digest, fitted-state hash, runtime digest and receipt digest. Both encoded arms also identify the same cached features on every training and validation field. Training coordinates and runtime must agree across all four arms of a fold.

The result retains `search`, `implementation`, `sources` with the fit-set digest and individual observation and review receipts, `mechanisms`, `losses`, `shared`, `controls`, `routes`, both policy outputs under `native` and `encoder`, and the enclosing `receipt`. Individual field records retain the detailed private geometry. The aggregate references it by digest. Keep these records within their search. The evaluator reads no other study, makes no budget reservation and never changes a ledger.

## What the T01 exclusion replay established

The test opened the archived [development fits](../../../artifacts/reports/inner01/inner-receipts.json), maps and frozen features for six validation fields. It reconstructed the displaced branch from each stored W+E head, measured all 24 native predictions and regenerated their proposal pools. The recorded [mechanisms](../../../artifacts/reports/inner01/mechanisms-evidence.json), [losses](../../../artifacts/reports/inner01/losses-evidence.json), [controls](../../../artifacts/reports/inner01/controls-evidence.json) and [review summaries](../../../artifacts/reports/inner01/review-evidence.json) supplied the comparisons. T01 itself remained excluded.

Changes below are paired field means within each region, in percentage points. Positive values favor higher scores. The controller uses unrounded values.

| Region | Comparison | Dice | Recall | Recovery R | Faint reach F | Route preference P |
|---|---|---:|---:|---:|---:|---:|
| T28 | W vs L | +3.754 | −36.535 | 0.000 | 0.000 | +22.581 |
| T32 | W vs L | +2.946 | −68.174 | +6.121 | +0.197 | −2.500 |
| T40 | W vs L | +8.710 | −27.542 | +2.562 | +5.789 | +7.895 |
| T40 | W+E vs W | +13.768 | +5.708 | +17.909 | +14.197 | +13.158 |

* **Brightness.** T32 and T40 both showed calibrated recall losses associated with rank, even though average equal-area reach increased. The recurring evidence qualifies the matched local and global brightness comparison. T28 independently had zero faint reach for both native maps at 2% area. Its image and rank audit supports a frozen probe.
* **Direction.** The T32 route reversal persisted under the geometry checks. This single region qualifies a within-image route and corridor probe.
* **Encoder location.** On T40, W+E lost 12.500 points of Q10 despite higher Dice, R, F and P. With only the learned contribution shifted, R and F fell 10.818 and 20.925 points below W. The [recorded grid evidence](../../../artifacts/reports/inner01/grid-evidence.json) and the replay both identify T40 for the frozen grid check.

Both checks passed in the attached workspace. The initial benchmark replay took 105.74 seconds. The complete replay, including the Phase 4 sensitivities and threshold checks for all five prediction perturbations per field, took 176.04 seconds. It also verified JSON round trips and input-order independence, and rejected a rolled whole output presented as the displaced encoder, mismatched reviews, substituted site records, a missing split and foreign fields.

These are historical development results. The replay does not schedule the authorized investigations or measure new five-region performance.
