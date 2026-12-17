# Sparse acquisition and known membrane geometry

**A 40 nm aperture disappeared in 428 of 1,000 reconstructed sections at 50 nm spacing and 464 at 70 nm.** On this centred grid, the original seven planes missed the aperture in 200 and 428 cases respectively. The remaining 228 and 36 false bridges arose after sampling. Mean projected Dice still reached 0.960 and 0.946.

These are deterministic counts over offsets of synthetic, perfectly labelled anatomy. Both axial spacings are hypotheses. The comparisons isolate geometry and sampling. No tissue, stain, electron optics, noise, registration fitting or segmentation model enters this experiment.

## Interruption recovery

We placed the same circular aperture at 1,000 equally spaced midpoint offsets over one axial interval. A 70 nm slab was always centred on it. The table gives the fraction of membrane missing on the central ray. The 1D control integrates piecewise-linear interpolation of seven binary observations exactly. The signed-distance field (SDF) uses all pixels of each sampled face. Results below use a 7 nm grid with a sample at the aperture centre in x and y.

| Diameter (nm) | Step (nm) | All planes missed | True fraction | Linear 1D range | SDF range | SDF bridges per 1,000 |
|---:|---:|---:|---:|---:|---:|---:|
| 40 | 50 | 20.0% | 57.1% | 0–65.0% | 0–62.9% | 428 |
| 40 | 70 | 42.8% | 57.1% | 0–75.0% | 0–85.7% | 464 |
| 80 | 50 | 0% | 100% | 62.2–97.1% | 80.0–100% | 0 |
| 80 | 70 | 0% | 100% | 56.6–100% | 57.1–100% | 0 |
| 120 | 50 | 0% | 100% | 91.1–100% | 100% | 0 |
| 120 | 70 | 0% | 100% | 73.0–100% | 100% | 0 |

The continuous probability of a central miss under a uniform offset is max(0, 1 − diameter / step), or 42.857% for 40/70. The 42.8% in the table is the actual grid count. The direct 2D projection uses the exact circular chord at each y, clipped to the slab, within a 50 nm sheet. Each output covers 21 × 21 pixels at 7 nm pitch. A bridge requires an eight-connected foreground path from top to bottom across a true break in the direct projection. Foreground requires at least 50% occupancy. At this threshold the direct 40 nm case has three completely clear rows.

We repeated the experiment after shifting both lateral coordinates by 3.5 nm, keeping the output physically centred. For a second reconstruction control we interpolated sampled binary occupancy trilinearly, using the same 35 slab midpoints as for the SDF. The SDF instead interpolates the signed distance, takes its zero level at each midpoint, then averages the resulting binary values.

| 40 nm aperture | Step (nm) | No sampled opening | Occupancy bridges | SDF bridges |
|---|---:|---:|---:|---:|
| Centred | 50 | 200 | 200 | 428 |
| Centred | 70 | 428 | 428 | 464 |
| Half-pixel shift | 50 | 212 | 212 | 612 |
| Half-pixel shift | 70 | 438 | 438 | 514 |

Every count above has denominator 1,000. Neither method bridged the 80 or 120 nm openings at either lateral position. A preserved break can still have the wrong contour. For example the centred 120 nm case at 70 nm spacing had perfect SDF central-ray recovery and mean projected Dice of 0.867. A minimum detectable diameter would require finer diameter and pose sweeps plus a stated detection criterion.

## Analytical check of the projection engine

For a 50 nm flat sheet, the predicted support is 50 / cos θ + h |tan θ| nm for a slab of thickness h. We measured every projected pixel with any occupancy. Transverse pitch and quadrature step were both 0.25 nm. The tolerance allows one pixel of extent quantization plus 0.25 |tan θ| nm for the omitted half-steps at the two slab ends when h is positive. All 12 checks passed.

| Angle | Thin expected (nm) | Thin observed | 70 nm expected | 70 nm observed | 70 nm majority width |
|---:|---:|---:|---:|---:|---:|
| 0° | 50.00 | 50.25 | 50.00 | 50.25 | 50.25 |
| 15° | 51.76 | 51.75 | 70.52 | 70.25 | 51.75 |
| 30° | 57.74 | 57.75 | 98.15 | 98.25 | 57.75 |
| 45° | 70.71 | 70.75 | 140.71 | 140.25 | 70.75 |
| 60° | 100.00 | 100.25 | 221.24 | 220.75 | 100.25 |
| 75° | 193.19 | 193.25 | 454.43 | 453.25 | 194.25 |

The final column uses the 50% occupancy threshold. At high angles, using this width as a measure of full support would greatly underestimate the projected extent.

## Seven known structures

The [runner](../../../microscopy/validation/sparse.py) evaluates continuous membership directly at 0.5 nm slab midpoints or at the thin section. Independently, it samples seven 7 nm lateral grids, reconstructs each stack with [the reference operator](../../../microscopy/virtual_section.py), and projects at 2 nm slab steps. Both branches use identical 121 × 161 output grids with 2 nm pixels. We tested 0° and 30° views with thin and 70 nm sections at both spacings. All 56 comparisons had complete spatial support.

This slice of the results uses the 30° view and 70 nm section at a single centred offset. Width error averages absolute differences across rows with one interior run in both masks. Paired values give 50 then 70 nm axial spacing.

| Structure | Known parameter | Eligible rows of 121 | Mean absolute width error (nm) | Rows with different run counts |
|---|---|---:|---:|---:|
| Flat | 50 nm thickness | 121 | 0 / 0 | 0 / 0 |
| Inclined | Normal rotated 30° | 121 | 8 / 4 | 0 / 0 |
| Curved | 350 nm radius | 121 | 2 / 2 | 0 / 0 |
| Folded | Continuous U with 65 nm bend radius | 25 | 4.32 / 4.80 | 1 / 1 |
| Perforated | 80 nm aperture | 82 | 0.10 / 0.10 | 6 / 4 |
| Thickened | 90 nm peak, 50 nm baseline | 121 | 2.25 / 1.85 | 0 / 0 |
| Adjacent | 21 nm clear gap | 0 | Excluded | 0 / 0 |

The continuous fold produced two central runs even in the direct projection. For a separate thin, perpendicular cut through adjacent sheets, gaps of 2, 4 and 6 nm remained separable in 8, 16 and 24 of 28 lateral offsets. Gaps of 7, 10, 14 and 21 nm remained separable in all 28. These bounds assume the tested orientation and ideal labels.

## Reproduction and numerical checks

From the repository root, run

```sh
uv run --project microscopy --locked python -m microscopy.validation.sparse
uv run --project microscopy --locked python -m pytest -q microscopy/validation/test_sparse.py
```

Append `--output <directory>` to the first command to write a separate replay. The [summary](sparse.json) records package versions, source hashes, all 56 comparisons and hashes for the [12 phase tables](sparse/). Hashes normalize line endings. The tests check the committed receipt and independently integrate all 6,000 linear reference rays with trapezoids split at observed planes.

A numerical cross-check compares the reference projector with the harness renderer. At 10.5 nm depth the occupancy arrays agreed to 10⁻⁶. At 10 nm, one of 3,381 pixels differed by 2/35 because coordinate arithmetic changed the sign at two signed distances within 10⁻¹² nm of zero. Both thresholded masks agreed. The test checks the sign changes at every differing pixel. The sweep consistently uses the reference operator.
