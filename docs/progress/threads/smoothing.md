# Smoothing and profile placement

[Research map](../research-map.md) · Continuity and measurement · [Open in the dashboard](http://127.0.0.1:8765/research?area=morphology&thread=smoothing)

**Discard** · No region met the joint placement criteria. Three comparisons improved recovery or faint reach. Their shared-site error was unavailable and raw ten-slot retrieval was already zero.

## What would distinguish the explanations?

A smoother search map may reconnect a faint stretch while moving a profile away from the marked course.

Smooth W and W+E separately at 50 and 100 nm, recalibrate on training fields, then compare reach, profile error and retrieval on matched sites.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W+E 50 nm vs raw | T01 excluded | 36.65% | 34.03% | -2.62 pp | -7.14% | -2.75 pp | -2.27 pp | 0/4 |
| W+E 100 nm vs raw | T01 excluded | 36.65% | 28.86% | -7.79 pp | -21.25% | -9.22 pp | -3.29 pp | 0/4 |
| W 50 nm vs raw | T01 excluded | 17.05% | 17.22% | +0.16 pp | +0.97% | +0.54 pp | -4.40 pp | 1/4 |
| W 100 nm vs raw | T01 excluded | 17.05% | 16.60% | -0.45 pp | -2.65% | -0.062 pp | -3.76 pp | 1/4 |
| W+E 50 nm vs raw | T24 excluded | 35.13% | 34.28% | -0.85 pp | -2.43% | -1.24 pp | +0.10 pp | 0/4 |
| W+E 100 nm vs raw | T24 excluded | 35.13% | 29.65% | -5.49 pp | -15.61% | -7.31 pp | -2.21 pp | 0/4 |
| W 50 nm vs raw | T24 excluded | 12.78% | 12.52% | -0.26 pp | -2.06% | -0.15 pp | -2.77 pp | 1/4 |
| W 100 nm vs raw | T24 excluded | 12.78% | 11.82% | -0.96 pp | -7.51% | -0.85 pp | +1.12 pp | 0/4 |
| W+E 50 nm vs raw | T28 excluded | 37.28% | 34.48% | -2.80 pp | -7.50% | -2.65 pp | -0.85 pp | 0/4 |
| W+E 100 nm vs raw | T28 excluded | 37.28% | 27.65% | -9.63 pp | -25.83% | -10.16 pp | -2.73 pp | 0/4 |
| W 50 nm vs raw | T28 excluded | 16.87% | 16.45% | -0.42 pp | -2.49% | -0.072 pp | -2.17 pp | 1/4 |
| W 100 nm vs raw | T28 excluded | 16.87% | 14.82% | -2.04 pp | -12.11% | -2.03 pp | +2.05 pp | 0/4 |
| W+E 50 nm vs raw | T32 excluded | 41.01% | 38.45% | -2.57 pp | -6.25% | -0.98 pp | -2.94 pp | 0/4 |
| W+E 100 nm vs raw | T32 excluded | 41.01% | 32.94% | -8.07 pp | -19.68% | -10.39 pp | -4.54 pp | 0/4 |
| W 50 nm vs raw | T32 excluded | 18.26% | 17.94% | -0.32 pp | -1.73% | -0.26 pp | +0.56 pp | 1/4 |
| W 100 nm vs raw | T32 excluded | 18.26% | 16.90% | -1.36 pp | -7.46% | -1.29 pp | +1.30 pp | 0/4 |
| W+E 50 nm vs raw | T40 excluded | 37.21% | 35.01% | -2.20 pp | -5.92% | -2.07 pp | -1.40 pp | 0/4 |
| W+E 100 nm vs raw | T40 excluded | 37.21% | 28.70% | -8.51 pp | -22.88% | -8.83 pp | -2.04 pp | 0/4 |
| W 50 nm vs raw | T40 excluded | 13.65% | 13.48% | -0.16 pp | -1.21% | -0.19 pp | +1.48 pp | 2/4 |
| W 100 nm vs raw | T40 excluded | 13.65% | 12.68% | -0.96 pp | -7.05% | -0.83 pp | +2.36 pp | 0/4 |

[inner01 / smoothing-evidence.json](../../../artifacts/reports/inner01/smoothing-evidence.json)

## Next decision

Keep the missing measurement explicit. The separate search and placement test has not been run.

[Screened literature and proposals](../literature/morphology/README.md) · [Screening decisions](../literature/morphology/screening.json)

**Future protocol** · [Measure how normal direction affects apparent edge spacing](../literature/agenda.md#profile-direction)

Freeze the image-edge definition, paired coverage and placement sensitivity rules, then verify registered repeats for an identical frozen parent in the same evaluation group.

## Worklog

### Testing whether smoothing helps

2026-12-16 · 20:12 ET · Design · [Full entry](../research-journal.md#2026-12-16--2012-et--testing-whether-smoothing-helps)

With T01 sealed, 50 nm smoothing reduced W+E Dice by 2.62 points and faint-site reach by 14.04 points. At 100 nm the Dice loss grew to 7.79 points. Both scales lost recovery. This search gave no support for using either smoothed W+E map to recover more of the marked course.

### Correcting the placement comparison

2026-12-16 · 20:20 ET · Correction · [Full entry](../research-journal.md#2026-12-16--2020-et--correcting-the-placement-comparison)

The first calculation compared median error on the sites reached by each method separately. That mixed changes in site selection with changes in placement. Phase 5 requires both medians to use exactly the same sites.

### Completing the review test for smoothed maps

2026-12-16 · 22:17 ET · Design · [Full entry](../research-journal.md#2026-12-16--2217-et--completing-the-review-test-for-smoothed-maps)

Three of 80 smoothing and region comparisons gained recovery or faint-site reach. All three involved W evaluated on T01. That region had no faint targets retrieved by W in the first ten slots and no complete shared-site error estimate. The error criterion is unavailable, and retrieval cannot fall below zero.

### Distinguishing lost course from genuine tissue gaps

2026-12-16 · 22:48 ET · Research · [Full entry](../research-journal.md#2026-12-16--2248-et--distinguishing-lost-course-from-genuine-tissue-gaps)

The morphology worker screened 83 distinct IDs across eight searches and retained sixteen abstracts. Human lung observations describe genuine gaps beneath a continuous epithelial layer. That observation undermines a rule that connects every gap. The current drawings cannot establish whether an individual interruption is biological.

## Related questions

- [Finding faint stretches for review](retrieval.md)
- [Repeat-view stability](repeats.md)
