# What the existing images tell us

## Brightness · The effect depends on the feature set

The original local brightness change helped the native model slightly in five development searches and reduced recall in all five. In the one eligible joint search the effect reversed. **The T40 rows are the direct comparison** because the two models used the same four development regions. The remaining searches cannot tell us how brightness would affect the joint model there.

W uses pixel intensity and local image statistics at physical radii up to 500 nm. W+E adds the frozen encoder. The change adds a channel standardized within a 500 nm half-width window. Both methods retain their original channels. A control adds an equally sized channel standardized over the whole image.

| Region excluded | Parent | Parent Dice | Local Dice | Dice change, points | Relative Dice change | Precision change, points | Recall change, points |
|---|---|---:|---:|---:|---:|---:|---:|
| T01 | W | 17.051% | 17.774% | +0.724 | +4.243% | +0.821 | −3.257 |
| T24 | W | 12.781% | 12.851% | +0.070 | +0.548% | +0.092 | −2.178 |
| T28 | W | 16.867% | 17.060% | +0.193 | +1.146% | +0.201 | −0.387 |
| T32 | W | 18.257% | 18.337% | +0.080 | +0.440% | +0.056 | −0.005 |
| T40 | W | 13.647% | 14.032% | +0.385 | +2.820% | +0.287 | −0.073 |
| T40 | W+E | 37.211% | 37.175% | −0.036 | −0.097% | −0.075 | +0.069 |

The [original training receipts](../../../../artifacts/reports/inner01/inner-receipts.json) and [paired assessments](../../../../artifacts/reports/inner01/assessment-evidence.json) cover nine images used repeatedly. Average fields within each region and weight the four development regions equally. Divide the paired Dice difference by the unrounded parent mean for the relative percentage. Differences are calculated before rounding.

### Does resilience to low contrast explain the result?

The [contrast probe](../../../../artifacts/reports/inner01/contrast-evidence.json) held the trained models, thresholds and original low-contrast reference sites fixed. It compared local against **global standardization** here. The outcome is the fraction of faint sites reached at 2% selected area. Retention is the local advantage after halving contrast minus its advantage on untouched images.

| Region excluded | Parent | Faint-site advantage, points | Change in that advantage after halving contrast, points |
|---|---|---:|---:|
| T01 | W | +2.018 | +3.109 |
| T24 | W | +1.450 | −2.154 |
| T28 | W | +3.962 | +3.657 |
| T32 | W | +2.032 | +5.261 |
| T40 | W | +2.212 | +3.224 |
| T40 | W+E | −0.016 | −0.844 |

The T24 result challenges a general explanation based on contrast resilience. The T40 pair raises a more specific question. Does changing only an extra native channel leave an important source of variation untouched inside the image representation? The original experiment cannot distinguish redundancy from a mismatch at encoder input.

## Sampling · Digital coarsening rarely isolated a grid effect

The [sampling probe](../../../../artifacts/reports/inner01/sampling-evidence.json) compared W+E with E on images acquired at 3.377 nm per pixel. The same field was area averaged to about 5.510 nm per pixel, then also mapped back to the original grid. Each entry below is the change in the W+E advantage over E relative to the unchanged field.

| Region excluded | Validation region | Coarse change, Dice points | Round-trip change, Dice points | Interpretation |
|---|---|---:|---:|---|
| T24 | T40 | −0.540 | −0.508 | Loss persisted after restoring the grid |
| T40 | T01 | −0.447 | +0.742 | Loss limited to the coarse grid |
| T40 | T24 | −2.458 | −1.508 | Loss persisted after restoring the grid |

These are all three negative coarse effects among 12 regional comparisons. In the other nine, W+E retained or increased its advantage. Only one comparison implicated the working grid alone. No search met the requirement of two distinct regions for a pitch refit. Coarsening the same pixels cannot reproduce all the differences between microscope acquisitions.

The results support separate questions about acquisition appearance, representation and lost image detail. They provide no patient-level inference. Repeated appearances of a field do not create new tissue samples.
