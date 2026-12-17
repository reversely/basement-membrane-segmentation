# Start here

[Research map](../progress/research-map.md) · [Reviewed literature](../progress/literature/README.md) · [Field results](../../artifacts/reports/overlap01/report.md)

The common five-region reference is **43.59% Dice**, up from 41.04% with
the same fitted models. The [current score table](../progress/five-region.md)
shows the strongest registered secondary combination at **48.40%**.
Its study's primary lost to the simpler classifier. The [area diagrams](../progress/maps/README.md)
and [controller journal](../progress/cycles/journal.md) show what is
being tested against it. The Windows entry point is `.\nomad.cmd desk --open`.
It attaches a single psmux workspace. Check its Trials view before starting work.

**Start with the [research API walkthrough](../RESEARCH_API.md)** to see
what the controller, worker and evaluator each do on a real field.
Two externally authored [objectives](../progress/cycles/model-investigations/implementation.md)
passed the independent build checks and completed controlled training on Windows.
One improved the parent and one reduced its Dice.
The complete five-search adaptive comparison remains open.

**For the science**, [CURRENT](CURRENT.md) separates the fixed benchmark,
development experiments and unreleased adaptive comparison. The
[transfer report](../progress/windows-reproduction.md) covers Windows
reproduction. The [journal](../progress/research-journal.md) records decisions.

**The goal** is to improve one segmentation objective through complementary work on
robust recognition and morphological usefulness. Dice, precision and recall are
the common score. A research agent should implement successive controlled
candidates, receive independent evidence, retain findings and investigate the
next admissible question. A fixed batch of models is only the starting point.

For intent and architecture, read the source conversation and relevant phases.
For operational status, use the handover files:

| File | Use it for |
|---|---|
| [Original conversation](../agent_log.md) | Primary record of the user’s directions, corrections and the replies they addressed |
| [CURRENT.md](CURRENT.md) | What works, measured quality, tests, and the exact unfinished boundary |
| [NEXT.md](NEXT.md) | Ordered remaining work and acceptance criteria |
| [OPERATIONS.md](OPERATIONS.md) | Restarting tools, inspecting runs, and moving machines |
| [Intent and gaps](../progress/intent-and-gaps.md) | The user's corrections and how they constrain implementation |
| [Document index](../README.md) | The six authoritative, immutable phase documents |

Repository: `https://github.com/reversely/basement-membrane-segmentation`, private,
branch `main`.

The supplied conversation is at `docs/agent_log.md`. It includes superseded
assistant proposals. The final user corrections and final phase documents govern
the work. The complete conversation is committed unchanged, including embedded images.
The handover is an operational index and interpretation, not a replacement for
that source. [Intent and gaps](../progress/intent-and-gaps.md) identifies the
relevant passages and distinguishes user corrections from assistant responses.

Maintain these files in place. Keep current facts in CURRENT, actions in NEXT,
and commands/storage details in OPERATIONS. Link detailed evidence under
`docs/progress/` and `artifacts/`; do not copy it into every handover. Preserve a
distinct requirement or unresolved gap when compressing history. Update status
after observing a result, and name unverified work explicitly.
