# Which procedure leaves one private search?

[Phase 5 §§6–7](../../NOMAD_Phase_5.md) · [Phase 6](../../NOMAD_Phase_6_Prompt.md) · [Ranking and confirmation](finalist.md) · [Protected resources](study-policy.md) · [Controller adapter](../../../src/nomad_harness/study_selection.py) · [Checks](../../../tests/test_study_selection.py)

Each search excludes one region. Its candidate list closes before the second draw. The highest four-region mean whole-field Dice advances once against W. The controller preserves the evidence for every eligible model, including which local measurements worsened. A gain in review retrieval never changes the mask ranking.

```mermaid
flowchart TD
    A["Closed development search"] --> B["Check all native folds and released adaptive comparisons"]
    B --> C{"Exact procedure, build, controls, fields and original draw?"}
    C -->|No| D["Reject inconsistent receipts or exclude incomplete arms"]
    C -->|Yes| E{"Deployable calibrated segmentation?"}
    E -->|No| F["Keep the diagnostic or review finding separately"]
    E -->|Yes| G["Average full-field Dice within region, then equally across four regions"]
    G --> H{"W available and complete?"}
    H -->|No| I["Document a blocked search"]
    H -->|Yes| J{"W leads or ties?"}
    J -->|Yes| K["Lock W with the original seed schedule"]
    J -->|No| L["Break other ties by comparable median time, then method ID"]
    L --> M["Freeze one challenger, W, build, recipe, replay field and recorded timings"]
    M --> N["Repeat four matched folds with seed offset 10000 and training-only calibration"]
    N -->|W fails| I
    N -->|Challenger blocked| K
    N -->|Missing work| O["Keep confirmation pending"]
    N -->|Complete| P{"Saved first-draw build reproduces the original prediction?"}
    P -->|No| Q["Require implementation review"]
    P -->|Yes| R{"Second mean paired Dice gain strictly positive?"}
    R -->|No| K
    R -->|Yes| S["Lock challenger with the original seed schedule"]
    I --> T{"Five immutable decisions or blocks?"}
    K --> T
    S --> T
    T -->|No| U["Hold all outer inference"]
    T -->|Yes| V["Score the four fixed benchmarks and each available locked procedure"]
```

## What enters the roster

| Evidence | Treatment |
|---|---|
| L, W, E and W+E on each native development fold | Preserve the benchmark recipe, field counts, seeds, measurement version and per-image inference times |
| W and W+E smoothed at 50 or 100 nm | Use the calibrated score for each support. Check the original fitted state and paired native controls |
| Untouched B brightness arms and D orientation arms | Require the complete matched comparison. Preserve the implementation grant and both sources, including any accepted coding-agent revision |
| N expansion, S fixed working pitch, G average or overlap | Require their own four-fold scored procedures, associated controls and original authorization |
| Removal of the 500 nm support and G grid offsets | Diagnostic probes. They can open subsequent comparisons |
| Displaced features, artificial mismatches, edited acquisitions and reference-assisted measurements | Control evidence only |
| M placement on an unchanged mask, T tracing and V ranking | Retain findings outside the segmentation leaderboard |

The matched brightness, orientation and channel-count alternatives operate on original acquisitions and can each produce a calibrated mask. The planner treats them as deployable alternatives. A failed or partial comparison cannot put its most favorable member forward.

Each candidate keeps its observed recovery, faint-site reach, route preference, profile error and ten-slot retrieval by field. Its `evidence.local_vs_W` records paired changes and shared profile counts. Profile error uses only sites admitted by both maps. The individual absolute medians can come from different sites, so [the ranking function](../../../src/nomad_harness/finalist.py) leaves their direct difference unavailable without matched identities. The separately measured common-site difference remains visible. An empty intersection has no error estimate.

## From selection to worker admission

