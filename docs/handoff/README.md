# INTERPLANE handover

**[Read the document of record](../INTERPLANE.md)** · [Evidence and open tests](../progress/maps/interplane.md) · [Literature](../progress/maps/interplane-literature.md)

> Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?

The research loop measures recognition of the basal lamina. Physical edges
require separate native evidence. The virtual sectioning experiment reserves
a target before matching the flanks, then compares its prediction with two
2D controls. Preserve all three products, including unresolved gaps.

[Research map](../progress/research-map.md) · [Reviewed literature](../progress/literature/README.md) · [Field results](../../artifacts/reports/overlap01/report.md)

The common five-region reference is **43.59% Dice**, up from 41.04% with
the same fitted models. The [current score table](../progress/five-region.md)
shows the registered centerline combination at **48.81%**, up 0.41
points over its four-way parent. The [area diagrams](../progress/maps/README.md)
and [controller journal](../progress/cycles/journal.md) show what is
being tested against it. The Windows entry point is `.\interplane.cmd desk --open`.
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

**The localization goal** is to improve recognition while preserving
morphological usefulness. Dice, precision and recall measure agreement
with the supplied drawings. A research agent should implement successive controlled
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
assistant proposals. The [current methodology](../INTERPLANE.md) governs
the scientific claims. The phases preserve the original controls and
implementation requirements. The complete conversation is committed unchanged, including embedded images.
The handover is an operational index and interpretation, not a replacement for
that source. [Intent and gaps](../progress/intent-and-gaps.md) identifies the
relevant passages and distinguishes user corrections from assistant responses.

Maintain these files in place. Keep current facts in CURRENT, actions in NEXT,
and commands/storage details in OPERATIONS. Link detailed evidence under
`docs/progress/` and `artifacts/`; do not copy it into every handover. Preserve a
distinct requirement or unresolved gap when compressing history. Update status
after observing a result, and name unverified work explicitly.
