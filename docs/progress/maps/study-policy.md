# Which comparison can run next?

[Research map](README.md) · [Phase 5 §§6–7](../../NOMAD_Phase_5.md) · [Controller policy](../../../src/nomad_harness/study_policy.py) · [Replay checks](../../../tests/test_study_policy.py) · [Finalist decision](finalist.md)

**Each call makes one private scheduling decision.** The controller supplies authorized briefs, signed observations, recorded usage and open reservations for one search. The policy returns at most one reservation for a complete comparison or one bounded timing measurement. The supervisor owns the transaction, worker leases and event loop. A task cannot increase its own priority through a patch.

## Decision path

```mermaid
flowchart TD
    A["Freeze the five-search launch budget"] --> B{"Protected work fits?"}
    B -->|No| C["Block and itemize the shortfall"]
    B -->|Yes| D["Divide discretionary capacity equally"]
    D --> E["Load one private snapshot"]
    E --> F["Charge each attempt and hold remaining live jobs"]
    F --> G["Validate references, controls, stages and signed triggers"]
    G --> H{"Already answered, retired, contradicted or duplicated?"}
    H -->|Yes| I["Keep the reason and skip"]
    H -->|No| J{"Costs measured for every operation?"}
    J -->|No| K["Request one bounded field if the known minimum fits"]
    J -->|Yes| L["Price all missing arms, controls and splits"]
    L --> M{"Every resource fits?"}
    M -->|No| N["Keep the complete shortfall"]
    M -->|Yes| O["Mandatory checks first"]
    K --> O
    O --> P["More separated hypothesis pairs, more affected regions, less worker time, stable ID"]
    P --> Q{"Ready work and a free slot?"}
    Q -->|Yes| R["Propose a single reservation"]
    R --> S["Supervisor commits and dispatches"]
    S --> T["Account for failures, retries and measured work"]
    T --> U{"Complete matched comparison?"}
    U -->|Yes| V["Evaluator publishes one finding and updates hypotheses"]
    U -->|No| E
    V --> E
    Q -->|Active jobs or evaluation| W["Wait for supervisor event"]
    W --> E
    Q -->|No admissible work| X["Record closure reason and hand off to selection"]
```

## Budget before adaptive work

Call `allocate(config, protected)` once with the frozen [study configuration](../../../config/study.json). Each of the four keys in `protected` holds **one all-inclusive logical fit estimate** for that phase. Cover extraction, calibration, inference, scoring, persistence and the phase's share of required verification and publication. The controller supplies these measured planning envelopes. A missing measurement must be resolved before extrapolating.

| Phase key | Per search | Study | Purpose |
|---|---:|---:|---|
| `inner` | 16 | 80 | Four benchmarks in four development splits |
| `confirmation` | 8 | 40 | At most one second draw with W and the challenger |
| `outer` | 4 | 20 | Four benchmark refits |
| `locked` | 1 | 5 | Selected procedure when a benchmark fit cannot be reused |
| Adaptive allowance | 24 | 120 | Additional logical fits |

The standard ceiling is **265 successful fits**. A search may also use **12 map-only experiments**. A new scoring pass counts once across its arms and folds. Reading existing summaries is free. An inference pass that belongs to a fit is included in that comparison. An unsuccessful fit still consumes measured resources.

Every cost vector has exactly `wall_seconds`, `cpu_seconds`, `accelerator_seconds`, `storage_bytes` and `agent_tokens`. Counts are integers. Durations are finite and nonnegative. The policy converts hours to seconds and decimal GB to bytes. It subtracts the protected envelopes first, then divides the remainder equally. Indivisible units round down. A lower fit ceiling shrinks every private allowance equally. A protected success releases its forecast only inside its own search and charges its actual cost. Preserve unused closure capacity until the supervisor has finalized the search. A search never imports a neighbor's activity or unused allowance.

