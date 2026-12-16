# Phase 6 · Build the NOMAD research harness in this repository

Implement and test a working, unattended research harness for the NOMAD 1.12 human lung basal lamina study. Work directly in the research repository. Inspect its existing code, instructions, data layout and environment first. Reuse working components, preserve unrelated changes and finish the implementation in this task. Deliver runnable code, tests, configuration, operator instructions and evidence from an end-to-end fixture run.

## Read the handoff

Locate the directory containing this file and the five adjacent Markdown files. The ZIP contains specifications and reference material. The real NeXus export and pretrained weights are separate inputs. Read them in the order below. If only this prompt arrived, locate the extracted handoff or its ZIP in the workspace before proceeding.

| Read | Authority |
|---|---|
| [Phase 3](NOMAD_Phase_3.md) | One scientific objective and two complementary hypotheses |
| [Phase 1](NOMAD_Phase_1.md) | Data provenance, physical units, masks and overlap groups |
| [Phase 2](NOMAD_Phase_2.md) | Why the interventions and controls matter. Both appendices describe previous checks |
| [Phase 4](NOMAD_Phase_4.md) | Fixed benchmark, sampling, calibration, metric definitions and paired comparisons |
| [Phase 5](NOMAD_Phase_5.md) | Isolation, search, experiment families, resource accounting, confirmation, release and stopping |

This prompt governs implementation and operation. Use [the input manifest](reference/nomad_inputs.json) for the audited export. Resolve paths from a configurable project root. Check axes, dimensions, array hashes, painted counts, group membership and signed repeat offsets. Inspect the frozen [geometry reference](reference/nomad_design_checks.py) for thinning, chain order, routes and tie handling. Port or reuse its pure geometry functions. Exclude its historical pilot runner and retired focal-edit task from the execution graph. Treat all five documents as design material for the builder. Runtime search agents receive only their authorized briefs and evidence, never the complete handoff, prior results or export.

## Make this the operator experience

Provide one repo-root executable, `./nomad`, and checked-in fixture and study configurations. A single invocation must resolve paths, prepare the pinned local runtime, validate prerequisites and budgets, acquire the study lock, launch supervision, start workers and drive the complete queue through report generation. Support these commands exactly, using a thin wrapper if the repo already has a CLI.

```sh
./nomad start --profile fixture --id smoke
./nomad start --profile study --id lung01 --data-root "$NOMAD_DATA_ROOT"
./nomad status --id lung01 --json
./nomad logs --id lung01
./nomad pause --id lung01
./nomad resume --id lung01
./nomad stop --id lung01
./nomad replay --id lung01
```

- Default to a named detached tmux session scoped to the repository and study ID. The session runs a supervisor that owns the controller and workers. Keep durable logs and exit status outside tmux. Return after a real readiness check with the study ID, session name, attach command, state path and next status command. Provide a foreground mode for CI and a tested detached subprocess fallback where tmux is unavailable.
- Repeating start for the same study must reconnect or report existing state. Refuse an incompatible manifest under the same ID. Use an atomic single-controller lock plus leases with fencing tokens. A second launcher must never dispatch another copy of a running trial.
- Pause drains active work at a safe boundary and prevents new leases. Resume reconstructs work from committed state even after the session disappears. Stop shuts down only this study’s processes and records an explicit terminal reason. Bound restarts, heartbeat expiry, worker runtime and idle waits. Exit on completion, exhaustion or a documented block. Never depend on a human re-prompting the agent.
- Support `./nomad preflight --profile study --data-root "$NOMAD_DATA_ROOT"` and `./nomad plan --profile study --data-root "$NOMAD_DATA_ROOT"` as a preflight check and a dry run that lists jobs, barriers and projected resource use without fitting. Supply finite defaults in the study configuration and explicit overrides for hardware, time, storage, tokens, concurrency, weights and agent backend. Refuse a launch that cannot cover protected work. Identify each missing prerequisite and give its exact remedy.

## Implement the control loop

Separate the controller, candidate implementation, isolated fit and inference, trusted evaluation and release. Use a durable transactional ledger with immutable artifacts. Treat the scheduler as a deterministic function of the locked policy, ordered receipts and recorded budgets.

