# From a native diagnostic to an authorized comparison

[Phase 5 §§5–7](../../NOMAD_Phase_5.md) · [Implementation boundary](../../NOMAD_Phase_6_Prompt.md) · [Planner](../../../src/nomad_harness/study_native_plan.py) · [Replay tests](../../../tests/test_study_native_plan.py)

The controller works with one private search at a time. A released
diagnostic supplies the conditions for investigating brightness (B) or
directional support (D). The planner turns recurring observations into
complete matched comparisons. The policy owns timing, capacity and
reservation. No code in the planner leases a worker or opens an outer
field.

## What the T01-excluded search showed

In the [calibrated losses](../../../artifacts/reports/inner01/losses-evidence.json),
W improved Dice over L by 2.95 percentage points in T32 and 8.71 in T40.
Recall fell by 68.17 and 27.54 points respectively. At equal area, the
measured rank fraction among the persistent low-contrast losses was
100% in both regions. This recurring condition supported the B comparison.
The loss of route preference in T32 alone supported a frozen diagnostic.
The confirmed zero faint-site reach in T28 also remained a separate
one-region observation. Neither finding could supply a second region to
the other.

The [archived accepted implementation and frozen probe](../../../artifacts/reports/inner01/operator-evidence.json)
recorded the following differences between local and global scaling.
Each entry is a percentage-point change averaged over four development
regions, with equal field weights inside each region.

| Local minus global | Whole-field Dice | Recall | Faint-site reach F | Recovery R | Route preference P |
|---|---:|---:|---:|---:|---:|
| Original input | +0.43 | −0.96 | +2.02 | +1.24 | −1.13 |
| Frozen models on half contrast | −0.15 | +0.03 | +5.13 | +0.92 | −5.42 |

The F advantage grew by 3.11 points after the contrast change. T24 and
T32 showed both native benefit and improved retention. T40 gained native
reach without better retention. T28 showed no faint-site advantage.
The measured R advantage fell by 0.32 points. These results describe an
image perturbation. They do not identify disease or establish a new
five-region score. This replay fit no models.

## How a comparison opens

```mermaid
flowchart TD
    A["One released inner search, four benchmarks and four folds"] --> B["Verify evaluator and native receipt hashes, partitions, coordinates and scores"]
    B --> C["Replay the native decision by parent, contrast and cause"]
    C --> X["Repair or missing check → record the blocker"]
    C --> F["One affected region → frozen probe only"]
    C --> Q["Repeated condition for the same parent and contrast"]
    Q --> H["B · W or W+E has a ranking or verified zero-reach trigger"]
    Q --> D["D · W or W+E has a displacement or persistent route trigger"]
    H --> I{"Implementation backend"}
    I -->|builtin| J["Trusted local and global extra channels"]
    I -->|codex| K["Issue aliased feature brief with scoped evidence"]
    K --> L["Verify independent contract, revision and eight accepted source grants"]
    L -->|unavailable| P["Keep task pending"]
    L -->|verified| J
    J --> M["Eight new fits, existing parent and W controls"]
    M --> N["After native release, require paired half-contrast inference"]
    D --> R["Four fits removing only the 500 nm moments"]
    R --> S{"Matched assessment confirms P rose and 2% R fell in the same regions?"}
    S -->|fewer than two| T["Retain measured trade-off or missing evidence"]
    S -->|at least two| V["Eight fits with along-course and transverse support"]
    V --> W["Compare high-bend preference and whole-field overlap with controls"]
    M --> Z["Policy checks complete comparison, timing and protected work"]
    R --> Z
    V --> Z
```

Every fit comparison includes its unchanged parent and W as receipt
references. A W parent occupies one control slot. For W+E each fit keeps
the encoder and uses the same native change as W. The directional removal
is a diagnostic step. Oriented pooling replaces the original outer
moments in the registered parent. It does not stack an additional change
on the ablated model.

## Supervisor interface

1. Pass the sealed `study_evidence.diagnose` result and its exact
   `study_products.compact` mapping to
   `proposals(search, diagnostics, native=native, backend=backend)`.
   Save the sealed result in that private search. Its `excluded` and
   `pending` records retain findings, prerequisites and evidence identities.
   Comparison IDs include the private search and the trigger digest.
2. For a pending B implementation, take `tasks[id]` and call
   `assignment(task, scope, splits)` with private aliases supplied by the
   controller. The alias map runs from opaque alias to actual fold.
   Keep the returned binding private. Publish only its aliased `evidence`
   under the brief's evidence ID. Give the implementation session its
   scoped brief and controller-approved reservation. Only
   `candidate.py` can change. The global channel and support module are
   fixed. The independent builder checks this revision before acceptance.
3. After acceptance, call `accepted_source(task, store, binding)` and pass
   the result as `accepted[id]` when rebuilding proposals. Every source
   must resolve through `ResearchStore.fit_source`. A task binds its own
   revision, split aliases, validated files and backend. The prior T01
   approval cannot satisfy a fresh task. The Codex path stays pending
   until verified. D uses the existing trusted numeric procedures. The
   current external feature contract covers only brightness.
4. Send `briefs` to `study_policy.schedule` with the actual history and
   allocation. Optional `probes` map operation digests to measured or
   approved resource bounds. Without a bound or a timing the policy
   reports `missing_probe_bound`. A timing reservation permits only its
   timing job. A complete comparison reservation identifies the plan via
   `plans[reservation['action']]`. Match its brief digest before admission.
5. Use `jobs(plan)` for the new adaptive fits. The plan keeps
   `procedures`, `builds`, `revisions` and `operations` by arm.
   `control_jobs[method][fold]` and `control_receipts[method][fold]`
   reconnect the exact benchmark outputs. The `reference` digest covers
   the parent procedure, all four job IDs and their receipts. Each
   operation digest matches the prospective product's `source_digest`
   over the method, procedure and numeric build. Reused controls incur
   no new fit. Resolve `candidate(plan, arm, fold, store)` immediately
   before `study_dispatch.request`. Evaluation receives only the sealed
   numeric products.
6. For a completed removal, pass `removals[id]` containing the complete
   `assessment` and its matching `native` compact receipts. The assessment
   plan's `authorization` is the initial removal plan's `trigger`.
   `native_triggers.removal` checks the original parent maps, coordinates
   and per-region trade-off. A one-region finding cannot open an
   orientation fit. The next proposal retains the assessed decision
   under `removals[id]`.

## Reproducing the check

Run `.\interplane.cmd submit test -q --tb=short tests/test_study_native_plan.py`
in the attached study workspace. The check uses the original inner01
maps, marked fields, frozen token cache and accepted revision database.
It verifies B eligibility and the matched parent, alias isolation, the
resource policy and historical accepted files. The policy replay uses
the archived operator's measured high-water resource envelope only as
a timing limit. A live operation still needs its own measurements.

This search supplied no recurring D trigger. A successful removal and
orientation sequence needs a genuine qualifying assessment. The planner
records the required frozen contrast test for the evaluator and leaves
hypothesis closure and final candidate selection to the controller.
