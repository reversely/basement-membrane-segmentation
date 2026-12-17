# Does a transposed view add recognition beyond either orientation alone?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-axis-exchange)

**Discard** · Overlap vs acquired · 52.5783% Dice (+0.274 pp, +0.525% relative) · Shared cutoff -0.910 pp · Longest miss -30.13 nm. Precision fell. Failed · majority, every_exclusion, common_cutoff.

## What would distinguish the explanations?

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

Compare the mean with each orientation alone, then freeze the acquired cutoff.

## Why this comparison was opened

- Overlap changed Dice by +1.610 pp and recall by +2.002 pp.
- Both rose in T01, T24, T28, T32, T40.
- Against block 6 the average lost recall on both grids in T01, T28.
- Original vs block 6 · Dice +2.578 pp · Longest omission +165.05 nm.
- Overlap vs block 6 · Dice +3.497 pp · Longest omission +71.34 nm.

[Evidence and literature](../maps/orientation.md) · [Study protocol](../cycles/axis-exchange/protocol.md)

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean vs transpose | Five regions · Original | 50.91% | 52.20% | +1.30 pp | +2.55% | +5.32 pp | -1.42 pp | 3/5 |
| Mean vs acquired | Five regions · Original | 50.69% | 52.20% | +1.51 pp | +2.98% | -1.28 pp | +4.18 pp | 3/5 |
| Mean vs transpose | Five regions · Overlap | 51.01% | 52.58% | +1.57 pp | +3.07% | +5.70 pp | -1.69 pp | 3/5 |
| Mean vs acquired | Five regions · Overlap | 52.30% | 52.58% | +0.27 pp | +0.52% | -0.97 pp | +1.79 pp | 2/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Mean vs transpose | Five regions · Original | +4.41 pp | +2.16 pp | -0.57 pp | -0.41 pp |
| Mean vs acquired | Five regions · Original | +1.28 pp | -0.17 pp | +1.58 pp | +17.63 pp |
| Mean vs transpose | Five regions · Overlap | +4.21 pp | +2.74 pp | +0.56 pp | +5.05 pp |
| Mean vs acquired | Five regions · Overlap | +0.83 pp | -1.45 pp | +1.44 pp | +12.88 pp |

[Trial protocol](../experiments/five-axis-exchange/protocol.md) · [Matched inputs](../experiments/five-axis-exchange/registration.json) · [Measurements](../experiments/five-axis-exchange/results.json)

[Score-triggered screening and next intervention](../cycles/axis-exchange/orientation/screening.json)

## Observed outcomes

All changes compare the mean to one orientation. The last column omits the named region.

| Grid | Control | Region | Dice Δ | Precision Δ | Recall Δ | Omission Δ (nm) | Dice Δ without |
| --- | --- | --- | --- | --- | --- | --- | --- |
| original | transpose | T01 | +3.471 pp | +5.186 pp | -0.782 pp | -12.13 | +0.756 pp |
| original | transpose | T24 | +2.286 pp | +5.400 pp | -3.161 pp | +1.71 | +1.052 pp |
| original | transpose | T28 | -0.640 pp | +3.666 pp | -2.331 pp | +126.69 | +1.783 pp |
| original | transpose | T32 | +3.086 pp | +2.509 pp | +3.187 pp | -54.13 | +0.852 pp |
| original | transpose | T40 | -1.709 pp | +9.821 pp | -4.032 pp | +168.20 | +2.051 pp |
| original | acquired | T01 | +2.290 pp | +0.418 pp | +5.095 pp | -95.98 | +1.315 pp |
| original | acquired | T24 | -0.318 pp | -7.243 pp | +7.966 pp | -105.95 | +1.967 pp |
| original | acquired | T28 | +3.012 pp | +0.157 pp | +3.714 pp | -61.80 | +1.134 pp |
| original | acquired | T32 | -0.227 pp | +0.133 pp | +0.937 pp | +27.24 | +1.944 pp |
| original | acquired | T40 | +2.792 pp | +0.114 pp | +3.173 pp | -86.07 | +1.189 pp |
| overlap | transpose | T01 | +3.010 pp | +3.614 pp | +1.408 pp | -38.45 | +1.207 pp |
| overlap | transpose | T24 | +3.646 pp | +8.739 pp | -4.568 pp | +42.75 | +1.048 pp |
| overlap | transpose | T28 | -0.702 pp | +3.592 pp | -2.386 pp | +146.25 | +2.136 pp |
| overlap | transpose | T32 | +3.268 pp | +3.293 pp | +0.540 pp | -119.75 | +1.143 pp |
| overlap | transpose | T40 | -1.382 pp | +9.275 pp | -3.453 pp | +164.24 | +2.305 pp |
| overlap | acquired | T01 | +1.588 pp | +0.549 pp | +3.126 pp | -51.26 | -0.054 pp |
| overlap | acquired | T24 | -0.279 pp | -6.013 pp | +5.941 pp | -57.84 | +0.413 pp |
| overlap | acquired | T28 | +1.183 pp | +0.538 pp | +1.319 pp | -40.72 | +0.047 pp |
| overlap | acquired | T32 | -0.579 pp | +0.336 pp | -1.483 pp | -87.09 | +0.488 pp |
| overlap | acquired | T40 | -0.540 pp | -0.255 pp | +0.051 pp | +86.28 | +0.478 pp |