```text
recover committed state and reconcile stale leases
while the study has unfinished work
    ingest results in stable logical order at comparison barriers
    validate artifacts and account for actual resource use
    commit complete paired evidence and derive every eligible action
    discard duplicate, invalid, exhausted and unaffordable actions
    reserve matched arms and issue the highest-priority ready work
    if only active work remains, wait for an event or lease deadline
    if no work can advance, record the exact reason and close that branch
    lock terminal searches and release outer jobs only at the global barrier
publish the verified report, persist final state and shut down
```

Implement all eight Phase 5 families D, B, S, G, N, M, T and V, their prerequisites, controlled variants and decision tests. Ship runnable built-in operators for the defined interventions so the loop can complete offline. Also implement the four agent calls in Phase 5 §3 and a working configurable adapter for a repository coding agent. The launcher starts it automatically when configured. Give it only a scoped worktree, the authorized change, parent, fixtures, evidence and budget. Test submitted changes in isolation. A patch cannot change evaluation, data roles, policy or its own acceptance criteria. An unavailable required backend must produce a visible block. Record whether each action used a built-in or an agent revision.

Persist seeds, code and environment digests, fitted state, thresholds, native maps, masks, actual costs, evidence, patch revisions and decisions. Commit output references and successor jobs atomically. Replay must reconstruct decisions from stored receipts without re-calling an agent or refitting. Persist agent outputs and timing observations for replay. Fix sort order and random seeds, log numerical tolerances and distinguish invalid computations from valid negative findings.

## Protect the experiment

1. Isolate five outer searches. Each has four development regions. Hold out each in turn and fit on the remaining three. Freeze the choice in every search or record a block before any outer scoring. Keep outer results sealed until release. No cross-search memory or cache of fitted state. Key any shared frozen feature cache as specified in Phase 5 §3.
2. Verify the fixed accounting of 80 inner and 20 outer benchmark fits. Track adaptive fits, map-only trials, confirmations and outer refits separately. The ceiling of 265 successful logical fits is a budget bound. Charge every attempt. Stop when no admissible question remains.
3. Calibrate cutoffs on training fields only. Use an exact grouped sweep over tied scores with cumulative counts. Test the sweep against brute force on a tiny tied example. Select by equal-region mean whole-field Dice. Report precision, recall and paired changes by field and region. Keep fixed-area recovery, route choice, profile error, repeat stability and review retrieval as explanatory evidence. A ranking-only change must leave the binary mask and Dice unchanged.
4. Use the actual per-field NeXus calibration and the declared clean inputs. Keep marked counterparts outside inference. Pre-stage pinned encoder weights and verify their digest. A missing encoder, data mismatch or unavailable isolation mechanism must remain visible. Preserve valid independent work and label any incomplete comparison. Never silently substitute fixture outputs or another model.
5. Export the Phase 5 §10 deliverables, including a human-readable report, machine-readable results, traceable worklists, evidence for rejected explanations and the closure reason. Show fixed benchmark results separately from results of adaptive selection. Keep anatomical claims within the available references.

## Prove it works before handing it back

During this implementation task, launch and finish the generated-fixture profile yourself. Exercise the actual supervisor, workers, evaluator, decision loop and reporting path. Use a tiny deterministic encoder substitute only in clearly marked fixtures. Run the Phase 5 §9 acceptance cases plus the following integration checks.

- Start twice, detach, interrupt a worker, kill the controller in a disposable run, resume and verify one committed result per logical job. Confirm a late result cannot overwrite it.
- Drive two fixture histories through different eligible follow-ups. Demonstrate at least one actual fit, a changed candidate, a matched control and a useful negative result. Repeat with different worker completion orders and compare the ordered decision traces.
- Test access denial, a corrupt artifact, missing inputs, a blocked fold and budget exhaustion. Verify no outer evidence is exposed early. Show that replay reproduces decisions and that terminal studies leave no live workers.
- When the export is present, verify its inventory with read-only preflight. Leave real-data training and the adaptive study for the operator’s study launch. The deliverable here is the harness.

Finish with the exact launch command for this repository, test outcomes, paths to the fixture ledger and report, observed recovery and replay results, resource settings and any unverified dependency. State which launcher was actually tested. Do not claim a completed study or fabricate results.
