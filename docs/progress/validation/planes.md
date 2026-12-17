# Withholding real NOMAD SBF-SEM planes

**A source-only prediction was possible on all six folds.** For each of S26–S30, all three forecasts had a median absolute edge discrepancy of 49 nm against opposing intensity gradients on their respective measurable stations. Nearest-plane propagation reached the most stations. On S31, propagation also had the highest overlap with the drawing, though Dice was only 0.0272. These are exploratory results for a simple dark-band detector and a single stack. The gradients can belong to other structures.

## Interior predictions

There were 47,520 fixed stations across five targets. The evaluator found opposing gradients at 43,394. Coverage below is the share of those gradient pairs that also had an unambiguous predicted band. Errors are medians in nm on each method's own support. “Intercept” measures width along the sampling line. It can change with orientation.

| Held face | Gradient pairs | Cubic paired | Cubic coverage | Cubic edge | Cubic intercept | All methods paired | Cubic / linear / nearest / image-only edge on shared stations |
|---|---:|---:|---:|---:|---:|---:|---|
| S26 | 8,682 | 2,075 | 23.9% | 49 | 56 | 217 | 42 / 42 / 42 / 28 |
| S27 | 8,682 | 1,190 | 13.7% | 49 | 56 | 225 | 42 / 42 / 42 / 24.5 |
| S28 | 8,719 | 1,270 | 14.6% | 49 | 56 | 258 | 42 / 42 / 42 / 21 |
| S29 | 8,600 | 1,138 | 13.2% | 49 | 49 | 224 | 42 / 42 / 42 / 21 |
| S30 | 8,711 | 1,952 | 22.4% | 49 | 56 | 211 | 49 / 49 / 49 / 28 |

| Method | Paired stations | Coverage | Consecutive triples | Gradient dropouts with predicted flanks | Of these, spanned |
|---|---:|---:|---:|---:|---:|
| Cubic | 7,625 | 17.6% | 552 | 127 | 39 |
| Linear | 4,690 | 10.8% | 241 | 49 | 16 |
| Nearest | 11,868 | 27.3% | 1,178 | 281 | 101 |
| Image-only after reveal | 12,281 | 28.3% | 1,235 | 291 | 93 |

Only 1,135 gradient pairs (2.6%) had support from all four methods. Each fold had just 3–11 shared consecutive triples. The [fold results](planes.json) include tangent and curvature discrepancies from those local triples and counts on each method's wider support. The per-method dropout counts in the JSON always refer to that method's own flanks. In 3,341 cases the central gradient pair was missing between measurable neighbors. A predicted band at all three stations can span a weak image signal. It cannot establish a false bridge. Missing annotations preclude anatomical interruption, bridge, boundary and thickness error rates on the interior faces. Neighboring stations and folds share data.

## S31 extrapolation

The nine tiles contained 15,667 marked pixels from the existing 0031 drawing. Reaching more marked pixels by extrapolating came with a large increase in predicted foreground. The cubic mask covered 32.2% of the sampled area, while the drawing covered 0.66%.

| Method | Predicted pixels | Intersection | Precision | Recall | Dice |
|---|---:|---:|---:|---:|---:|
| Cubic endpoint tangent | 760,503 | 5,503 | 0.0072 | 0.3512 | 0.0142 |
| Linear extension | 624,724 | 5,065 | 0.0081 | 0.3233 | 0.0158 |
| Nearest | 176,572 | 2,618 | 0.0148 | 0.1671 | 0.0272 |
| Image-only after reveal | 178,746 | 2,255 | 0.0126 | 0.1439 | 0.0232 |

The drawing is an existing exposed reference. Scores compare marked pixels within the sampled field. They do not determine whether every unmarked pixel represents background.

## Protocol and replay

1. Run `python -m microscopy.validation.planes` from the repository root with the microscopy environment and the imported NOMAD NeXus files. Each fold runs in a fresh interpreter that loads the other six unmarked faces. A held face can serve as context in a different fold. No fitted state crosses folds. The input reader checks the pinned file digests.
2. Register retained faces by high-pass translation correlation on a fourfold stride. Infer the missing frame's shift by averaging its two neighbors or extending the last increment for S31. Any difference from the unobserved true shift contributes to error. The grid centers lie at the centers of the nine equal subdivisions of the frame. Each 512 × 512 tile has 48 pixels of extra source context. Scoring covers 2,359,296 native pixels per face (12.50%).
3. Detect local dark contrast above the 92.5th percentile using the existing 12 and 60 nm Gaussian scales. Compute the repository's signed distance field per retained mask. Evaluate shape-preserving cubic interpolation at the missing index, the linear midpoint, or the preceding plane. For S31 extend the cubic endpoint tangent or last linear slope one interval, or copy S30. Take nonpositive distances as foreground. Equal-step plane indexing makes these predictions identical under uniform 50 or 70 nm spacing.
4. Write packed masks, source lists, offsets and hashes under `.nomad/microscopy-validation/withheld/`. The evaluator verifies all six before revealing any held images. It then saves the target-only dark mask before accessing the S31 drawing. The JSON carries the joint receipt and artifact digests. This separation is implemented by the runner and its tests, without operating-system isolation.
5. Score 9,504 horizontal and vertical stations per face with 57-pixel profiles at 7 nm per pixel. A prediction requires a single interior run centered within 60 nm of the station. The independent image measurement uses the repository's opposing-gradient rule (15–200 nm separation). Edge error pools the two absolute edge differences. Local tangent and signed curvature use centered differences of band midpoints at 49 nm intervals. Consecutive detections can switch structures. The image-only control uses the same held pixels as the gradient reference and has an inherent advantage.

Run `python -m pytest -q microscopy/validation/test_planes.py` to test exclusion, alignment, corruption handling, stationary bands and measurement support. No drawing-derived traces or live trial state enter the workflow.
