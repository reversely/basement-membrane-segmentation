# Frozen references for the directional continuity proposal

The [investigator's proposal](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json)
asks whether propagating scores along image-derived membrane tangents
can improve localization at a common recall. This reader establishes
which original scores, models and training inputs can support that test.
It has no authority to choose a filter, scale, strength, target recall
or decision. It cannot dispatch training or publish an outcome.

## Observed replay

On 17 December 2026 the attached project session completed job
`36330` with two passing checks in 194.81 seconds. All 32 released
validation planes matched the frozen predictors bit for bit, including
both reference arms on T44 and T46 in both draws. Each of the eight
middle heads reproduced its sampling-coordinate digest, threshold,
recall target and complete calibration receipt from the 48 training
field projections. A field can contribute to several folds with
different training heads. The 48 projections cover eight unique fields.

The checks exercised no newly fitted models or directional filters.
There is no new efficacy estimate or evidence of generalization here.
Rerun them from the attached project session with
`.\interplane.cmd submit test -q --tb=short -x tests/test_directional_sources.py`.

## Source map

The [two fusion registrations](../cycles/model-investigations/refinements/encoder-depth-repeat/jobs.json)
name the development study with T28 excluded. Each draw covers four
held groups and eight validation images. Block 6 supplies the middle
reference. The adjacent reference combines blocks 6 and 9 using the
original spatial contrast gate. Both have their original W channels,
training standardization and fitted logistic head. The second draw
shares the frozen block grids and changes the sampled coordinates.

```mermaid
flowchart TD
    A["Paired fusion registrations and released outcomes"] --> B["Source depth registrations and private read-only ledgers"]
    A --> C["Released control records with exact source, state and product hashes"]
    B --> D["Verify audited image, calibration, encoder checkpoint and frozen block grids"]
    D --> E["Select draw, held group and its original training partition"]
    E --> F["Load frozen middle head and scaler"]
    E --> G["Load adjacent head, scaler and original spatial gate"]
    F --> H["Project middle logits for the training fields only"]
    H --> I["Recreate sampling coordinates and replay all tied calibration thresholds"]
    I --> J["Verify original training recall and cutoff"]
    F --> K["Replay held middle scores without drawings"]
    G --> L["Replay held adjacent scores without drawings"]
    C --> M["Open the two original released score products for this field"]
    K --> N["Compare every float32 bit to its released reference"]
    L --> N
    M --> N
    N --> O["Record source receipts and raw score hashes"]
    J --> P["Controller can use training scores to select settings"]
    O --> Q["Controller can evaluate the registered comparison after its own barriers"]
```

The reader opens trial ledgers in SQLite read-only mode. It checks each
registration against the complete study manifest, cross-checks each job
key and committed attempt, and verifies each consumed receipt on disk.
The [later control registrations](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/jobs.json)
also bind the exact per-field source receipts and product hashes for both
references. The middle score files must agree between the original
single-block and fusion trials. The runtime scientific files, prediction
code, normalized block caches and clean-image identities must match the
source studies. A missing or mismatched product prevents use of that draw.

## Original training calibration

These values come from the two original fusion anchor sweeps. Each row
uses only the other three development groups. The recall column describes
the prior middle head's training optimum. The proposed common-recall
comparison still needs a separate prespecified target.

| Offset | Held group | Validation fields | Training fields | Original recall | Logit threshold | Swept cutoffs |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 0 | T01 | T05, T11, T17 | 5 | 74.0110% | 3.179360 | 494,897 |
| 0 | T24 | T26 | 7 | 66.7929% | 3.032586 | 525,051 |
| 0 | T32 | T38, T39 | 6 | 69.0949% | 2.956864 | 569,825 |
| 0 | T40 | T44, T46 | 6 | 68.0338% | 3.305243 | 393,513 |
| 10000 | T01 | T05, T11, T17 | 5 | 73.7575% | 3.201469 | 494,328 |
| 10000 | T24 | T26 | 7 | 67.4965% | 3.004440 | 527,841 |
| 10000 | T32 | T38, T39 | 6 | 68.9824% | 2.974541 | 571,460 |
| 10000 | T40 | T44, T46 | 6 | 65.9395% | 3.412935 | 396,599 |

Display values are rounded. The code compares the entire sweep receipt
at the recorded precision against the [first draw](../experiments/fusion-encoder-depth/results.json)
and [repeat](../experiments/fusion-encoder-depth-repeat/results.json).

## Read-only interface

| Call | Result |
| --- | --- |
| `open_pair()` | Both draws keyed by the registered fusion trial names in their original order. |
| `inspect(name)` | One draw after checking the paired releases and shared feature source. |
| `draw.record` | JSON-compatible copy of source identities, partitions, model receipts, calibrations and per-field score origins. |
| `draw.reference(g, f, arm)` | Read-only mapped logits for an original validation field. The permitted arms are `middle` and `adjacent`. |
| `draw.replay(g, f)` | Fresh bitwise replay of both validation references. No held drawing is opened. |
| `draw.predict(g, f)` | Frozen middle logits for a member of `draw.training[g]`. A validation field is rejected. |
| `draw.calibration(g, scores)` | Verified training sweep including `target`, `threshold`, `original`, `matched`, `score_hashes` and the coordinate digest. |

Call `predict` once for each training field in the fold, then supply
the resulting field-to-array mapping to `calibration`. An incomplete
set, an altered projection or a different sampling draw cannot be used.
If a score is supplied in another process, that process projects the
corresponding frozen head again before accepting it. Each product
`sha256` covers the original NumPy file including its header.
`score_hashes` cover contiguous float32 pixel bytes. The two digest
types serve different checks.
