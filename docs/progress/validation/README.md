# TEM reconstruction and acquisition validation

[Open reconstruction](http://127.0.0.1:8767/?workspace=reconstruction) · [Investigation desk](../../INVESTIGATION_DESK.md) · [Research question](../../INTERPLANE.md)

These experiments test when sectioning or sparse reconstruction can change apparent morphology. They do not establish correspondence between independent NOMAD modalities. They have no role in fitting or scoring the protected segmentation objective.

## What happened to the opening?

In the simulated TEM exposure, a **40 nm aperture left no central contrast in 200 of 1,000 placements at 50 nm spacing and 428 at 70 nm**. The same instrument and specimen can also make the opening look more pronounced. The direction depends on where the planes fall.

| Opening / spacing (nm) | Direct transmission | Sparse range | Matched intact sheet | Below half the direct contrast |
|---|---:|---:|---:|---:|
| 40 / 50 | 69.91% | 49.66–74.80% | 200 | 200 |
| 40 / 70 | 69.91% | 49.66–79.66% | 428 | 428 |
| 80 / 50 | 93.24% | 73.47–91.58% | 0 | 0 |
| 80 / 70 | 93.24% | 70.96–93.24% | 0 | 28 |
| 120 / 50 | 93.24% | 88.16–93.24% | 0 | 0 |
| 120 / 70 | 93.24% | 78.65–93.24% | 0 | 0 |

Each row uses 1,000 midpoint phases, seven 7 nm lateral grids, zero tilt, a 50 nm sheet and a centred 70 nm slab. The observable is expected centre-pixel flux divided by incident flux. Contrast is the difference from the intact sheet (49.65853% transmission). Matching uses absolute tolerance 10⁻¹⁰. This is an idealized signal test without detection thresholds. The [sweep](../../../microscopy/validation/aperture.py) caches helical path weights through the detector's full truncated PSF. Tests compare the cached response with full images at several phases. [Numerical results](aperture.json)

The [geometric controls](sparse.md) independently test support at six angles, seven membrane forms, gaps and thresholded topology. All 12 extent checks passed. With signed-distance interpolation, **428 and 464** of the 40 nm cases produced connected paths across the opening. That statistic concerns mask connectivity. The TEM table measures transmission after interpolating attenuation.

## Image formation

The [forward model](../../../microscopy/validation/tem.py) implements the stained, thick-specimen amplitude-contrast approximation of [Wan et al., Eqs. 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5773259/). It integrates nonnegative linear attenuation along the beam with midpoint quadrature and trilinear sampling. It indexes detector rays by the exit point, inverts convergence and twist to find the entrance, rotates the specimen around Y and accounts for arc length. Vacuum surrounds the finite rectangular object. The tilted bounding box sets the entrance and exit planes. Relative transmission is exp(−∫ Ku ds).

We chose 0.00005 rad/nm twist and 0.00004/nm convergence for a small-distortion sensitivity run. The implementation limits convergence times path length to 0.1. These are assumed rates. A 2 nm Gaussian PSF precedes integration over 2 × 2 subpixels in intensity space. Optional Poisson sampling uses 2,000 incident electrons per pixel and recorded seeds. The PSF, detector and dose are illustrative extensions. We did not model radiation warping, wave interference, multiple scattering, measured contrast transfer, energy dependence or exposure-specific calibration. This is an independent implementation of part of ET-SPEC.

The [paired bench](../../../microscopy/validation/bench.py) compares a direct grid and seven sparsely sampled planes resliced into 35 two-nm layers. For phantoms the background and membrane coefficients are 0.001 and 0.010 per nm. An 80 nm opening and centred sampling are used in the [54 exposures compared in pairs](bench.json) at −15°, 0° and +15°. The desk also allows phase and diameter changes. Display windows are shared between panels. The difference image uses rounded 8-bit intensities. Profiles and reported metrics use the simulation before display mapping.

For real data we assume darker values indicate more stain. Multiply 1 plus the inverted standardized intensity clipped as a sum to [0,4] by 0.004 per nm. The [independent mouse lung volume](dense.md) uses whole-crop statistics for this paired simulation only. On that field the mean absolute transmission difference at normal incidence was 0.725 and 0.797 percentage points for the two steps. For NOMAD we standardize each released face and estimate adjacent integer translations by high-pass cross-correlation anchored on S28. The fixed projection field is centred at S28 crop pixel (527,722). NOMAD panels compare two assumptions in opposite orders, so their 0° mean absolute difference of 0.797 percentage points describes one sensitivity test. No stain calibration or spatially paired TEM exists here.

## Experimental withheld TEM

Each of the two [IMOD tutorial](https://bio3d.colorado.edu/imod/doc/etomoTutorial.html) stacks BBa and BBb contains 64 measured images. We independently withheld the five angles nearest −39°, −19°, 1°, 21° and 41° on each axis. The [runner](../../../microscopy/validation/tilt.py) saves both complete prediction archives before opening target pixels for scoring. It checks their SHA-256 digests before comparison. Source archive verification and reading angle metadata precede fitting. This is a programmed split, with no external access barrier.

| Predictor | BBa mean r | BBb mean r |
|---|---:|---:|
| A · central section | 0.398 | 0.405 |
| B · negative straight optical depth | 0.740 | 0.804 |
| C · exponential transmission | 0.745 | 0.805 |
| D · Gaussian blur and pixel integration | 0.754 | 0.813 |
| E · helical beam expectation | 0.748 | 0.798 |
| E · one noisy draw | 0.671 | 0.707 |
| Nearest measured view | 0.790 | 0.846 |
| Linear interpolation of measured views | 0.804 | 0.859 |

Finite projection captured substantially more structure than the central section. **Interpolating neighboring measurements gave the strongest correlations on both axes.** These nearby views bracket targets by about 2° on each side. Added independent noise reduces repeatability even for a plausible noise law. These ten comparisons cannot isolate the instrument response from alignment and reconstruction error.

- Use header angles, −12.5° image rotation and fourfold area binning to 4.036 nm. Fit cumulative adjacent translations on retained views only. Interpolate the missing translations in angle. No target-based registration adjustment enters the score.
- Use a per-training-view 99th percentile intensity reference, negative log, cosine-squared windowed ramp and trapezoidal angular backprojection. Restore an approximate DC component from the near-normal training view and clip negative attenuation. The assumed reconstruction grid is 61 × 113 × 193 in ZYX. The two axes share neither reconstructions nor alignments.
- Score an 81 × 81 central field with Pearson correlation. The [per-view results](tilt.json) also include Hann-windowed Fourier correlations over (0,0.1], (0.1,0.25] and (0.25,0.5] cycles per binned pixel. These descriptive bands omit the noise compensation of [Cardone et al.](https://pubmed.ncbi.nlm.nih.gov/15964766/). Correlation alone cannot verify absolute gain or dose.

## Independent checks

- [Synthetic reconstruction](recovery.json) used a smooth folded wall and three 9 nm markers. A noise-free 1 nm grid, 0.6 nm blur, known alignment and 4° increments gave 3D gradient cosines of 0.978, 0.887 and 0.755 at ±88°, ±60° and ±40°. The central profile cosine stayed above 0.98. The marker centres stayed within 0.051 nm using local half-peak centroids in known 11-voxel windows. This measures localization under ideal alignment with known search regions. Angular coverage and view count changed together.
- [Withheld SBF-SEM faces](planes.md) used six independent folds. Interior edge discrepancy against image gradients was 49 nm for all three forecasts on their respective supports. Cubic coverage was 17.6%. The S31 nearest-plane Dice of 0.0272 was the largest against the sampled drawing. Anatomical thickness, false bridges and interruptions require additional annotation.
- [Dense transfer](dense.md) tested seven-plane degradation against 20 excluded native slices of one 8 nm mouse lung crop. The reference features were thresholded darkness and strong gradients. Neither identifies basement membrane specifically.

## Replay

From the repository root use the microscopy lockfile. The [dense data instructions](dense.md) fetch the small eFIB-SEM crop. The [plane replay](planes.md) requires the local NOMAD files. The IMOD runner verifies a roughly 203 MB download. Omit its download flag for cached runs. Raw data and locked predictions remain under `.nomad`.

```powershell
uv run --project microscopy --locked python -m microscopy.validation.sparse
uv run --project microscopy --locked python -m microscopy.validation.aperture
uv run --project microscopy --locked python -m microscopy.validation.bench
uv run --project microscopy --locked python -m microscopy.validation.recovery
uv run --project microscopy --locked python -m microscopy.validation.planes
uv run --project microscopy --locked python -m microscopy.validation.tilt --download
uv run --project microscopy --locked python -m pytest -q microscopy/validation
```
