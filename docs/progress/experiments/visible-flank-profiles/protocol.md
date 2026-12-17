# Does the same column matter on both sides of a hidden strip?

The [plan](../../cycles/flank-profiles/plan.json) tests one mechanism on the censored TEM panel.
**Four reviews per field** remain the only resource that ranking can allocate.
The prior comparison reached 21 of the 36 drawn slots with the final block.
It also exposed outcomes for the whole opportunity pool. This follow-up reuses
that pool and cannot estimate performance on an independent acquisition.

## What enters the comparison

1. Reconstruct the signed decision, prediction lock, two Valency searches and
   independent source classification from the preceding study. Require a
   strict late-over-W gain in each of five regions, a higher pooled hit count
   for the final block than for late, room below the pool ceiling and at least
   two columns per strip. A separate investigator can still defer.
2. Recover each native final-block logit map from the original **censored**
   prediction job. Verify its SHA against the released packet, repeat the
   original final score on all 16 windows and retain the original final order.
   Never take a crop from the uncensored full-field inference. The preceding
   computation withheld all target bands together before image-dependent
   preprocessing and excluded the whole acquisition group from the fitted heads.
3. On each side keep the original distinct native rows at nominal distances
   of 50 through 100 nm. Check the complete withheld-row set for intersection.
   Use all native columns within 200 nm of the locked center. Check equal
   profile lengths and equal numbers of visible rows. Apply the logistic
   function to each logit in float64, then average rows at each column.
   These are bounded responses with no assumption of probability calibration.

## What changes

For upper and lower profiles A and B of length n, compute
**S(k) = mean over i of A[i] × B[(i − k) mod n]**. The candidate is S(0).
The control uses every k from 1 through n − 1. Each offset applies to all
windows in a field before sorting. Order by decreasing score, then native row,
then column. Keep four windows each time. A roll of B preserves both marginal
distributions, the candidate geometry, review budget and each side's support.
A wrap at the two ends and an oblique course can both disadvantage the
aligned condition. Keep all scores, ties and selections.

```mermaid
flowchart TD
  A["Reproduce the censored panel and accepted source review"] --> B{"Admit this controlled question?"}
  B -->|Defer| C["Record unmet evidence"]
  B -->|Compare| D["13 final-block maps with held groups excluded"]
  D --> E["16 fixed windows per acquisition"]
  E --> F["Two visible profiles per window"]
  F --> G["Same native column"]
  F --> H["All nonzero circular shifts"]
  D --> I["Original final ranking"]
  G --> J["Seal all orders across all 13 acquisitions"]
  H --> J
  I --> J
  J --> K["9 drawings and all 144 original targets"]
  J --> L["64 windows without drawings remain unscored"]
  K --> M{"Strictly greater pooled and equal-region yield?"}
  M -->|No| N["Reject forecast and retain paired losses"]
  M -->|Yes| O["Compare with final and seek independent replication"]
```

## What would count as evidence

Verify all **13** prediction receipts and reproduce the complete orders before
reading a native drawing for evaluation. Reuse the exact targets within
nominal ±20 nm vertically and ±200 nm horizontally. A hit requires at least
one marked pixel. Check every count against the published target, including
the windows outside the prior top four. Retain the four undrawn acquisitions
without any assigned hit or miss.

Average the shifted hit counts **within each field** first. Give each of the
36 slots the same weight for the pooled estimate. For the regional estimate
take the mean within each region and then give the five regions equal weight.
Use exact fractions for the two strict inequalities. Require different
selections somewhere on the drawn fields and positive aligned-minus-shifted
yield under both averages. Otherwise reject. Show shared, gained and lost
hits, cutoff ties, each region omitted once and the original final comparator.
A positive alignment effect can coexist with a worse ranking than final.

Keep the result out of the segmentation leaderboard. No inference about
anatomical continuity, physical thickness, stain-independent recognition or
the incremental value of serial geometry follows from this experiment.
No fitted weights, threshold tuning, new examples or changes to the masks.

## Implementation history

The [original registration](../../cycles/flank-alignment/alignment/registration.json)
stopped while exporting its first pair of visible profiles. No field
prediction committed. The [original receipt](../../cycles/flank-alignment/alignment/pre-reveal-stop.json)
retains the failure and measured cost. The corrected implementation
serializes each window's own upper and lower vectors. Every input,
geometry constraint, shift, tie rule and decision criterion is unchanged.
The supervisor requires a new independent admission and charges the
original dispatch, investigator turn and tokens against the shared allowance.

[Signed admission](../../cycles/flank-profiles/alignment/assignment.json)
