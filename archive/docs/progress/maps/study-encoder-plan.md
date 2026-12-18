# When does encoder evidence justify another comparison?

[Phase 5 §§5–6](../../NOMAD_Phase_5.md) · [Decision rules](encoder-triggers.md) · [Private assessment](study-assessment.md) · [Scheduling](study-policy.md) · [Planner](../../../src/nomad_harness/study_encoder_plan.py) · [Replay checks](../../../tests/test_study_encoder_plan.py)

W uses native image features, E uses the frozen encoder and W+E combines them. The first question is whether W+E recovers more of the drawing while making a worse route choice or retrieving fewer faint intervals. The private assessment shifts only the learned contribution by half a field. A loss of the original gain suggests a spatial test (**G**). A surviving gain suggests a matched channel-count control (**N**). A partial loss can support both.

```mermaid
flowchart TD
    A["One complete private assessment and 16 compact fit records"] --> B{"Original methods, heads, fields, native and review receipts agree?"}
    B -->|No| X["Reject mixed or changed evidence"]
    B -->|Yes| C{"W+E beats W on recovery or faint reach and loses route preference or Q10?"}
    C -->|Yes| D["Compare the displaced joint prediction with W and aligned W+E"]
    D -->|Aligned beats displaced| G["G · Freeze both E and W+E heads"]
    D -->|Displaced still beats W| E{"Same endpoint survives in two or more regions?"}
    E -->|No| F["Keep the observation without a refit"]
    E -->|Yes| N["N · Four new fits with fixed nonlinear native expansion"]
    B -->|Yes| H{"Persistent route reversal against W or E after geometry checks?"}
    H -->|Yes| G
    G --> I["Map both heads at 7 px and 14 px across all four folds"]
    I --> J{"Verified heads, cutoffs, grids, reference and partitions?"}
    J -->|No| X
    J -->|Yes| K["Compare interior and seam route preference field by field"]
    K --> L{"Only the 7 px shift reverses the interior sign against W?"}
    L -->|Yes| M["Average aligned original and half-token W+E logits"]
    K --> O{"Both shifts reduce seam preference against original W+E?"}
    O -->|Yes| P["Overlap W+E cores at 112 px stride"]
    L -->|No| Q["Close averaging for this evidence"]
    O -->|No| R["Close overlap for this evidence"]
    M --> S["Private policy reserves matched comparisons"]
    P --> S
    N --> S
```

## What is eligible

The planner checks the sealed [field evidence](study-evidence.md), compact split receipts, training coordinates, current evaluator, heads, review and route identities. It reconstructs the displacement and geometry decisions from individual fields. Each mechanism has its own signed evidence. A tie cannot create a gain. An unavailable measurement cannot count as support.

| Stage | New work per fold | Matched controls | Decision condition |
|---|---|---|---|
| `grid` | `E@7`, `E@14`, `W+E@7`, `W+E@14` | W, E and W+E | The displaced branch loses part or all of the gain, or a route loss persists across the registered geometry checks |
| `average` | `W+E@average` | W and W+E | Interior W+E minus W route preference reverses sign at 7 pixels and retains its original sign at 14 pixels |
| `overlap` | `W+E@overlap` | W and W+E | Both shifts lower seam route preference against unshifted W+E |
| `capacity` | `N` | W and W+E | The displaced branch still beats W on the same triggering endpoint in at least two distinct regions |

One affected region can authorize a frozen map comparison. Each eligible comparison covers all four inner folds. The initial grid comparison contains sixteen transformed maps across four folds and consumes zero new fits. Each eligible follow-up contains four maps. The capacity comparison requires four new fits. It uses the registered [fixed nonlinear expansion](capacity-control.md) with the same width as the encoder. Gains on different endpoints in separate regions cannot be combined to qualify this fit.

## Calling the planner

1. Pass the private assessment's `diagnostics` and `native` to `proposals(search, diagnostics, *, native, probes=None, grid=None)`. The returned receipt includes `briefs`, `plans` keyed by comparison ID, `pending`, `excluded`, `tasks`, the search and source identities. The registered recipes are built in. A controller can supply resource limits under `probes[operation_digest]`. Without a measured duration or a bounded timing probe, the [policy](study-policy.md) withholds a reservation.
2. After a complete reservation, `jobs(plan)` supplies the queue's adaptive split specifications. Each frozen map names its own inner parent. For example, the T28 fold with T01 excluded uses `inner/T01/T28/E/0` for E offsets and `inner/T01/T28/W+E/0` for joint offsets. The [roles](study-roles.md) require the same split, training draw, source and head. N has no frozen parent to load.
3. After the grid comparison commits, call `grid_result(config, storage, search, diagnostics, *, native_products, products)` with the two [queue](../../../src/nomad_harness/study_queue.py) `products` mappings. Both are keyed by fold and then method. Only the queue can establish that a comparison is committed. Its product reader returns committed evaluation records. The bridge verifies their seals and reopens the actual stored predictions and archives.
4. Pass the sealed result back as `grid` in `proposals`. The planner rechecks the grid field digests and reconstructs the regional comparisons. It replaces the offset request with the supported follow-ups. The scheduler retains responsibility for deduplication, timing, reservation, retries and completion.

### Why preserve two cutoffs?

The frozen perturbation asks how the score map changes when the head and original decision threshold stay fixed. The transformed procedure also receives its own threshold calibrated exclusively on its training partition. The grid receipt stores the original-threshold measurements in `fields[fold][field].scores` and the transformed threshold, independent counts and identities in `fields[fold][field].calibrated`. The calibrated product remains available for whole-field Dice comparison.

The [grid evaluator](../../../src/nomad_harness/grid_evaluation.py) keeps one common seam band and interior. The bridge checks the original score archive and each raw plane separately. It also verifies the two encoded methods use matching token grids for every offset, that the fitted state has not changed and that each reference route keeps its original partition. The returned `follow` receipt retains the paired effects, missing strata, decisions, parent head identities and exact denominators.

## Two observed outcomes

Both recorded searches opened G after a T40 gain disappeared under displacement. With T01 excluded, W+E gained 17.909 percentage points of recovery and lost 12.500 points of Q10 against W. With T28 excluded, recovery gained 21.159 points and route preference lost 2.368 points. The [original grid records](../../../artifacts/reports/inner01/grid-evidence.json) then gave different outcomes on T32.

| Excluded region | T32 interior, original vs W | 7 px vs W | 14 px vs W | T32 seam, 7 px vs original | 14 px vs original | Eligible next comparison |
|---|---:|---:|---:|---:|---:|---|
| T01 | +38.750 | +28.750 | +28.750 | −4.167 | 0.000 | Neither |
| T28 | +35.000 | +22.500 | +28.750 | −5.556 | −1.389 | Overlap |

Values are paired changes in route preference in percentage points, with equal field weights within T32. The second shift tied the original in the T01 search. That single tie closes the overlap branch there. Neither row shows the interior sign reversal required for averaging. The reviewed development records contain no recurring surviving endpoint for N.

## Verification on 17 December 2026

The two attached replay checks passed in 206.72 seconds. The T01 check regenerated field evidence from real predictions, validated the scheduler brief and all sixteen parent bindings, verified raw field hashes against the original split archives, rejected swapped field identities and closed both follow-ups. The T28 check opened the measured grid evidence independently, verified the paired partitions and released exactly four frozen overlap jobs. Attempting to carry that result into the T01 search failed.

These checks used the original committed jobs and their measured grid records. The complete `grid_result` path still needs a prospective comparison with newly sealed offset products. A positive average or capacity release also awaits qualifying observations. No new study or model ranking came from these checks.
