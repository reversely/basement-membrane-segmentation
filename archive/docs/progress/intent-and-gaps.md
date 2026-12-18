# Intent, source evidence and implementation gaps

The [INTERPLANE document of record](../INTERPLANE.md) governs current
scientific work. The [evidence map](maps/interplane.md) connects it to the
measured results and remaining tests. This source guide preserves the
earlier decisions that shaped the segmentation loop.

The complete [supplied conversation](../agent_log.md) is committed unchanged,
including embedded images. SHA-256 of the supplied bytes:
`7168cfe51b5a29b06ea4e124debb397984abeddd863557ce1ce5fdf997702821`.
This document is a source guide and implementation interpretation, not a substitute
for the conversation. User statements and assistant responses are distinguished
below; a response is evidence of what was proposed, not automatically approval.

## Source passages

Line numbers refer to the unchanged `agent_log.md`.

| Location | User direction and surrounding context |
|---|---|
| 4187–4302 | The user objects to agent-facing documentation losing its structure and becoming “a set of dysfunctional hardcoded instructions” (4206), then requires restarting from the conversation and maintaining a high standard. The following assistant analysis discusses reasoning, competing explanations and accumulated understanding. |
| 4536–4637 | The user asks what the framework means for guidance, then corrects the division of labor (4601) and rejects repeatedly handing open scientific judgment to a long-running agent (4622). The assistant's response distinguishes designing the research from executing it. |
| 4799–4867 | The user challenges whether the setup is a real harness (4799). The assistant acknowledges that a fixed batch lacks an implementation environment, independent evaluation, scientific memory and productive follow-ups. The user then requests rewriting Phase 5 around the actual architecture and decision logic for this investigation (4867). |
| 5052–5085 | The user reasserts a common validation metric across complementary improvements (5052), then requires coherent, readable guidance (5074). The subsequent revision describes one segmentation objective with shared scores and explanatory measurements. |
| 5092–5108 | The user asks for the complete handoff and a self-launching harness, giving tmux and deterministic loops as examples (5092). The assistant describes the resulting Phase 6 prompt. Read that prompt itself for the delivered contract. |

The final [Phase 3](../NOMAD_Phase_3.md), [Phase 5](../NOMAD_Phase_5.md)
and [Phase 6](../NOMAD_Phase_6_Prompt.md) make the resulting design concrete.
Phase 5 §3 separates the controller, implementation agent, build worker, fit,
inference and evaluator. Sections 5.3–5.4 bind successive interventions to actual
accepted parent implementations. Phase 6's control-loop section explicitly
requires runnable built-in operators **and** a working configurable coding-agent
adapter, recording which produced each action.

## Architectural interpretation

The research design supplies scientific purpose, admissible interventions,
controls and interpretation. The controller applies that policy reproducibly to
accumulating evidence. The implementation agent writes and repairs real candidate
code within authorized scope. Independent workers and evaluation establish what
that candidate actually did. Findings, failures, unresolved explanations and
costs survive into the next admissible investigation and into replay.

Determinism concerns scheduling, validation, accounting and reproducibility;
the experiment sequence depends on observed evidence and accepted candidates.
Built-in operators provide the specified offline execution capability. The
coding-agent adapter provides the separately required implementation capability.
Both use the same controlled experiment and validation path.

Portability is an engineering consequence of these responsibilities: process
launch, paths and isolation can have host-specific adapters while preserving the
scientific and agent interfaces. Capability checks establish which path works on
a host and expose unmet dependencies. The current macOS prototype demonstrates
only the behavior actually tested there. This is an implementation interpretation
of the architecture, not a claim that the source log specified a Windows backend.

## Requirements and current gaps

| Requirement | Consequence for implementation | Current gap |
|---|---|---|
| One segmentation objective; complementary robustness and morphological usefulness | Lead every segmentation comparison with Dice, precision and recall; preserve explanatory measurements | Real baseline and several explanatory measurements work; repeat scoring and review retrieval remain incomplete |
| Investigate causes of errors, rather than stop after predetermined fits | Accepted evidence must generate an authorized next experiment with an actual changed candidate and matched control | Development probes run on measured regions. Automatic implementation and closure remain open |
| A real agent implementation environment | Scoped source workspace, parent revision, allowed edits, independent build/contract checks and a configurable coding backend | Scoped API and independent build checks exist; four real backend attempts blocked, with no accepted candidate |
| Resolve scientific judgment in the protocol, retain implementation freedom | Bind the question, controls, endpoints and interpretation before an agent writes code | Eight-family policy and agent interface remain incomplete |
| Independent evaluation and protected data roles | Candidate processes cannot read validation drawings, other searches or evaluator state | Trusted fixed benchmark is not a secure adaptive study |
| Persistent scientific findings | Retain supported, contradicted, mixed and unresolved explanations, evidence and successor decisions | Existing ledger mostly records jobs and selections |
| Meaningful negative results | A failed prediction can inform a next question; invalid computation requires repair | Needs acceptance tests beyond fit success |
| Additional compute must be productive | Reserve complete comparisons and closure work; charge attempts; stop for a recorded scientific or resource reason | Fit caps exist; full accounting and prioritization are missing |
| Professional, usable output | Connect an agent, its experiment, image errors, scores and next action in the GUI | GUI shows workers, image scores and blocked implementation attempts; agent-to-fit/result links remain incomplete |
| Annotation limitations are bounded caveats | Continue authorized, supported work without turning caveats into the deliverable | Do not replace implementation with another scope essay |

The L/W/E/W+E comparison is the opening benchmark. It does not satisfy the request
for the research harness. Faintness, route preference and review retrieval are
supporting measurements, not substitutes for the shared segmentation objective.
The retired focal-edit experiment stays retired. Extra method families, serial
SEM studies or disease endpoints are not silently introduced from superseded
proposals in the conversation.

The user's current session separately authorizes monitored real-data execution.
The earlier instruction to leave execution to the later repository agent belongs
to the specification-writing conversation; it does not cancel that authorization.
