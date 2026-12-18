# Repository working guidance

Start with [INTERPLANE](docs/INTERPLANE.md), the scientific document of record,
and its [evidence map](docs/progress/maps/interplane.md). Preserve the stated
research question. Separate recognition from native boundary estimation.
Use only context for correspondence and freeze predictions before inspecting
the target. Keep the original segmentation, geometric prediction and any
image-supported refinement distinct. Earlier studies provide baseline
evidence and operating constraints.

The deliverable is an unattended research system for one basement-membrane
segmentation objective, with robustness and morphological usefulness informing
controlled investigations. The scientific design establishes questions, controls
and interpretation; runtime agents implement candidates within that design;
the harness independently evaluates them and uses valid evidence to direct
successive experiments while retaining findings and accounting for resources.

Read [the original conversation](docs/agent_log.md) for the user's directions and
corrections, and [Phase 6](docs/NOMAD_Phase_6_Prompt.md) with its referenced phases
for the implementation contract. [Intent and gaps](docs/progress/intent-and-gaps.md)
provides source locations and a labeled interpretation. Assistant replies in the
conversation are proposals or explanations; the user's subsequent corrections
matter. Handover summaries describe current work and remain subordinate to these
sources and the user's current instructions.

[The handover](docs/handoff/README.md) links verified state, remaining work and
operating commands. Implementation choices, including platform adapters, serve
the same research behavior and acceptance criteria. Phase 6 requires both
runnable built-in operators and a configurable coding-agent adapter; scheduling,
candidate implementation and independent evaluation have distinct responsibilities.
Keep that handover current, distinguishing tested behavior from remaining work.

Keep the original Phase 1–6 handoff and reference files byte-for-byte intact.
Run `python3 scripts/check_docs.py` before committing. Commit and push coherent,
verified changes regularly to the existing private repository. Preserve unrelated
user changes. Use Conventional Commits for commit subjects, with the format
`type: summary` or `type(scope): summary`. Keep subjects short and describe the
change.

Persistent user preferences:

- Inspect every named reference before designing or closing related work. Record
  observed behavior separately from inference.
- Preserve every distinct feedback item as a requirement or tracked gap; recheck
  earlier feedback when revising the same workflow.
- For referenced UI products, inspect live behavior and alternate states and
  compare the implementation in a browser. Use REA where it provides runtime
  evidence. Diagnose access failures and retry a supported alternative.
- Reuse a small number of browser tabs; close only task-owned tabs and temporary
  profiles. Never close unrelated user tabs.
- Use concise, action-oriented UI copy and familiar controls.

CURRENT, NEXT and OPERATIONS are the persistent working record. Older
`docs/progress/` entries are historical checkpoints. Add detail there when useful,
and link it rather than repeatedly expanding the handover entry point.
