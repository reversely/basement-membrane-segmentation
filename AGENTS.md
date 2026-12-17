# Repository working guidance

Start with [docs/handoff/README.md](docs/handoff/README.md). It links current state,
remaining work, operating commands and detailed evidence without requiring the
entire conversation history. Keep that handover current when winding down.

The task is the Phase 6 autonomous research harness. A successful fixture run or
fixed benchmark does not establish that the adaptive research loop is complete.
Preserve the distinction between implemented code, tested behavior and remaining
requirements. Read the relevant original phase before changing scientific logic.

Keep the original Phase 1–6 handoff and reference files byte-for-byte intact.
Run `python3 scripts/check_docs.py` before committing. Commit and push coherent,
verified changes regularly to the existing private repository. Preserve unrelated
user changes.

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