1. After the [private scheduler](../../../src/nomad_harness/study_actions.py) closes the search, call `plan(queue, state, budget_limited=...)`. The [history](../../../src/nomad_harness/study_history.py) supplies the sealed original assessment and its benchmark comparison name. Each `state['choices'][name]` is a released [matched assessment](../../../src/nomad_harness/study_contrasts.py). The paired smoothing assessment and its comparison name travel separately as `smoothing` and `smoothing_name`. The planner verifies registrations before reading products from this search. It retains outstanding concerns and returns a sealed snapshot with `search`, compact `first` receipts and the complete `finalist` evaluation.
2. Save the snapshot as `state['confirmation']`. Call `confirmation(frozen)`. A direct W outcome needs no jobs. Otherwise, pass the returned admission arguments to the [queue](../../../src/nomad_harness/study_queue.py) through its normal transactional successor path. The batch contains one fixed development image for a saved-build replay. The replay uses the exact first-draw inference receipt, including the original calibrated mask. Its outputs never update the model.
3. Call `decide(frozen)` for a direct lock, or `decide(frozen, queue, name)` after the protected draw. Supply `blocked={method: reason}` only for documented terminal failures. Missing work is pending. A replay mismatch requires implementation review. An explicit W failure blocks the search. A challenger failure or nonpositive second-draw gain retains W.
4. Persist the complete terminal decision. Its `receipt` contains the original ranking and exact lock. The separate sealed `selection` holds both compact draws and identities of the frozen snapshot and decision. `replay(decision)` reconstructs both numerical decisions from these records alone. It never consults new timings, candidate updates or outer scores.
5. `outer(decision)` checks replay and returns admission arguments for a locked search. The queue requires five terminal search decisions before admitting any outer work. For both protected phases, `authorization.plan.source_plan` preserves the original adaptive grant and `procedures`, `builds` and `revisions` bind the exact numeric jobs. The isolated worker receives only its scoped inputs.

## Counting fits separately from map evaluations

| Winner type | Confirmation fits across four folds | Additional confirmation recalibrations | Fixed outer fits | Additional locked fits per search |
|---|---:|---:|---:|---:|
| W leads or ties | 0 | 0 | 4 | 0 |
| L, E or W+E | 8 | 0 | 4 | 0 |
| Smoothed W | 4 | 4 | 4 | 0 |
| Smoothed W+E or a deployable transformation of its grid | 8 | 4 | 4 | 0 |
| Separately trained adaptive recipe | 8 | 0 | 4 | 1 |

Confirmation reserves up to eight fits. The admission records the actual independent heads under `fits` and the frozen transformations under `recalibrations`. The optional outer slot is `extra_fits`. A transformed W+E challenger requires a fresh W+E head on the second draw. Only W and the registered challenger enter the second comparison. Every transformation recalibrates on the training partition of its own draw. The original first-draw state is reserved for replay. All attempts, including failed calls, remain chargeable.

## Historical verification

With T01 excluded, the [recorded benchmark comparison](../../../artifacts/reports/inner01/confirmation-evidence.json) placed E at **36.719%** mean development Dice, W+E at **36.651%** and W at **17.051%**. The [second draw](../../../artifacts/reports/inner01/confirmation-receipts.json) confirmed an E advantage over W of **19.452 percentage points**. The saved-build check used T26. These are archived inner comparisons. They supply no new outer result and do not authorize a prospective search.

All five [checks](../../../tests/test_study_selection.py) passed in the attached harness on 17 December 2026 with `.\interplane.cmd submit test -q --tb=short tests/test_study_selection.py`. They replay the historical decision, check a W fallback and incomplete pairs, and reconstruct authorized roster inputs and protected job recipes. A separate completed T28/T24 timing split verifies product identities and excludes the repeat image from the timing denominator. Its measurements never enter the T01 comparison.

Historical receipts predate the current individual prediction grants. Exercising the full queue path from a private roster to an outer release requires new committed study products and all five terminal decisions.
