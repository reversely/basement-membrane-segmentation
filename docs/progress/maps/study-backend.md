# Private brightness implementation turns

The [native planner](study-native-plan.md) decides when repeated evidence
supports the brightness comparison in [Phase 5](../../NOMAD_Phase_5.md).
The [controller contract](../../NOMAD_Phase_6_Prompt.md) assigns separate
responsibilities for implementation, validation, scheduling and evaluation.
This adapter handles only the implementation and its source grants.

## What ran on Windows

On 17 December 2026 the T01-excluded development records showed a rank
fraction of 1.0 for the W versus L recall loss in T32 and T40. The check
replayed that authorization with the registered built-in B-local operator
and its fixed B-global control. The validator read T26 at
3.37704955200024 nm per pixel, verified the clean array and both axes, and
used asymmetric, rotated, constant and border crops from that image.
The original W, candidate, control and submitted pytest checks all passed
in separate network-denied containers. The first measured validation turn
took 112.95 wall seconds and 49.00 CPU seconds. It recorded 92,157,157
peak bytes in the implementation area and zero model tokens. The final
attached run `d8b8a` passed both tests in 85.21 seconds. Its validation
turn used 69.22 wall seconds, 32.22 CPU seconds and 92,157,156 peak bytes.
These measured costs describe individual development checks.

The test exercised one submission and eight source grants across T24,
T28, T32 and T40. The study queue received no fit request. These checks
establish numeric agreement with the registered operator on the measured
crops. Dice, relative improvement, robustness and the half-contrast effect
remain unmeasured by this test.

**The installed Codex CLI 0.178.0 is blocked for private implementation.**
The offline capability check found model-visible tools including
`functions.exec`, `functions.request_user_input_async` and
`collaboration.spawn_agent` even with explicit feature restrictions.
The CLI also reported `unified_exec` enabled. The model-visible declarations
independently disqualify the channel. The Windows single-process token
and transport were checked with the installed binary's version command.
No authenticated model turn ran. Live source generation, usage reporting
and cancellation remain unverified. A configured Codex backend requires
a native Windows CLI with file authentication, explicit empty model-tool
declarations and verified disabled features. An unavailable backend
returns a blocker and cannot switch to the built-in operator.

## How a grant is created

```mermaid
flowchart TD
    A["One sealed recurrent B task from a private search"] --> B["Check the parent, two arms, four splits and full reservation"]
    B --> C["Create private split aliases and one scoped research lease"]
    C --> D{"Configured implementation"}
    D -->|builtin| E["Read registered B-local source and tests"]
    D -->|codex| F["Check native CLI flags and model-visible tool declarations offline"]
    F -->|unverified or tools present| Z["Record blocker and usage"]
    F -->|tool-free| G["One constrained JSON response in a disposable Windows container"]
    G -->|blocked, incomplete or over budget| Z
    G -->|source and tests| H["Submit through the scoped session"]
    E --> H
    H --> I["Reconstruct the parent, proposed source and immutable global control"]
    I --> J["Validate numeric outputs and tests on authorized image crops"]
    J -->|failed| Z
    J -->|verified| K["Bind one source revision to eight private grants"]
    K --> L["Return accepted source identity to the planner"]
    L --> M["The scheduler independently checks timing and reserves paired training"]
    M --> N["Resolve just the source required by the leased operation"]
    N --> O["Independent evaluation receives predictions without candidate code"]
```

The agent receives the aliased observation, scoped parent files,
registered control, change contract and budget. The controller keeps
the lease token, private split map, dataset, drawings and ledger.
The only writable submission paths are `candidate.py` and
`tests/test_local.py`. The proposal preserves W's nine channels and
appends the local standardized residual at 500 nm with the registered
1/255 deviation floor. The W+E procedure retains its encoder outside
this grant. The trusted numeric validator compares all outputs against
the registered recipes with absolute and relative tolerances of
0.000002. Repeated outputs must agree exactly.

## Controller interface and replay

| Entry point | Contract |
| --- | --- |
| `preflight(config)` | Returns prerequisites for the selected backend. CLI inspection needs no credential or network. |
| `turn(config, root, task, reservation=..., limits=..., on_event=...)` | Takes a sealed planner task. Returns a sealed record with `id`, `backend`, `state`, `accepted`, `reason`, `usage` and `reported_tokens`. Only an accepted result can populate the planner's `accepted[id]`. |
| `candidate(root, plan, arm, fold)` | Reopens the private assignment, verification and source grants and checks the recipe, registered revision and packaged build. |
| `for_spec(root, plan, spec)` | Checks the exact study split, phase and job specification before source resolution. A built-in job needs no source payload. |
| `for_lease(root, queue, lease)` | Checks the live lease and registered comparison. Supplies the two source files for eligible jobs, profiles, frozen B probes and selected replays. Dispatch removes the candidate from evaluator requests. |

The reservation covers eight paired logical fits plus finite
`wall_seconds`, `cpu_seconds`, `storage_bytes` and `agent_tokens`.
The implementation consumes no fit slots. The scheduler must still
authorize all eight training jobs. Optional turn limits narrow the
allowed duration, input tokens, output tokens and response size.
The CLI can report tokens only at completion. An overrun blocks acceptance
and preserves the reported count. An interrupted transport without a
usage report retains the entire token reservation as an unresolved
liability with `reported_tokens` set to null.

The private store lives under `implementation/research.sqlite` in the
study directory. Each task has a directory named by the digest of its
identifier. It retains the sealed assignment, validation, accepted
source artifacts and terminal result. Repeating the same call verifies
the retained grants and returns the recorded decision. Changed budgets,
changed tasks and interrupted turns without a terminal receipt cannot
launch another model request. Confirmation reuses the corresponding
development source. Outer retraining can use the selected source only
when all four original grants agree. The queue still owns the five-search
lock barrier. Protected replay and outer dispatch have not been exercised
by this development-only check.

Run the focused checks from the attached project session with
`.\interplane.cmd submit test -q --tb=short tests/test_study_backend.py`.
