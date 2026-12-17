# Evidence by research area

[Which tests are worth doing?](agenda.md) · [Papers and transfer limits](papers.md) · [Hypothesis threads](../research-map.md)

Three research workers used the installed Valency MCP on 17 December 2026
UTC. Each started with the local result and the existing Phase 2 review,
then registered its own question, public sources, searches and limits.
The counts below are **within each area**. The same paper may be relevant
in two areas. These were bounded searches of titles and abstracts.

| Area and local observation | Searches | Hits | Distinct IDs | Included | What the evidence changes |
|---|---:|---:|---:|---:|---|
| [Context and tiling](context/README.md) · Overlap improved Dice despite worse seam routing | 4 | 30 | 28 | 6 | Separate a discontinuity in the score map from a wrong turn. Test whether an artifact follows the grid before proposing a weighting rule. |
| [Contrast and scale](robustness/README.md) · A native gain vanished alongside encoder features | 9 | 97 | 82 | 10 | The old test left the encoder image untouched. Input normalization would test a different mechanism. The sampling trigger remains absent. |
| [Continuity and measurement](morphology/README.md) · Better masks can lose faint review targets | 8 | 96 | 83 | 16 | Distinguish omitted drawn course from tissue interruptions. Keep apparent edge spacing distinct from anatomical thickness. |

## How to inspect a claim

Each folder has a human-readable account, a `protocol.md`, the exact public
`queries.json`, a `searches/` receipt per completed request, one screening
decision per distinct ID, and `findings.json` linking interpretations and
proposals to selected records. The selection includes conflicting and
indirect evidence. Follow each primary-source link for the paper. A
proposal carries a stable ID, its originating threads, the decision and its
prerequisites. It has no experimental score. The decisions distinguish a
check on existing maps, a missing observation, an absent trigger and a
change requiring a future protocol.

The [paper index](papers.md) uses Valency’s first available date, precision
and date basis. The same source ID may be read for more than one question.
The count of unique retained sources uses the pair of provider and ID.
For an existing local cache, `.\nomad.cmd literature --area context --publish-metadata`
verifies each response digest and rejects conflicts with published metadata.
This operation makes no network request.

## How to collect an extension

Document what existing evidence leaves unresolved. Register the planned
public queries and screening limits in the area's protocol. Use a new ID
for a new question. Run the area through the local CLI, for example

```powershell
.\nomad.cmd literature --area context
```

This reads the user's existing Valency connection using Codex app-server.
The command never starts a model turn. A completed ID is preserved.
Additional requests use the original provider and the explicitly named
public corpora. Errors remain visible. No training, evaluation, search of
personal collections or change to study policy occurs during retrieval.

Local responses in `.nomad/literature/<area>/` include the abstracts and
are excluded from version control. The portable record includes the exact
arguments, source IDs, titles, warnings and response digest. Returning a
paper in a search is distinct from accepting it as evidence. An independent
review must connect an eligible paper to a measured failure, record the
transfer limits and explain what would disprove a proposed mechanism.
