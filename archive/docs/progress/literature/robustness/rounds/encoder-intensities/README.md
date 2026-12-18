# Can changing the encoder input recover faint membrane?

**Decision before fitting.** Test [encoder alignment](../../../../experiments/encoder-alignment/protocol.md) against both unchanged W+E and a linear intensity control. A contrast reduction hurt Dice and faint-site reach together in two of the four development regions. The earlier extra brightness channel left the encoder input untouched. It cannot answer this question.

[Review brief](brief.json) · [Registered protocol](protocol.md) · [Queries](queries.json) · [Registration](registration.json) · [Screening](screening.json) · [Findings](findings.json) · [Earlier review](../../README.md)

## What changed on the original fields?

W measures brightness and its local variation at four physical scales. E supplies frozen encoder features. The [six-arm comparison](../../../../threads/interaction.md) added one locally or globally standardized intensity channel alongside W, with and without E. Every comparison below uses the first training draw from the one complete search with T40 excluded. Fields are averaged within regions, then regions receive equal weight.

| Local channel added to | Parent Dice | New Dice | Change in points | Relative change | Regions gaining |
|---|---:|---:|---:|---:|---:|
| W | 13.647% | 14.032% | +0.385 | +2.820% | 4/4 |
| W+E | 37.211% | 37.175% | −0.036 | −0.097% | 1/4 |

The local gain shrank by 0.421 percentage points after adding E. The global channel behaved differently. Its effect went from −0.951 points on W to +0.066 on W+E, a change of +1.017 points. The joint global addition lost 1.35 points of recall. These six fits per fold describe an interaction between feature sets. They leave redundancy and altered calibration open as explanations.

## Does contrast sensitivity recur?

The last two columns use the [recorded contrast probe](../../../../../../artifacts/reports/inner01/contrast-evidence.json). The same fitted W+E model sees each original field again at half contrast about middle gray. Both branches receive that change. F measures reach on the faintest quarter of original reference sites within ±100 nm at 2% selected area. All changes are percentage points, computed before rounding.

| Validation region | Local gain on W | Local gain on W+E | Difference | Half contrast ΔDice on W+E | Half contrast ΔF on W+E |
|---|---:|---:|---:|---:|---:|
| T01 | +0.084 | −0.015 | −0.098 | −1.352 | −0.666 |
| T24 | +1.339 | −0.156 | −1.496 | −1.362 | −1.650 |
| T28 | +0.015 | +0.042 | +0.026 | +2.424 | −1.835 |
| T32 | +0.101 | −0.015 | −0.116 | +0.463 | +3.112 |

T01 and T24 each lost both measures. T28 gained Dice while missing more faint sites. T32 gained both on average, though T38 lost both and T39 gained both. The two T32 fields count as one region. This meets the [Phase 5 recurrence convention](../../../../../NOMAD_Phase_5.md) for investigating sensitivity in one search. The probe cannot identify acquisition drift or isolate the encoder. Changing the encoder alone is a new development experiment with its own registration, outside the original native-channel intervention.

## Can the proposed maps separate explanations?

For each validation field the [reference implementation](../../../../../../src/nomad_harness/intensity_reference.py) used only its split's three training regions to set the target. The affine map adjusts mean and standard deviation. The histogram map matches cumulative probability by gray-level midrank. These diagnostics come from applying each map to the original image without fitting. Distances sum absolute differences between cumulative distributions, in gray levels. Merged levels count occupied gray levels lost across the entire field.

| Field | Original distance | Affine distance | Histogram distance | Affine pixels clipped | Affine levels merged | Histogram levels merged |
|---|---:|---:|---:|---:|---:|---:|
| T05 | 13.219 | 3.913 | 0.346 | 5,605 | 16 | 34 |
| T11 | 19.576 | 5.945 | 0.277 | 0 | 55 | 59 |
| T17 | 8.263 | 5.977 | 0.338 | 201,693 | 31 | 46 |
| T26 | 7.144 | 3.263 | 0.295 | 48,593 | 29 | 42 |
| T28 | 12.618 | 6.687 | 0.360 | 0 | 44 | 68 |
| T38 | 9.920 | 8.735 | 0.324 | 27,784 | 39 | 65 |
| T39 | 13.004 | 7.698 | 0.343 | 104,797 | 68 | 74 |

