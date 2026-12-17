# What happens when the controller loses a worker?

[Research map](README.md) · [Numeric roles](study-roles.md) · [Matched assessment](study-assessment.md) · [Admission policy](study-policy.md) · [Replay checks](../../../tests/test_study_roles.py)

The controller owns the SQLite writer. An attempt receives its own random token. A returned answer can advance a job only while its token, attempt, comparison, role and input field still match the lease. A process exit alone supplies no evidence about a model.

```mermaid
flowchart TD
    A["Exclusive owner opens study"] --> B{"Uncommitted lease?"}
    B -->|Yes| C{"PID, birth time and exact worker command agree?"}
    C -->|Yes| D["Stop only that process tree"]
    C -->|Already gone| E["Retain the last recorded usage"]
    C -->|PID reused| E
    C -->|Same process, unexpected command| AA["Report the conflict without terminating it"]
    D --> E
    E --> F["Charge failed attempt and invalidate lease"]
    F --> G{"Attempts remain?"}
    G -->|No| H["Record incomplete comparison"]
    G -->|Yes| I["Requeue identical authorized inputs"]
    B -->|No| J["Read committed state"]
    I --> J
    J --> K["Commit lease and fresh token"]
    K --> L["Bind host to process group and record PID plus birth time"]
    L --> M["Release request through pipe"]
    M --> N{"Role?"}
    N -->|Fit, calibrate or infer| O["One isolated numeric process and single-use input grant"]
    N -->|Evaluate or observe| P["Trusted evaluator without candidate code"]
    O --> Q["Check heartbeat, remaining resources and deadline"]
    P --> Q
    Q -->|Stop or expiry| D
    Q -->|Returned| R{"Verified response still owns lease?"}
    R -->|No| S["Refuse late delivery"]
    R -->|Yes| T["Commit cost, result and new work together"]
    T --> U{"Every benchmark and development split?"}
    U -->|Pending| J
    U -->|Complete| V["Queue per-field observations"]
    V --> W["Bind matched logits, review lists and controls"]
    W --> X["One private assessment"]
```

## Isolation and resources

[The host](../../../src/nomad_harness/study_executor.py) receives a sealed request. It cannot advance the queue. On Windows [the supervisor](../../../src/nomad_harness/study_process.py) attaches the Python redirector and host to a job before releasing the request. The job counts CPU time across descendants and kills its members when its final handle closes. The separate AppContainer job checks its token, denies additional processes and applies a memory limit. The candidate imports no controller logic.

[Runtime provisioning](../../../src/nomad_harness/study_runtime.py) prepares a finite set of different Windows identities. Only Python and the pinned numeric dependencies are shared read-only. Every process receives an individual copy of its authorized inputs and a new output directory. A retained empty slot prevents a second invocation with the same grant. The supervisor retires the profiles and runtime when the batch closes. The recovery path checks the runtime key and owning study before removing an interrupted batch.

A frozen map can reuse a development fit only with the identical search, fold, offset, head, build and implementation revision. Calibration records both the new phase and the original fit receipt. Confirmation and outer evaluation remain separate scopes.

## Observed on 17 December 2026

The attached Windows checks used the genuine T01-excluded split with T28 as validation. One abandoned fit lease had no worker yet. The next controller rejected its heartbeat, issued another token, trained W+E and reproduced the archived score array and mask exactly. Reopening after the fit resumed at inference. The evaluator committed a single product and rejected a duplicate. The full test took 105.43 seconds.

| Committed role | Wall seconds | CPU seconds | Stored byte increase |
|---|---:|---:|---:|
| W+E fit | 71.42 | 48.83 | 83,896,804 |
| T28 inference and displaced control | 16.82 | 14.53 | 37,749,120 |
| Independent evaluation | 5.70 | 4.70 | 14,816,290 |

These storage figures precede inclusion of the staging directory in resource accounting. They describe this check only. They are excluded from study reservations.

A separate W fit, 50 nm recalibration and inference took 107.89 seconds. The earlier three-process check took 168.26 seconds. The 35.88% reduction is a comparison of two elapsed times under varying machine load. Both reproduced the training cutoff and every score. The change to the computation is limited to sharing read-only dependency files and preserving training lineage across phases.

The [matched assessment](study-assessment.md) also passed on the four original methods for T28. The complete four-fold assessment, an interrupted live host, and the global release barrier still require their own evidence.
