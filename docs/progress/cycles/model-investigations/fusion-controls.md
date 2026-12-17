# Does spatial weighting improve block 6 + 9 fusion?

[Policy and budget](fusion-controls.json) · [Observed gains and losses](../../maps/fusion-controls.md) ·
[Original experiment](refinements.md) · [Investigator's interpretation](refinements/encoder-depth-repeat/interpretation.json)

## Why investigate this comparator?

The original experiment tested a spatial gate over frozen transformer blocks 6
and 12. Its uniform and shuffled controls used the same pair. Gated blocks 6
and 9 appeared as a comparator. The original decision still applies to 6 + 12.
The question here is whether the gain of the adjacent blocks requires their
spatial weighting. A different proposal about directional continuity has its
own evidence and controls.

## When does the controller assign an investigator?

Read the paired decision, score releases, single-block comparisons and signed
interpretation. Recompute each arm from the published field counts, averaging
fields within each region and giving every region equal weight. Require two
distinct pixel draws on identical development folds. On each draw gated 6 + 9
must strictly beat gated 6 + 12, block 6 and block 9 on unrounded whole-field
Dice. The gain over block 6 must remain positive at matched training recall.
Missing or inconsistent evidence blocks the investigation. A nonpositive
contrast closes the question with the draw and comparator that failed.

The investigator inspects both scores, regional reversals and alternative
explanations, then proposes two distinct public scientific queries. The harness
runs both through Valency and presents the returned abstracts for screening.
Record a reason for every unique work and cite only included studies with
available abstracts. A causal control can follow from measured evidence even
when the literature gives no direct precedent. Defer if both searches together
return no works, if data are missing or if the test changes the question.
The investigator records a prediction, a matched control and a falsifier.
Only an explicit decision to compare with an exact design and available data
can lead to a reservation. The controller verifies the original committed
inputs and reserves the entire pair before registering either draw.

## Which measurements are fixed?

Exclude T28 throughout. Reuse the same original-grid features, training
coordinates, fitted states and held-out predictions for both single blocks
and the 6 + 9 gate. Use the original native channels, 384 aligned features and
linear head. The new uniform arm averages blocks 6 and 9 equally. The shuffled
arm permutes the original 6 + 9 gate within each field using the registered
field-seeded permutation. It preserves the weight distribution while removing
its spatial assignment. Fit both controls on each of four folds per draw.
The pair costs sixteen fits. No existing comparator is refitted.

Select cutoffs exclusively on training fields, retaining the original block 6
recall target. Derive the missing recall-matched block 9 cutoff from the
frozen model. Preserve the native and matched cutoffs for block 6 and the
gate. Seal all eight held-out fields for the two new arms in each draw before
scoring that draw. Record the exact source job and digest of every reused
projection. Report all fields including T44 and T46, the four regions,
precision, recall, training residuals, realized validation recall, seam and
interior effects, faint reach, route preference, profile error and review hits.

## What permits five-region consideration?

**Mask eligibility** requires a strictly positive native Dice gain over each
of block 6, block 9, uniform 6 + 9 and shuffled 6 + 9 on each draw.
**The mechanism check** requires a strictly positive Dice gain over uniform
6 + 9 at matched training recall on each draw. A tie fails its check. Require
both conditions before considering a controlled five-region comparison.
This development investigation grants no five-region fit or leaderboard entry.

The investigator cites a field and comparator from each draw, identifies the
strongest counterexample, distinguishes the two checks and explains structural
costs. It can propose another controlled question, defer or close. The code
fixes the verdict before interpretation. The draws reuse images and cannot
show generalization to new tissue. The drawings identify positives while
unmarked anatomy remains uncertain.

```mermaid
flowchart TD
    A[Original paired decision and signed interpretation] --> B{Both draws pass admission?}
    B -- No --> C[Record failed contrasts and close]
    B -- Yes --> D[Investigator explains effects and proposes two queries]
    D --> E[Valency searches and complete screening]
    E --> F{Exact approved control and data available?}
    F -- No --> G[Defer with reason]
    F -- Yes --> H[Verify source receipts and reserve sixteen fits]
    H --> I[Register both draws before dispatch]
    I --> J[Offset 0, eight fits]
    I --> K[Offset 10000, eight fits]
    J --> L[Verify both complete releases]
    K --> L
    L --> M[Native Dice against all four controls]
    L --> N[Matched Dice against uniform]
    M --> O{Both checks pass twice?}
    N --> O
    O -- Yes --> P[Eligible for five-region consideration]
    O -- No --> Q[Stop promotion]
    P --> R[Signed interpretation and next controlled question]
    Q --> R
```

## Journal and controller interface

The `fusion-controls` allocation shares the cycle's single investigator slot.
Each prior refinement is keyed by its parent under `fusion-controls/<parent>/`.
The score screen goes in `screening.json`, hypotheses in `proposal.json` and
both public requests in `queries.json`. The two search receipts retain the
Valency response digests and bibliography. The investigator's `review.json`
binds the proposal, searches, abstract digests and screening decisions.

- `fusion_design.question(root, parent)` rebuilds the score evidence.
  `authority(root, parent)` verifies the investigation and returns the
  question and review. `design(root, parent, source_trial)` reconstructs
  the approved recipe for exactly one original fusion draw.
- `fusion_cycle.advance(cycle)` owns assignment, reservation, registration,
  assessment and recovery. `pending(cycle)` returns the two registered
  trial identities from `jobs.json`. The numeric runner calls
  `run(name, action)` and checks the pair before dispatching the operator.
- `registrations(root, parent, jobs)` verifies both designs.
  `verify_result(reg, release)` verifies one publication.
  `released(root, parent, jobs)` returns both together when complete.
  `verdict(jobs, values)` reconstructs the contents of `decision.json`
  apart from its timestamp. The flags are `mask_eligible`, `mechanism`
  and their conjunction `eligible`.
- `evidence(question, values, decision)` rebuilds the investigator packet.
  `report.json` binds its digest, the decision, the response and the signed
  effects at each selected field and comparator. Reconstruct the effects with
  `citations(report['review'], packet)`. Every change is a fraction with
  gated 6 + 9 minus the named comparator as its direction.