[Source records](../experiments/five-axis-exchange/results.json)

## Next decision

Eligible for a feasibility check · Replace threshold comparisons with within-field top-k selection from acquired scores, inverse-mapped transpose scores and their previously defined mean. Set k to the rounded acquired prediction count at the locked archival cutoff multiplied by 0.8, 1.0 and 1.2, capped at valid field size. Use identical counts for all three maps at each budget. Record gained and lost marked pixels and longest contiguous missed drawn-chain length in nm.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Future protocol** · [Does orientation averaging improve spatial ranking at matched prediction area? On independent tissue, freeze both heads and compare the mean with each individual view at identical per-field selected pixel counts across a prespecified range. Require reproducible regional gains in marked-pixel recall and shorter chain omissions against both controls. Disappearance of gains would favor operating-point recalibration.](../literature/agenda.md#after-five-axis-exchange)

Require aligned continuous scores or reproducible frozen inference, the locked acquired cutoff, field and region identities, valid masks, physical spacing and ordered drawing chains. Verify nondegenerate budgets and evaluable marked chains before scoring. Defer if these are unavailable. Independent tissue with a locked protocol is required for confirmation. Complete or independently adjudicated annotations are required for anatomical precision claims.

## Worklog

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Evidence review · [Full entry](../cycles/journal.md#five-axis-exchange-screening)

Overlap changed Dice by +1.610 pp and recall by +2.002 pp.

### Assess Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 20:42 UTC · Investigator · [Full entry](../cycles/journal.md#five-axis-exchange-assignment)

All three admission gates pass. Overlap improves equal-region Dice by 1.610 points and recall by 2.002 points, with joint gains in all five regions. Against block 6, the late average gains 2.578 and 3.497 Dice points while increasing mean omission by 165.052 and 71.335 nm on original and overlap grids respectively. T01 and T28 lose recall on both grids. T32 also loses 0.226 precision points with overlap. These persistent failures motivate testing orientation complementarity independently of grid placement and depth averaging. The nine fields, five exclusions, frozen heads, acquired and transpose controls, and shared-cutoff evaluation support the controlled exploratory comparison. Retain the prescribed 3,249 additional encoder passes and all existing limits.

### Test a second orientation on the same pixels

2026-12-17 · 20:43 UTC · Registration · [Full entry](../cycles/journal.md#five-axis-exchange-registration)

The completed-logit mean will strictly outperform both individual orientations in equal-region overlap Dice, with distributed gains against acquired that survive the shared cutoff and original-grid comparison, without lower overlap recall or longer mean chain omissions.

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 22:13 UTC · Measured result · [Full entry](../cycles/journal.md#five-axis-exchange-result)

Original vs transpose · 52.2040% Dice (+1.299 pp, +2.551% relative) · Shared cutoff +2.423 pp · Longest miss +46.07 nm.

### Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 22:14 UTC · Interpretation · [Full entry](../cycles/journal.md#five-axis-exchange-interpretation)

Reject the signed forecast. The orientation mean improved overlap Dice by 0.002745 against acquired and 0.015680 against transpose. Corresponding precision changes were −0.009689 and +0.057023, recall changes +0.017907 and −0.016918, and omission changes −30.126 and +39.008 nm. On the original grid, Dice improved by 0.015098 and 0.012986, precision changed by −0.012840 and +0.053166, recall by +0.041771 and −0.014238, and omission by −64.511 and +46.069 nm, respectively. Five of eight signed conditions passed.

### Test a second orientation on the same pixels · propose

2026-12-17 · 22:15 UTC · Literature review · [Full entry](../cycles/journal.md#five-axis-exchange-followup)

Test whether averaging promotes drawn structures in the spatial ranking at equal prediction area. The strongest counterevidence is the common-cutoff overlap Dice loss of 0.009096 against acquired, accompanied by reversal of both precision and recall changes. Only two of five regions improved independently calibrated Dice, and removing the strongest region reversed the mean gain. Complementarity remains unestablished. Ensemble error diversity (38978709) supplies a possible mechanism, while calibration effects (2209.09563v1) supply a competing explanation.

### Eligible for a feasibility check · Does a transposed view add recognition beyond either orientation alone?

2026-12-17 · 22:15 UTC · Source decision · [Full entry](../cycles/journal.md#five-axis-exchange-inputs)

The exploratory measurement requires aligned scores derived from supplied observations and acquired drawing chains with physical calibration. Ranking, budget scaling and monotonic score transformations introduce no fabricated examples. Independent tissue and additional adjudication are reserved for later confirmation and anatomical precision claims, so neither is an external dependency of this experiment.

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 22:58 UTC · Evidence review · [Full entry](../cycles/journal.md#five-axis-budget-screening)

Original · Separate cutoffs give +1.510 pp Dice. Sharing the cutoff gives -0.367 pp.

### Assess At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 22:58 UTC · Investigator · [Full entry](../cycles/journal.md#five-axis-budget-assignment)

The controlled protocol tests a distinct question. Does averaging improve within-field ranking when predicted area is identical? Separate cutoffs yielded Dice gains of 1.510 and 0.274 percentage points on original and overlap grids, alongside precision losses of 1.284 and 0.969 points. Shared-cutoff Dice fell by 0.367 and 0.910 points. Overlap gained 45,590 marks and lost 31,837 while selecting 38,135 additional pixels. These results motivate controlling area. Regional wins were only three and two respectively, and excluding T01 reversed the overlap advantage. The released measurements provide distinct, nonexhaustive budgets for all nine fields on both grids. The controlled protocol provides frozen acquired and inverse-transpose competitors, archived maps, drawing recovery and authentication checks. Admission remains subject to those checks.

### Compare equal areas on the same two views

2026-12-17 · 22:58 UTC · Registration · [Full entry](../cycles/journal.md#five-axis-budget-registration)

At 80%, 100% and 120% of acquired area on each grid, the mean will improve marked recall and reduce the field mean of per-chain longest missed lengths against both individual orientations jointly in at least four of five regions. Both improvements will survive every single-region exclusion under equal regional weighting.

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 23:02 UTC · Measured result · [Full entry](../cycles/journal.md#five-axis-budget-result)

0 of 6 grid and area combinations passed all criteria.

### At identical areas, does averaging orientations recover more marked course than either view?

2026-12-17 · 23:02 UTC · Interpretation · [Full entry](../cycles/journal.md#five-axis-budget-interpretation)

Rejected. At equal selected area, averaging consistently improved recognition of drawn marks, but failed the forecast of distributed improvement in continuity. At 80%, 100% and 120% of acquired area, respectively, candidate-minus-control effects were as follows. Recall differences are percentage points and omission differences are nanometres.

Original grid versus acquired: recall +0.823, +1.044, +1.216 and omission −80.53, −28.12, −1.44. Versus transpose: recall +2.456, +2.494, +2.473 and omission +9.35, +30.46, −11.69.

Overlap grid versus acquired: recall +0.265, +0.385, +0.619 and omission −131.65, −21.98, −25.93. Versus transpose: recall +2.487, +2.498, +2.630 and omission +3.45, −15.18, −4.11.

### Compare equal areas on the same two views · propose

2026-12-17 · 23:07 UTC · Literature review · [Full entry](../cycles/journal.md#five-axis-budget-followup)

Geometric merging can improve microscopy segmentation (32193485). Two boundary studies support treating gaps and topology as separate outcomes (2002.01036v1, 2404.18539v2). None establishes that local image direction identifies the better orientation response. The next hypothesis is that orientation-specific responses supported by neighboring evidence along the native image tangent can recover drawn contour gaps at fixed area.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [At identical areas, does averaging orientations recover more marked course than either view?](five-axis-budget.md)
