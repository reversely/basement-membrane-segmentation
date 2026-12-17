# Did overlap move the seam?

[Research thread](../../threads/moving-seam.md) · [Protocol](protocol.md) · [Registered inputs](registration.json) · [Results](results.json)

The old jump fell and a new jump appeared halfway between the original joins. Their combined excess declined 12.98%. Every validation field showed partial redistribution. The simple seam-repair explanation failed.

T28 excluded · 4 development regions · 8 matched fields · draw offset 0. No additional fitting, prediction or drawing access.

![Score and grayscale jumps at each token phase](phases.svg)

The chart shows the raw differences. The tables below subtract each map’s mean jump at the other token phases. Each axis is weighted equally within a field, fields equally within a region, and regions equally overall.

## Original and added joins

| Unit | Original join | Added join | Sum of excesses | Reduction | Interpretation |
| --- | --- | --- | --- | --- | --- |
| T01 | 3.227 → 1.426 | -0.012 → 1.504 | 3.215 → 2.930 | 8.85% | partly redistributed |
| T24 | 2.567 → 1.051 | -0.011 → 1.110 | 2.555 → 2.161 | 15.45% | partly redistributed |
| T32 | 2.842 → 1.225 | 0.000 → 1.175 | 2.842 → 2.400 | 15.56% | partly redistributed |
| T40 | 3.288 → 1.454 | -0.005 → 1.407 | 3.283 → 2.860 | 12.86% | partly redistributed |
| Mean | 2.981 → 1.289 | -0.007 → 1.299 | 2.974 → 2.588 | 12.98% | partly redistributed |

## Fields and axes

| Unit | Original join | Added join | Sum of excesses | Reduction | Interpretation |
| --- | --- | --- | --- | --- | --- |
| T05 | 3.422 → 1.467 | -0.009 → 1.665 | 3.413 → 3.133 | 8.20% | partly redistributed |
| T11 | 3.789 → 1.731 | -0.013 → 1.592 | 3.776 → 3.323 | 11.98% | partly redistributed |
| T17 | 2.469 → 1.080 | -0.014 → 1.255 | 2.455 → 2.335 | 4.92% | partly redistributed |
| T26 | 2.567 → 1.051 | -0.011 → 1.110 | 2.555 → 2.161 | 15.45% | partly redistributed |
| T38 | 2.546 → 1.097 | 0.006 → 1.156 | 2.552 → 2.253 | 11.74% | partly redistributed |
| T39 | 3.138 → 1.354 | -0.006 → 1.194 | 3.132 → 2.548 | 18.67% | partly redistributed |
| T44 | 3.386 → 1.470 | -0.003 → 1.413 | 3.383 → 2.884 | 14.75% | partly redistributed |
| T46 | 3.189 → 1.437 | -0.007 → 1.400 | 3.182 → 2.837 | 10.86% | partly redistributed |
| y axis | 2.799 → 1.185 | -0.011 → 1.188 | 2.788 → 2.373 | 14.90% | partly redistributed |
| x axis | 3.163 → 1.393 | -0.003 → 1.410 | 3.159 → 2.803 | 11.28% | partly redistributed |

## Controls

The clean image has excesses of +0.017 and +0.032 against a mean jump of 7.601 grayscale levels. These values are in different units from the logits.

**Exploratory comparison after registration** · The reference jump fell from 0.205 to 0.177 logits (13.78%). The sum of both excesses fell 12.98%. A general reduction in score variation is also compatible with these observations. This comparison cannot tell which tile supplied the more accurate prediction.

## Existing segmentation evidence

These are the original first-draw changes in percentage points. The earlier seam bands span more pixels than the adjacent pairs used here.

| Area | Dice | Precision | Recall | Route preference |
| --- | --- | --- | --- | --- |
| Whole | +2.07 | +2.72 | +1.29 | -1.18 |
| Seam | +2.04 | +2.92 | +0.52 | -1.57 |
| Interior | +2.05 | +2.56 | +1.62 | +0.18 |

## Mean absolute jumps by position

| Position (px) | Original logits | Overlap logits | Grayscale levels |
| --- | --- | --- | --- |
| 0 | 3.185611 | 1.465521 | 7.618334 |
| 14 | 0.205604 | 0.181947 | 7.620824 |
| 28 | 0.227544 | 0.182499 | 7.574861 |
| 42 | 0.189371 | 0.173411 | 7.599327 |
| 56 | 0.219869 | 0.176698 | 7.602834 |
| 70 | 0.199739 | 0.172304 | 7.620770 |
| 84 | 0.219710 | 0.177014 | 7.594368 |
| 98 | 0.190735 | 0.171786 | 7.585091 |
| 112 | 0.197754 | 1.475521 | 7.633082 |
| 126 | 0.202724 | 0.179730 | 7.631570 |
| 140 | 0.197101 | 0.179948 | 7.634322 |
| 154 | 0.193425 | 0.172242 | 7.593664 |
| 168 | 0.210419 | 0.176396 | 7.606710 |
| 182 | 0.190353 | 0.174999 | 7.595052 |
| 196 | 0.224289 | 0.180123 | 7.565957 |
| 210 | 0.196257 | 0.173038 | 7.595300 |

## What remains unresolved

Separate location-specific reliability from the general reduction in score variation. A smoother output does not establish better route choice.

Registration `112834aefcdcada45cdb709fdeaf64efe59a311c35e552e155fa57d4e18a4316`

Measurement `5656a9ff75ec0baf5d134aabe40c531e34eb1b64c04788e11a949405f7b36071`
