# Which method advances to confirmation?

[Research map](README.md) · [Selection protocol](../../NOMAD_Phase_5.md) · [Runtime contract](../../NOMAD_Phase_6_Prompt.md) · [Decision code](../../../src/nomad_harness/finalist.py) · [Replay checks](../../../tests/test_finalist.py)

**One private search gets one paired confirmation.** Its exclusion group stays outside training, calibration and comparison. The controller closes the search and freezes all eligible methods before requesting the second draw. The decision code reads only the supplied development receipts. It cannot access a leaderboard, dispatch a fit or write a decision.

## From the closed search to the locked method

```mermaid
flowchart TD
    A["Freeze the registered roster in one search"] --> B{"W complete in all four validation regions?"}
    B -->|No| C["Block this search and preserve the reason"]
    B -->|Yes| D["Verify every field, native pixel count, training split and coordinate digest"]
    D -->|Inconsistent| E["Reject the evidence and review implementation"]
    D -->|Valid| F["Exclude incomplete comparisons, diagnostic arms and review-only findings"]
    F --> G["Mean Dice across four equally weighted regions"]
    G --> H{"W leads or shares the lead?"}
    H -->|Yes| W["Lock W with the fallback reason"]
    H -->|No| I{"Several challengers tied?"}
    I -->|No| J["Freeze the challenger and its replay image"]
    I -->|Yes| K{"Recorded timings share one protocol?"}
    K -->|Yes| L["Lowest median inference time, then stable ID"]
    K -->|No| M["Stable ID"]
    L --> J
    M --> J
    J --> N["Reserve W and challenger in four splits with field seeds plus 10000"]
    N -->|W blocked| C
    N -->|Challenger blocked| W
    N -->|Work missing| O["Pending with the missing splits or replay"]
    N -->|Both complete| P{"Saved build reproduced its fixed development image?"}
    P -->|Failed| E
    P -->|Matched| Q{"Positive mean paired Dice gain on draw two?"}
    Q -->|No| R["Record sampling sensitivity"]
    R --> W
    Q -->|Yes| S["Lock challenger"]
    W --> U["Use original field seeds for final refit"]
    S --> U
```

## What the archived development records establish

The checks reconstruct the [four benchmark methods](../../../artifacts/reports/inner01/inner-receipts.json) in each search independently. The leaders and all four second-draw regional differences per search agree with the [saved decisions](../../../artifacts/reports/inner01/confirmation-evidence.json) and [second-draw receipts](../../../artifacts/reports/inner01/confirmation-receipts.json). The original plans also listed smoothing transformations. This check covers the fitted benchmark arms. Every entry below measures development data. The five rows overlap in training and validation fields, so averaging them would give a misleading challenge score.

| Excluded group | Validation fields | Leader | First W Dice | First leader Dice | Change in points | Relative change | Second paired change in points |
|---|---:|---|---:|---:|---:|---:|---:|
| T01 | 6 | E | 17.05% | 36.72% | +19.67 | +115.35% | +19.45 |
| T24 | 8 | W+E | 12.78% | 35.13% | +22.35 | +174.89% | +20.94 |
| T28 | 8 | W+E | 16.87% | 37.28% | +20.41 | +121.03% | +20.22 |
| T32 | 7 | W+E | 18.26% | 41.01% | +22.75 | +124.63% | +24.07 |
| T40 | 7 | W+E | 13.65% | 37.21% | +23.56 | +172.67% | +24.19 |

**A higher mean can hide a loss.** With T01 excluded, E gained 19.67 points across four regions. In field T46 its Dice fell from 28.36% to 24.61%. At 2% selected area, faint-site reach fell from 44.21% to 24.21% and skeleton recovery from 25.10% to 23.87%. The [field evidence](../../../artifacts/reports/inner01/mechanisms-evidence.json) remains attached to the comparison. The controller can use those losses to investigate the failure before closure.

**Why the identity of the pair matters.** A separate contract check admits both [brightness arms](../../../artifacts/reports/inner01/adaptive-receipts.json) on W+E as deployable candidates with T40 excluded. B-global+E scored 37.278% against W+E at 37.211%, a difference of 0.066 percentage points before rounding. Their original experimental roles must be set by the controller before comparison. The archive contains a second draw for W+E and W. Using it to confirm B-global+E is rejected. Removing one fold of the matched brightness arm excludes both arms. This check made no change to the original roster or selections.

