# Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

[Research map](../research-map.md) · Encoder and learned features · [Open in the dashboard](http://127.0.0.1:8765/research?area=representation&thread=five-spatial-head)

**Discard** · Overlap vs late · Dice 52.1574% · -0.146 pp (-0.280% relative) · Longest miss +64.63 nm. Failed · better_late, better_pointwise, majority, every_exclusion, matched, omission, precision.

## What would distinguish the explanations?

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

Compare the frozen average, pointwise head, fixed stencil and both Gaussian scales.

## Why this comparison was opened

- Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.
- Overlap · Mean vs block 6 · Dice +3.497 pp · Longest omissions +71.34 nm.
- Recall fell on both grids in T01, T28.
- The straight correction shortened no regional mean omission on either grid.
- The largest training fold reproduced the original cutoffs. The full forecast includes 1.50 times measured costs.

[Evidence and literature](../maps/spatial-head.md) · [Study protocol](../cycles/spatial-readout/protocol.md)

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Spatial vs archive | Five regions · Original | 41.04% | 50.72% | +9.68 pp | +23.58% | +19.50 pp | +2.41 pp | 5/5 |
| Spatial vs pointwise | Five regions · Original | 50.66% | 50.72% | +0.062 pp | +0.12% | -0.20 pp | +0.44 pp | 4/5 |
| Spatial vs gaussian100 | Five regions · Original | 40.32% | 50.72% | +10.40 pp | +25.78% | +19.47 pp | -1.10 pp | 5/5 |
| Spatial vs gaussian50 | Five regions · Original | 46.76% | 50.72% | +3.95 pp | +8.46% | +6.34 pp | -0.59 pp | 4/5 |
| Spatial vs uniform | Five regions · Original | 48.76% | 50.72% | +1.96 pp | +4.01% | +2.82 pp | -0.32 pp | 4/5 |
| Spatial vs late | Five regions · Original | 50.69% | 50.72% | +0.025 pp | +0.048% | -0.24 pp | +0.41 pp | 3/5 |
| Spatial vs archive | Five regions · Overlap | 43.59% | 52.16% | +8.57 pp | +19.67% | +15.75 pp | +3.56 pp | 5/5 |
| Spatial vs pointwise | Five regions · Overlap | 52.27% | 52.16% | -0.11 pp | -0.21% | -0.082 pp | +0.096 pp | 2/5 |
| Spatial vs gaussian100 | Five regions · Overlap | 40.79% | 52.16% | +11.37 pp | +27.88% | +19.59 pp | -0.092 pp | 5/5 |
| Spatial vs gaussian50 | Five regions · Overlap | 46.96% | 52.16% | +5.19 pp | +11.06% | +6.02 pp | +0.99 pp | 4/5 |
| Spatial vs uniform | Five regions · Overlap | 49.52% | 52.16% | +2.63 pp | +5.32% | +2.43 pp | +0.76 pp | 4/5 |
| Spatial vs late | Five regions · Overlap | 52.30% | 52.16% | -0.15 pp | -0.28% | -0.17 pp | +0.13 pp | 1/5 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| Spatial vs archive | Five regions · Original | +17.45 pp | +15.45 pp | +2.94 pp | +10.02 pp |
| Spatial vs pointwise | Five regions · Original | +0.12 pp | -0.44 pp | -0.81 pp | +9.55 pp |
| Spatial vs gaussian100 | Five regions · Original | +21.41 pp | +29.19 pp | +8.15 pp | +20.25 pp |
| Spatial vs gaussian50 | Five regions · Original | +6.78 pp | +10.68 pp | +1.48 pp | +9.19 pp |
| Spatial vs uniform | Five regions · Original | +2.85 pp | +4.66 pp | +0.85 pp | +2.19 pp |
| Spatial vs late | Five regions · Original | -0.013 pp | -0.48 pp | -0.069 pp | +8.69 pp |
| Spatial vs archive | Five regions · Overlap | +15.22 pp | +10.51 pp | +2.89 pp | +13.97 pp |
| Spatial vs pointwise | Five regions · Overlap | +0.079 pp | -0.93 pp | -2.81 pp | +3.25 pp |
| Spatial vs gaussian100 | Five regions · Overlap | +20.56 pp | +28.07 pp | +6.13 pp | +10.98 pp |
| Spatial vs gaussian50 | Five regions · Overlap | +5.86 pp | +10.28 pp | +1.17 pp | +9.92 pp |
| Spatial vs uniform | Five regions · Overlap | +2.58 pp | +4.99 pp | -0.11 pp | -0.29 pp |
| Spatial vs late | Five regions · Overlap | +0.14 pp | -0.96 pp | -2.28 pp | +8.25 pp |

[Trial protocol](../experiments/five-spatial-head/protocol.md) · [Matched inputs](../experiments/five-spatial-head/registration.json) · [Measurements](../experiments/five-spatial-head/results.json)

[Score-triggered screening and next intervention](../cycles/spatial-readout/neighborhood/screening.json)

## Observed outcomes

All changes compare spatial against the named control. Matched cutoffs target the frozen training recall. The final column excludes the named region.

| Grid | Control | Region | Dice Δ | Precision Δ | Recall Δ | Miss Δ (nm) | Matched Dice Δ | Dice Δ without |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| original | archive | T01 | +13.496 pp | +14.141 pp | +10.486 pp | -273.02 | — | +8.724 pp |
| original | archive | T24 | +7.727 pp | +12.422 pp | +2.785 pp | -74.34 | — | +10.166 pp |
| original | archive | T28 | +10.657 pp | +18.038 pp | +7.123 pp | -862.67 | — | +9.434 pp |
| original | archive | T32 | +12.912 pp | +13.358 pp | -0.714 pp | -274.30 | — | +8.870 pp |
| original | archive | T40 | +3.600 pp | +39.540 pp | -7.635 pp | +119.98 | — | +11.198 pp |
| original | pointwise | T01 | +0.097 pp | +0.093 pp | +1.081 pp | +11.68 | -0.140 pp | +0.053 pp |
| original | pointwise | T24 | -0.580 pp | +0.117 pp | -1.222 pp | +53.77 | -0.616 pp | +0.222 pp |
| original | pointwise | T28 | +0.544 pp | -0.433 pp | +0.814 pp | -2.89 | +0.463 pp | -0.059 pp |
| original | pointwise | T32 | +0.004 pp | -0.333 pp | +1.196 pp | -41.55 | +0.103 pp | +0.076 pp |
| original | pointwise | T40 | +0.245 pp | -0.425 pp | +0.336 pp | -72.72 | -0.260 pp | +0.016 pp |
| original | gaussian100 | T01 | +12.707 pp | +9.816 pp | +2.719 pp | -255.90 | +13.032 pp | +9.818 pp |
| original | gaussian100 | T24 | +17.413 pp | +21.969 pp | +12.576 pp | -1628.06 | +17.628 pp | +8.641 pp |
| original | gaussian100 | T28 | +0.260 pp | +21.675 pp | -12.461 pp | -38.45 | +0.502 pp | +12.929 pp |
| original | gaussian100 | T32 | +10.076 pp | +11.907 pp | -13.035 pp | +89.73 | +9.813 pp | +10.475 pp |
| original | gaussian100 | T40 | +11.521 pp | +31.994 pp | +4.695 pp | -461.93 | +17.136 pp | +10.114 pp |
| original | gaussian50 | T01 | +5.122 pp | +2.997 pp | +2.808 pp | -154.56 | +5.669 pp | +3.663 pp |
| original | gaussian50 | T24 | +5.441 pp | +8.102 pp | +2.836 pp | -857.24 | +5.982 pp | +3.583 pp |
| original | gaussian50 | T28 | -2.630 pp | +7.235 pp | -6.676 pp | -6.97 | -1.357 pp | +5.601 pp |
| original | gaussian50 | T32 | +3.462 pp | +5.269 pp | -7.485 pp | +14.44 | +1.864 pp | +4.077 pp |
| original | gaussian50 | T40 | +8.377 pp | +8.082 pp | +5.562 pp | -375.34 | +11.738 pp | +2.849 pp |
| original | uniform | T01 | +2.420 pp | +1.417 pp | +1.605 pp | -63.67 | +2.750 pp | +1.842 pp |
| original | uniform | T24 | +2.696 pp | +3.860 pp | +1.607 pp | -454.74 | +2.778 pp | +1.773 pp |
| original | uniform | T28 | -1.658 pp | +3.162 pp | -3.349 pp | -17.58 | -0.825 pp | +2.861 pp |
| original | uniform | T32 | +1.230 pp | +2.523 pp | -5.118 pp | +60.66 | +0.114 pp | +2.139 pp |
| original | uniform | T40 | +5.099 pp | +3.150 pp | +3.650 pp | -144.48 | +7.810 pp | +1.172 pp |
| original | late | T01 | -0.161 pp | -0.186 pp | +0.881 pp | +11.38 | -0.467 pp | +0.071 pp |
| original | late | T24 | -0.524 pp | +0.414 pp | -1.394 pp | +53.77 | -0.542 pp | +0.162 pp |
| original | late | T28 | +0.745 pp | -0.791 pp | +1.173 pp | -2.89 | +0.147 pp | -0.156 pp |
| original | late | T32 | +0.024 pp | -0.308 pp | +1.285 pp | -41.00 | +0.198 pp | +0.025 pp |
| original | late | T40 | +0.038 pp | -0.338 pp | +0.098 pp | -72.91 | -0.423 pp | +0.021 pp |
| overlap | archive | T01 | +12.599 pp | +13.617 pp | +8.707 pp | -316.99 | — | +7.565 pp |
| overlap | archive | T24 | +9.798 pp | +9.714 pp | +9.852 pp | +49.49 | — | +8.265 pp |
| overlap | archive | T28 | +9.125 pp | +11.445 pp | +7.547 pp | -919.97 | — | +8.433 pp |
| overlap | archive | T32 | +10.159 pp | +10.005 pp | +1.653 pp | -219.31 | — | +8.175 pp |
| overlap | archive | T40 | +1.177 pp | +33.956 pp | -9.960 pp | -67.32 | — | +10.421 pp |
| overlap | pointwise | T01 | -0.181 pp | +0.210 pp | +0.263 pp | +1.60 | -0.289 pp | -0.092 pp |
| overlap | pointwise | T24 | -0.487 pp | +0.399 pp | -1.292 pp | +207.72 | -0.459 pp | -0.015 pp |
| overlap | pointwise | T28 | +0.080 pp | -0.109 pp | +0.139 pp | +2.89 | +0.472 pp | -0.157 pp |
| overlap | pointwise | T32 | -0.141 pp | -0.476 pp | +1.179 pp | +82.17 | +0.081 pp | -0.102 pp |
| overlap | pointwise | T40 | +0.181 pp | -0.436 pp | +0.189 pp | -112.40 | -0.003 pp | -0.182 pp |
| overlap | gaussian100 | T01 | +13.873 pp | +11.198 pp | +2.535 pp | -301.81 | +14.406 pp | +10.747 pp |
| overlap | gaussian100 | T24 | +18.017 pp | +23.139 pp | +12.601 pp | -1339.71 | +19.211 pp | +9.711 pp |
| overlap | gaussian100 | T28 | +0.261 pp | +21.718 pp | -12.963 pp | -55.40 | +0.905 pp | +14.150 pp |
| overlap | gaussian100 | T32 | +9.311 pp | +10.846 pp | -10.372 pp | +210.79 | +9.754 pp | +11.887 pp |
| overlap | gaussian100 | T40 | +15.398 pp | +31.072 pp | +7.738 pp | -608.35 | +18.987 pp | +10.365 pp |
| overlap | gaussian50 | T01 | +7.492 pp | +4.113 pp | +5.830 pp | -297.05 | +7.510 pp | +4.620 pp |
| overlap | gaussian50 | T24 | +5.520 pp | +8.143 pp | +3.010 pp | -548.98 | +5.529 pp | +5.113 pp |
| overlap | gaussian50 | T28 | -2.774 pp | +7.171 pp | -7.036 pp | +1.31 | -1.394 pp | +7.187 pp |
| overlap | gaussian50 | T32 | +3.469 pp | +4.830 pp | -5.764 pp | -27.94 | +2.410 pp | +5.626 pp |
| overlap | gaussian50 | T40 | +12.265 pp | +5.856 pp | +8.889 pp | -427.21 | +14.426 pp | +3.427 pp |
| overlap | uniform | T01 | +3.906 pp | +2.363 pp | +3.288 pp | -79.34 | +4.185 pp | +2.317 pp |
| overlap | uniform | T24 | +2.066 pp | +1.649 pp | +2.426 pp | -156.45 | +2.102 pp | +2.777 pp |
| overlap | uniform | T28 | -1.993 pp | +3.746 pp | -4.158 pp | +8.83 | -0.720 pp | +3.792 pp |
| overlap | uniform | T32 | +1.515 pp | +2.445 pp | -3.806 pp | -59.06 | +0.539 pp | +2.915 pp |
| overlap | uniform | T40 | +7.680 pp | +1.924 pp | +6.038 pp | -304.66 | +9.591 pp | +1.374 pp |
| overlap | late | T01 | -0.377 pp | -0.183 pp | +0.452 pp | -1.57 | -0.580 pp | -0.089 pp |
| overlap | late | T24 | -0.391 pp | +0.074 pp | -0.808 pp | +206.83 | -0.383 pp | -0.085 pp |
| overlap | late | T28 | -0.071 pp | +0.011 pp | -0.093 pp | +2.89 | +0.196 pp | -0.165 pp |
| overlap | late | T32 | -0.063 pp | -0.310 pp | +0.920 pp | +122.99 | +0.132 pp | -0.167 pp |
| overlap | late | T40 | +0.170 pp | -0.448 pp | +0.157 pp | -7.98 | -0.111 pp | -0.225 pp |

[Source records](../experiments/five-spatial-head/results.json)

## Next decision

Defer · Freeze the contextual predictions. Test a learned gate that accepts proposed gap continuations according to alignment between the proposed tangent and native membrane ridge orientation. Restrict changes to a predetermined common set of candidate gaps. This isolates directional verification from unrestricted spatial expansion.

[Screened literature and proposals](../literature/representation/README.md) · [Screening decisions](../literature/representation/screening.json)

**Trigger absent** · [Does independent native intensity-gradient evidence distinguish genuine membrane interruptions from contextual response expansion? On independent fields, compare a gradient-conditioned readout with an equal-capacity pointwise control and spatially shuffled gradients at training-matched recall. Prespecify held-region Dice, longest omission and blinded anatomical adjudication of changed segments.](../literature/agenda.md#after-five-spatial-head)

Acquire independent lung TEM fields with calibrated native pixels and specimen-level separation. Prespecify gap eligibility, orientation scale, recall target, overlap support and handling of indeterminate segments. Obtain blinded anatomical review of the union of changed segments, including unmarked additions, with a common adjudication protocol. Existing images can establish feasibility only. Defer advancement until these prerequisites are met.

## Worklog

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:27 UTC · Evidence review · [Full entry](../cycles/journal.md#five-spatial-head-screening)

Original · Mean vs block 6 · Dice +2.578 pp · Longest omissions +165.05 nm.

### Assess Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:27 UTC · Investigator · [Full entry](../cycles/journal.md#five-spatial-head-assignment)

The controlled experiment asks a distinct question about the incremental information in neighboring frozen responses. The mean beat both constituents in all five regions, with overlap Dice of 52.304% versus 51.77% for the trainable split. Against block 6, Dice improved by 2.578 and 3.497 percentage points on original and overlap grids, while mean longest omission worsened by 165.052 and 71.335 nm. T01 and T28 lost recall twice. Directional correction shortened no regional omission on either grid. These failures motivate an ungated spatial test. The equal-capacity pointwise head, frozen mean, uniform stencil, both Gaussians and archived W+E provide adequate competing controls. The completed T24 pilot supports the forecast including the 1.5 margin. All four resource ceilings pass. Admit eight additional fits with identical pilot reuse.

### Spatial readout on frozen native logits

2026-12-17 · 22:27 UTC · Registration · [Full entry](../cycles/journal.md#five-spatial-head-registration)

The sole learned spatial primary will exceed every control in equal-region overlap Dice, beat the frozen mean in at least three regions and after every single-region deletion, improve original and matched-recall overlap Dice, and shorten overlap mean longest omission without reducing aggregate overlap precision or recall.

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:55 UTC · Measured result · [Full entry](../cycles/journal.md#five-spatial-head-result)

Original vs archive · Dice 50.7187% · +9.678 pp (+23.582% relative) · Longest miss -272.87 nm.

### Can a cutoff travel between acquisitions after centering each score field?

2026-12-17 · 22:55 UTC · Evidence review · [Full entry](../cycles/journal.md#five-field-centering-screening)

Repeated excess on both grids. Area ratios on overlap · T05 1.93×, T38 3.29×.

### Assess Can a cutoff travel between acquisitions after centering each score field?

2026-12-17 · 22:56 UTC · Investigator · [Full entry](../cycles/journal.md#five-field-centering-assignment)

The failure supports a distinct test of field-wide cutoff transfer. Both grids meet the count inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, yet T38 precision falls from 25.48% to 25.45%, T39 from 41.37% to 40.95% and T46 from 87.24% to 87.21%. The frozen late, opposite-shift and midrank controls address the relevant alternatives. Eligibility stands, but the controlled protocol requires 36 verified fold-specific training projection pairs. Their completed publication and ledger/hash verification are not established by the supplied release. Defer pending that evidence, without commissioning replacement projections.

### Do adjacent responses at two depths recover drawn membrane beyond pointwise mixing?

2026-12-17 · 22:56 UTC · Interpretation · [Full entry](../cycles/journal.md#five-spatial-head-interpretation)

Do not advance the spatial readout. The signed forecast failed seven criteria. Equal-region Dice was 0.507187 original and 0.521574 overlap. Candidate-minus-control Dice deltas (original, overlap) were frozen mean (+0.000246, −0.001464), equal-capacity pointwise (+0.000617, −0.001095), uniform (+0.019572, +0.026348), Gaussian 50 nm (+0.039544, +0.051945), Gaussian 100 nm (+0.103956, +0.113720) and archive (+0.096782, +0.085718). Corresponding overlap longest-omission deltas were +64.63, +36.40, −118.14, −259.97, −418.89 and −294.82 nm. Against the frozen mean, overlap precision fell 0.001712 and recall rose 0.001253. Only one of five regions gained Dice. Every single-region deletion retained a deficit. Original Dice and overlap recall passed their criteria.

### Spatial readout on frozen native logits · defer

2026-12-17 · 22:57 UTC · Literature review · [Full entry](../cycles/journal.md#five-spatial-head-followup)

The defensible hypothesis is that native ridge orientation selectively validates proposed membrane continuations beyond information already encoded in contextual responses. Orientation correlation and differential ridge models motivate this distinction. The strongest external counterevidence is reported improvement from probability maps alone (1506.05849v1). Locally, the previous spatial model lost overlap Dice against matched pointwise mixing even at training-matched recall, with longer omissions against the mean. Its advantage over fixed smoothing therefore fails to establish useful learned spatial integration.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:16 UTC · Evidence review · [Full entry](../cycles/journal.md#five-verified-centering-screening)

Reopened after the missing evidence was checked. Verified 36 training field and fold pairs and 144 map hashes before review.

### Assess Does median centering transfer with verified training projections?

2026-12-17 · 23:16 UTC · Investigator · [Full entry](../cycles/journal.md#five-verified-centering-assignment)

The controlled protocol tests a distinct question about field-wide cutoff transfer using frozen scores. Both grids satisfy the integer area inequalities for excess selection in T05 and T38 and deficient selection in T28, T44 and T46 across four distinct regions. T38 and T28 share pitch. Overlap improves Dice in all nine fields, but precision falls in T38, T39 and T46. The verified bank resolves the earlier deferral with 36 fold-specific training pairs and 144 hash-verified native maps, matched to ledger receipts and excluded-group parents. Frozen late, opposite shift and midrank adequately control baseline performance, shift direction and area equalization. Retain zero new fits or projections, 40 training cutoffs and all ten raw replay checks.

### Transfer a training cutoff between acquisitions

2026-12-17 · 23:16 UTC · Registration · [Full entry](../cycles/journal.md#five-verified-centering-registration)

Median subtraction, the sole primary, will strictly outperform all three controls on region-balanced overlap Dice. Its gain over late will remain positive on the original grid and after each overlap region omission, without reducing overlap mean precision or recall or increasing mean longest omission.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:33 UTC · Measured result · [Full entry](../cycles/journal.md#five-verified-centering-result)

Original vs archive · Dice 51.1099% · +10.069 pp (+24.535% relative) · Longest miss -213.13 nm.

### Does median centering transfer with verified training projections?

2026-12-17 · 23:34 UTC · Interpretation · [Full entry](../cycles/journal.md#five-verified-centering-interpretation)

Close the forecast without retuning. Median subtraction produced small recognition gains over the frozen baseline but failed four prespecified requirements. Candidate minus control effects below give Dice, precision, recall and longest omission in nm, respectively.

Overlap grid
Frozen baseline +0.00651, +0.00643, −0.02190, +73.48
Opposite shift +0.02593, +0.01728, −0.04422, +112.42
Midrank −0.00165, +0.07022, −0.11111, +139.45

Original grid
Frozen baseline +0.00416, +0.00259, −0.02524, +49.41
Opposite shift +0.01986, +0.01549, −0.05402, +112.00
Midrank −0.00517, +0.07294, −0.11777, +173.04

Separately, against the archive, overlap effects were +0.09369, +0.16562, +0.01244, −285.97. Original effects were +0.10069, +0.20001, −0.00524, −213.13.

### Transfer a training cutoff between acquisitions · propose

2026-12-17 · 23:35 UTC · Literature review · [Full entry](../cycles/journal.md#five-verified-centering-followup)

Hypothesis: changing surrounding membrane representation alone can suppress recognition of an unchanged drawn membrane through a field-wide percentile cutoff. Joint score mass determines threshold-dependent confusion counts (2611.14279v1). Systematic drawing preferences can distort apparent class proportions (2111.13410v3). Neither abstract establishes this mechanism in lung TEM.

## Related questions

- [Can one head use two depths without losing T40?](five-split-depth.md)
- [Do opposing tips recover more marked membrane than intensity alone?](five-directional-gaps.md)
- [How much work does an independent pairing cost?](depth-pair-cost.md)
- [Does the complete two-head training comparison fit its allowance?](spatial-head-cost.md)
- [Can a cutoff travel between acquisitions after centering each score field?](five-field-centering.md)
- [Does median centering transfer with verified training projections?](five-verified-centering.md)
