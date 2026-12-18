# Can teacher-matched weights move enough?

17 December 2026 · [Plan](../../cycles/difficulty-check/plan.json) · [Measured trigger](../../maps/ranking-result.md) · [Signed proposal](../../cycles/shared-readouts/sampling/followup/review.json) · [Input decision](../../cycles/shared-readouts/sampling/followup/inputs.json)

## Question and authorization

Spatial redistribution decreased the share of unmarked training weight
concentrated in particular 224 px cores. The weighted teacher score also
fell in all five folds. The investigator asks whether dispersion alone
could have caused an improvement. Both existing assignments use the
same eligible samples. The proposed comparison limits exchanges to
within teacher-score intervals of width 0.05 logit in the same field.

Before a single fit, the proposal requires at least 50% less spatial
concentration than the median of 20 randomized assignments in every fold.
It also requires an absolute weighted teacher mean difference of at most
0.01 logit against each control. This check tests a necessary condition
for the concentration requirement. It cannot authorize training.

## Frozen evidence

Reopen the exact training release and the five underlying linear teachers.
Check the signed objective, folds, teacher states, original row indices,
labels, scores, weight vectors and both prior assignments. Reproduce
every field's original weighted logit and concentration using its original
unmarked samples. Keep all held fields outside their respective training
jobs. One check per fold retains the per-field bounds, counts, weight and
logit digests. There are no new held predictions.

## A bound covering every admissible permutation

Let n be the number of unmarked sampled rows in one field. Each existing
weight equals (2r − 1)/n for the average rank r of the teacher score.
Express weights in integer units u = n × weight. For core c let n_c
denote its row count.

```text
D = 2 n²
C = sum over c |sum of u in c − n n_c| / D
m_i = maximum |u_j − u_i| for rows j no more than 0.05 logit from i
B = sum over i m_i / D
```

Every permitted reassignment satisfies |C′ − C| ≤ B by the triangle
inequality. The calculation allows each row to choose an extreme
independently. That deliberately overestimates possible changes because
two rows could choose the same weight or lie in different bins. Search
outwards at the floating-point endpoints. Use exact integer numerators
and rational field averages to decide.

In each fold average C and B over its training fields. The candidate
cannot fall below L = max(0, C − B). Every possible randomized control,
including its median, is bounded above by H = min(1, C + B).
The required reduction is impossible if **L > (1 − 0.50) H**.
Strictness matters. Equality alone does not eliminate a proposal.

```mermaid
flowchart TD
  A[Verify all teacher and field receipts] --> B[Bound movement in teacher-score intervals]
  B --> C[Average field bounds separately within each fold]
  C --> D{Any lower bound above half its upper bound?}
  D -->|Yes| E[Withhold the proposed fits and record the conflicting fold]
  D -->|No| F[Require actual allocation checks before fitting]
  E --> G[Independent reading of the numerical evidence]
  F --> G
```

## Interpretation

If any fold rules out the reduction, the proposed 105 new fits cannot
answer the question under this contract. A surviving bound still needs
actual weight allocation, randomized controls, logit matching, the original
regional tests and separate training authorization. Do not widen bins or
substitute another endpoint. Record the result with the sampling thread.
This check measures training feasibility and makes no efficacy claim.