The four recorded fold inference times gave medians of 2.245 seconds for B-global+E and 2.173 seconds for B-local+E. The higher Dice determined the leader. The benchmark receipts contain job durations but lack separate comparable inference observations. Their inference timing remains unavailable.

## Controller interface

1. Call `plan(search, first, candidates, *, budget_limited=False)` at closure. Supply only committed rows from this search. Key `first` by `phase/search/fold/method/0` with phase `inner` or `adaptive`. Each row contains method, fold, seed offset, training and validation field lists, fitted-state and runtime hashes, a finite threshold, training coordinates or their digest, and native field counts plus Dice, precision and recall. A compact row also carries the original receipt digest. The controller verifies the underlying artifacts before passing their references.
2. Key `candidates` by method ID, including W. Each deployable declaration has `role=segmentation`, `source_digest`, `training_recipe`, `ranking_mode`, `measurement_version`, `evidence` and `concerns`. The controller sets the roles. Keep `reference_assisted`, `artificial_mismatch`, `negative_control`, `diagnostic` and `review_only` in the evidence record and outside ranking. Record a terminal failure under `blocked`. An adaptive arm declares `parent`, `changes` and its required `controls`. Register matched arms in each other's controls. A two-change arm requires both single changes plus its parent.
3. Supply optional `timing` with a protocol ID and the list of inference observations in `seconds`. For local review attach `local[field]` with the scored `receipt_digest` and available R, F, P, Err and Q10. Paired profile error requires the same `profile_sites_digest` on both sides. A missing comparison gives null. A measured tie gives zero. The signed change in painted hits is net recovery. Identifying which individual sites were lost requires the supporting site records.
4. Persist the plan and its digest before dispatch. `comparisons` retains counts through its underlying `arms`, per-field effects, fields per region, regional and overall precision, recall and Dice, relative Dice gain and local trade-offs. Each field receives equal weight within its region, then each region receives one quarter. `ranking.path` records the tie resolution. The plan's `request` specifies the only authorized pair, eight fits, training seeds, calibration partitions and the first draw's saved head and field for replay. W leadership produces no request.
5. Call `decide(plan, second=None, *, replay=None, blocked=None)`. Key `second` by `confirmation/search/fold/method/10000`. Both methods must share each new draw and differ from the initial coordinates. Recalibrate on that split's training images. For `replay`, supply the recorded `request.replay` identity plus `status` of `matched` or `failed` and the verifier's SHA-256 `evidence` reference. For terminal failures, map each affected method to its reason in `blocked`. A missing receipt alone leaves the request pending.
6. The result contains `search`, `state`, `selected`, `reason` and `receipt`. A `locked` result contains the method identity, evidence, outstanding concerns, W comparator, original field seeds and a separate budget-limited fallback flag. A `blocked` result names the unavailable W comparison. Both `implementation_review` and `pending` require further work. Persist only terminal outcomes. The controller owns the immutable ledger write and the global release barrier.
7. Call `replay(record, first, second=None)` with the committed decision and original scoped receipt maps. It reproduces the canonical record using stored timing observations, replay evidence and failure reasons. Changing input order leaves the decision unchanged. Changing the submitted pair, original plan or required evidence invalidates replay.

## Evidence limits

The checks ran in the attached workspace with `.\interplane.cmd submit test -q --tb=short tests/test_finalist.py`. Eight passed on both submissions. The second included the local trade-off checks. No new search or refit ran. The historical compact receipts record training fields, an offset, coordinate digests and thresholds. They lack separate per-field seed and calibration attestations. The decision verifies these when supplied and leaves absent attestations visible. It consumes the prior saved-build replay evidence without repeating inference. The independent evaluator still owns artifact validation and calibration.

The measured archive supplies strictly positive second-draw gains, with no exact top Dice tie, reversal or failed build replay in these five benchmark comparisons. Those branches remain unexercised on measured examples. The controller must integrate scheduling, reserve the complete comparison, verify builds and commit terminal results before outer scoring can begin.