The allocation includes `config` (digest), `groups`, `limits`, `protected`, `fixed_fits`, `reserved` by phase, `total`, `shortfall`, `share`, `attempts` per job, `concurrency`, `timeout` and a content `digest`. Resource limits and totals include `fits`. A private share also includes `map_only`.

## Private contract

Call `schedule(search, allocation, briefs, *, attempts=(), reservations=(), completed=(), timings=())`. Use JSON lists of records. Each record carries the same `search` exclusion ID. Keep the controller's real split names and references private. The implementation agent receives only its existing scoped [ResearchStore](../../../src/nomad_harness/research.py) contract.

### Registered briefs

| Keys | Controller input |
|---|---|
| `id`, `search`, `family`, `parent` | Stable action ID, one excluded group, a Phase 5 family letter and the declared parent |
| `reference`, `evidence`, `inputs` | Pinned parent and trigger SHA-256 identities plus a nonempty map from scientific input names to digests. Bind data, coordinates, seeds, calibration and evaluation versions, source, recipe and every other input that changes the comparison. Verify availability and access before scheduling. |
| `primary`, `mechanism_check`, `predictions`, `compatible` | Use `whole_field_dice`, the declared mechanism endpoint, a map from hypothesis ID to categorical prediction, and the list of still-compatible hypothesis IDs. Each pair of compatible IDs predicting different categories contributes one unit. |
| `support` | List of controller proofs with `parent`, `family`, ordered `comparison`, signed `cause` and qualifying `regions`. Use the [native trigger](native-triggers.md) proof directly for composite conditions. Count unique regions separately by comparison and cause. One region permits frozen work. Training needs recurrence. |
| `mandatory`, `prerequisites`, `first_stage` | Boolean measurement flag, map from check ID to `passed`, `pending` or `contradicted`, and an optional first loss stage. Tracing requires `tracing`. Review ordering requires `suppression`, `budget` or `assignment`. A search-stage loss cannot authorize a ranking change. |
| `changes`, `singles` | At most two distinct family IDs. For a combined intervention, map both IDs to their single-change arms. Include the immediate parent. Reserve every missing single together with the candidate. Discarded diagnostic probes stay out of the deployed change list. |
| `splits`, `arms`, `comparisons` | All four development groups, a map from arm ID to binding and a list of ordered arm pairs. Every arm participates. A `fit` or `map` binding has `kind`, a source-and-protocol `operation` digest and optional positive `units` per fold. Default is one complete measured operation per fold. A `reuse` binding supplies `receipts` by fold instead. All-reuse work is a summary read. |
| `probes` | Optional map from operation digest to the enforceable cost bound of one field. Its wall limit must be positive and within the worker timeout. |

Use `signed_support(search, parent, family, comparison, cause, effects)` when a directional mechanism depends on a signed outcome. Supply one oriented difference or null per region. Positive favors the prediction. The returned proof also contains `effects` and `signs`, preserving supporting, opposing, tied and unavailable regions. Recurring support requires two positive regions and no contradiction. Hypothesis retirement removes the ID from `compatible` while retaining the approved predictions and the supporting historical receipt.

For existing implementation briefs, `implementation(binding, brief, trigger, *, mechanism_check, inputs, operations, probes=None)` checks the approved public brief digest, parent files, write scope, split aliases, trigger parent and complete matched arms. Pass the controller binding, the [registered implementation](../../../src/nomad_harness/operator_build.py), the authorized training item and a map from arm to operation digest. The result is a private policy brief. The public lease remains separate.

### Timings, attempts and retirements

