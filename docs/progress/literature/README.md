# Evidence by research area

`$state` refers to the directory returned by `.\interplane.cmd paths state`.

[Which tests are worth doing?](agenda.md) · [Papers and transfer limits](papers.md) · [Hypothesis threads](../research-map.md)

## Follow-up reviews

The [prompting review](prompting/README.md) starts from GBMSeg and CoFi in
Phase 2. The [nine-field gate audit](../threads/cofi.md) reproduces the
original three observations, then extends the same measurement to all
other drawings. Two additional Valency queries returned 12 works. The
[investigator](../cycles/model-investigations/references/cofi/review.json)
proposed a comparison of the released prompts, unfiltered prompts and
exclusion of rejected foreground from negative sampling.

The research map now separates [encoder depth](representation/README.md),
[classifier capacity](classifier/README.md) and [example selection](examples/README.md).
These three model reviews contributed eight Valency searches and 64 hits.
Each supplied a paired development experiment. Follow their results and
subsequent assignments in the [controller journal](../cycles/journal.md).
The [intensity](robustness/rounds/encoder-intensities/README.md) and
[course](morphology/rounds/missed-course/README.md) reviews also led to
controlled training comparisons.

The [second context review](context/rounds/edge-reliability/README.md)
started from a [measured discontinuity](../experiments/moving-seam/README.md).
Five searches returned 50 hits, 45 IDs and 40 new works after checking
earlier records and a preprint duplicate. Eight abstracts informed a test
of location-specific reliability before averaging. The prior review alone
had suggested going directly to a weighting comparison.

## Initial review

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
For an existing local cache, `.\interplane.cmd literature --area context --publish-metadata`
verifies each response digest and rejects conflicts with published metadata.
This operation makes no network request.

## How to collect an extension

Start from one open thread. A controller creates the review brief once.
The commands below show how the completed second context round was set up.

```powershell
.\interplane.cmd research-brief --thread overlap --round edge-reliability --observation moving-seam --max-searches 5 --max-hits 50
.\interplane.cmd literature --area context --round edge-reliability
```

Between those steps the assigned area worker reads `brief.json` and the prior
review. It writes `protocol.md` and the new public `queries.json` in
`<area>/rounds/<round>/`. The harness checks the area, observation,
search count, hit limit, prior requests and sources. It freezes the
brief, protocol and query digests before retrieval. A new question gets
a new round. The first-round directories stay intact.

The collection command reads the user's existing Valency connection using Codex app-server.
The command never starts a model turn. A completed ID is preserved.
Additional requests use the original provider and the explicitly named
public corpora. Errors remain visible. No training, evaluation, search of
personal collections or change to study policy occurs during retrieval.

The worker then writes `screening.json` for all distinct IDs and
`findings.json` for the retained results. Include contradictory findings,
transfer limits and costs. A recommendation to close a question is a valid
outcome. Summarize the round in its README and link it to the thread.
The controller decides whether the evidence warrants a separate experiment.
These retrospective briefs cannot be used as inputs to a sealed adaptive search.

Local responses in `$state/literature/<area>/` include the abstracts and
are excluded from version control. The portable record includes the exact
arguments, source IDs, titles, warnings and response digest. Returning a
paper in a search is distinct from accepting it as evidence. An independent
review must connect an eligible paper to a measured failure, record the
transfer limits and explain what would disprove a proposed mechanism.