The two maps differ on all seven fields. Histogram mapping brought each distribution closer and clipped zero pixels. It also merged more occupied levels on every field. Affine mapping clipped 4.81% of T17, yet even its unclipped T11 and T28 outputs lost levels through rounding. Inspect these fields separately if a gain coincides with clipping. A closer histogram alone says nothing about membrane recovery.

Reproduce the input diagnostics from the audited originals with the [real-field tests](../../../../../../tests/test_intensity_trial.py) using `interplane.cmd test -q -s tests/test_intensity_trial.py`. The [controlled trial](../../../../experiments/encoder-alignment/protocol.md) keeps W and all measurements on those originals, reuses verified W+E predictions and requires eight matched refits. Support for histogram shape requires better mean Dice **and** faint reach than both comparators. Report each trade-off even when this test fails. The [Phase 4 scoring rules](../../../../../NOMAD_Phase_4.md) and [training draw receipts](../../../../../../artifacts/reports/inner01/inner-receipts.json) fix the comparison.

## What did Valency return?

Four registered semantic queries covered PubMed, arXiv and bioRxiv. All 40 slots returned distinct provider IDs. Seven appeared in the earlier area review. Of the eight abstracts used below, six are new and two earlier background papers answer the narrower questions about relative contrast and object density. No selected study directly measures the effect of this change on lung TEM segmentation.

| Search receipt | Records | Included | Background | Excluded | Linked versions |
|---|---:|---:|---:|---:|---:|
| [Electron microscopy contrast](searches/em-contrast-correction.json) | 10 | 1 | 2 | 5 | 2 |
| [Object density](searches/microscopy-density.json) | 10 | 1 | 9 | 0 | 0 |
| [Histogram and linear scaling](searches/histogram-versus-linear.json) | 10 | 3 | 5 | 1 | 1 |
| [Clipping and quantization](searches/clipping-quantization.json) | 10 | 3 | 4 | 2 | 1 |
| **All** | **40** | **8** | **20** | **8** | **4** |

Background work lacked a comparable intervention or isolated endpoint. Exclusions addressed unrelated materials, tasks or image formation. Four earlier versions are linked to their corresponding records. The [screening log](screening.json) records every reason. Valency flagged missing DOI metadata in the scaling search and similar matches in the quantization search. Versioned preprint identifiers preserve the specific abstracts reviewed. Search rank carries no evidence weight.

### Why keep both controls?

- **Relative contrast can carry information.** [Kreinin et al.](https://doi.org/10.1093/mam/ozae098) reported that adaptive equalization can alter biological contrast in volume EM. They assessed image restoration. This supports measuring on unchanged originals and leaves the segmentation effect open.
- **Linear correction may suffice.** [Jacobsen et al.](https://doi.org/10.1016/j.zemedi.2018.11.004) saw better transfer after equalization in cerebellar MRI, with a different optimal linear adjustment per input. A [knee MRI preprint](https://arxiv.org/abs/2607.20028v2) found scaling and histogram methods both competitive, with much larger differences between datasets. A [FLAIR MRI preprint](https://arxiv.org/abs/2307.03827v1) favored a sequence-specific correction and an ensemble. None justifies tuning per image against validation drawings.
- **Mean scores can hide local losses.** [Mahbod et al.](https://doi.org/10.3390/diagnostics11060967) saw similar nuclei segmentation at 8 and 16 bits. [Pomarico et al.](https://arxiv.org/abs/2009.12570v1) reported substantial changes in some individual measurements after bit reduction or compression. The interventions and endpoints differ. Preserve both the field result and local faint-site result.
- **Tissue coverage can change the target.** [Sintorn et al.](https://doi.org/10.1111/j.1365-2818.2010.03415.x) found gradient information helped normalization when object density varied. [Dima et al.](https://doi.org/10.1002/cyto.a.21079) showed segmentation sensitivity to edge sharpness and cell geometry. In lung images a strong edge may belong to adjacent tissue. Neither study identifies the tissue causing a change here.

## When would tissue coverage deserve its own trial?

Only reopen this question if ordinary histogram mapping reduces distribution distance yet loses **both** Dice and faint reach to affine in at least two regions of the same search. Inspect clipping and merged levels first. The [conditional proposal](findings.json) would compare weighting gray levels by the local gradient against the same weights displaced across each unchanged image. This tests whether spatial correspondence matters. Independent compartment measurements would still be needed to attribute the effect to tissue coverage. These are proposed controls inspired by the density study. They require a separate allocation and registration.