* A timing has `search`, `operation`, `receipt` (source digest), `cost` per measured unit and `worker_seconds`. Forecast each resource and worker time by the largest recorded value for that operation times the registered units. Include all required overhead. The policy never substitutes fit duration for an unmeasured operation.
* An unknown operation first requests a single field under its recorded `probes` bound. The scheduler checks known costs and logical capacity before offering that probe. Its output is a timing observation. Record the attempt, publish the timing with its precise operation ID, and reschedule. A missing bound or completed probe awaiting timing has an explicit state.
* Pass every outstanding reservation unchanged in `reservations`. For each completed job use `finish(reservation, job, *, outcome, cost, receipt)`. Its charge includes `search`, scientific `key`, logical `job`, `kind`, one-based `attempt`, `reservation` digest, `outcome`, actual `cost` and `receipt` digest. Outcomes are `committed` or `failed`. Protected work uses the same charge shape with the appropriate phase key as `kind` and its controller reservation identity.
* A retry retains the same key and job. Append the failed charge and retain successful receipts. Only unfinished jobs need a new reservation after the prior lease is closed. Never renumber attempts or count a failed attempt as a successful fit. The configured attempt limit ends the technical branch. A repaired scientific revision must use changed source identities.
* `completed` contains one current disposition per scientific key with `search`, `key`, `outcome`, `receipt` and `reason`. Evaluator `accepted` and `rejected` findings additionally require `jobs` mapping every logical job to its committed receipt, including reused controls. A valid negative finding closes that exact question. A failed worker provides no scientific finding. A controller `retired` or `invalidated` disposition closes a superseded question or invalid receipt. Retain the original audit events and invalidate dependent evidence in the supervisor.

## Returned record and integration

The result contains `search`, `state`, `reason`, allocation digest `allocation`, order-independent input digests `snapshot`, `protected_shortfall`, `account`, `actions`, `ranked`, `reservation` and `digest`. The account reports `spent`, `held`, `available`, `protected_remaining`, `protected_released`, `protected_committed`, successful adaptive `fits`, `map_only`, `attempts`, `active` comparison keys and `overrun`.

Action entries explain invalidity, duplicate ownership, pending checks, exhausted jobs, terminal receipts or shortfalls. Ranked entries keep `id`, scientific `key`, `brief` digest, `mandatory`, `separated` hypothesis pairs, `affected` regions, `waiting`, `state`, `kind`, `cost` and the auditable `priority` sort tuple. Ranking uses mandatory checks, more separated pairs, more affected regions, lower recorded worker time and stable action ID, in that order.

Only `reserve` returns a reservation. It has `search`, `action`, `brief`, `key`, `kind` (comparison or timing), `tasks`, `existing` receipts, total `cost` including `fits` and `map_only`, `worker_seconds` and `digest`. Tasks carry `kind`, `attempt`, `estimate` and `worker_seconds`. Measured tasks also carry `arm`, `fold`, `operation`, `units` and `timings` receipt IDs. A timing task identifies its `field` and `fold`. A pure read uses `summary`. A `wait` decision needs an event. A `blocked` decision reports a protected or private shortfall. A `closed` decision records exhaustion, missing evidence, an unresolved dependency, budget limitation or a frozen selection.

Commit the snapshot, reservation and successor leases atomically. Reconcile leases and verify artifacts before the next call. Use `replay(record, allocation, briefs, **history)` with the original inputs to reconstruct the decision. The supervisor still controls live resource enforcement, the global concurrency limit, private storage, corrections, publication and the five-search release barrier. Once a search locks W directly, seal it in the supervisor even when it needed no confirmation job.

## Evidence from the attached workspace

On 17 December 2026 the first focused submission passed five checks. The final `.\interplane.cmd submit test -q --tb=short tests/test_study_policy.py` passed six in 2.44 seconds. They used the [recorded T01 implementation and probe](../../../artifacts/reports/inner01/operator-evidence.json). The measured faint-reach response supported the prediction in T24, T32 and T40 with a T28 tie. Retention under half contrast supported it in T24 and T32, contradicted it in T40 and tied in T28. Retention therefore remained mixed.

The checks used the observed operator cost envelope to exercise protected accounting. A full-study forecast still requires phase-specific measurements. Leaving one fewer fit per search than the pair needed tested refusal. Withholding measured inference records tested retry behavior. These were policy checks on saved receipts. No study, model fit or new trial ran.
