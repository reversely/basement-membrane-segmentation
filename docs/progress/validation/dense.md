# Dense mouse lung transfer experiment

**Seven planes preserved more overlap in dark regions than in fine image gradients.** In one contiguous eFIB-SEM crop, increasing simulated plane spacing from 50 to 70 nm reduced overlap for both proxies. Signed distance interpolation recovered dark regions best. For strong gradients it trailed nearest-plane propagation at 7 nm lateral sampling.

These are exploratory image measurements. There is no expert membrane label in this experiment. We cannot infer a basement membrane thickness, interruption rate, clinical finding or physical TEM fidelity from these scores.

## Held-out native slices

Dice pooled over the same 20 native planes, with 352 × 352 pixels per plane. Larger values indicate better overlap. XY at 7 nm uses interpolation of 8 nm data. The 8 nm control preserves the native lateral grid.

| Proxy | XY nm | Z nm | Nearest Z | Linear mask | Signed distance |
|---|---:|---:|---:|---:|---:|
| Dark | 7 | 50 | 0.838 | 0.849 | 0.886 |
| Dark | 7 | 70 | 0.816 | 0.824 | 0.864 |
| Strong gradient | 7 | 50 | 0.606 | 0.609 | 0.598 |
| Strong gradient | 7 | 70 | 0.575 | 0.571 | 0.549 |
| Dark | 8 | 50 | 0.834 | 0.834 | 0.883 |
| Dark | 8 | 70 | 0.812 | 0.812 | 0.860 |
| Strong gradient | 8 | 50 | 0.605 | 0.605 | 0.605 |
| Strong gradient | 8 | 70 | 0.573 | 0.573 | 0.560 |

At 8 nm XY, thresholding the linearly interpolated binary mask at 0.5 selects the nearer face except at exact midpoints. None of the scored native slices lies on an exact midpoint.

## Virtual sections

Mean absolute error in occupied fraction, comparing each sparse result with a virtual section cut from all 64 native planes. Values are averaged equally over −15°, 0° and +15° at 7 nm sparse XY. Smaller is better. A value of 0.0203 means an average absolute difference of 2.03 percentage points.

| Proxy | Z nm | Thin linear | Thin signed distance | 70 nm linear | 70 nm signed distance |
|---|---:|---:|---:|---:|---:|
| Dark | 50 | 0.0410 | 0.0272 | 0.0266 | 0.0203 |
| Dark | 70 | 0.0460 | 0.0325 | 0.0391 | 0.0262 |
| Strong gradient | 50 | 0.0809 | 0.0768 | 0.0519 | 0.0519 |
| Strong gradient | 70 | 0.0916 | 0.0888 | 0.0699 | 0.0696 |

The dense and sparse sections deliberately share observations and the same section operator. They quantify differences under resampling. Slab averaging can hide local errors. The held-out slices above give a separate check against native image features. Uniform background contributes to the occupancy error, so the [full scores](dense.json) include positive counts, thresholded Dice and coverage. All comparisons had full geometric support.

## What was measured

1. Take one central 64 × 384 × 384 crop in ZYX order, starting at voxel (3840, 3456, 7424). Keep all nine adjacent tiles, including the low-contrast areas. The source is already aligned. There was no registration fitting or learning here.
2. Place seven faces at offsets −3 through +3 times either spacing around native index 32. Linearly resample intensities in Z and XY. The 7 nm grid adds no spatial resolution. This simulation omits the SBF-SEM interaction volume, detector response and additional noise.
3. Fix two thresholds from the central native XY observation common to both spacing arms. Dark pixels have intensity ≤ 33414. Strong gradients have magnitude ≥ 4.69844 intensity units per nm after XY Gaussian differentiation at σ = 8 nm. Both thresholds target the upper decile of their respective signals (negative intensity and gradient magnitude). Derivatives never cross slices.
4. Reconstruct the sparse masks with the repository [signed distance operator](../../../microscopy/virtual_section.py) and a linear mask control. Predict native labels from the zero contour or 0.5 occupancy threshold, with an additional nearest-Z control using bilinear XY sampling. Fix predictions for each proxy before constructing its dense reference. Exclude a 16-pixel XY border. Remove every native slice contributing even fractionally to either set of sparse inputs, then intersect the in-range held-out indices.
5. Use the same section function on the native signed distance field and both sparse fields. Center a 64 × 64 window at each tile center, 24 nm above index 32 along positive Z, with 8 nm output pixels and rotation around Y. Evaluate both a single cut and a 70 nm slab at 2 nm midpoint steps. Compare fractional occupancy directly and threshold at 0.5 for Dice.

This is a single aligned specimen crop. The tiles, slices and angles are correlated. Proxy selection followed exploratory inspection of image intensity statistics. Statistical generalization and claims about specific anatomical structures require independent specimens and annotations.

## Reproduction and attribution

CellMap Project Team, Aubrey Weigel and Wei-Ping Li, [Near-isotropic, aligned volume electron microscopy (eFIB-SEM) of mouse lung (jrc_mus-lung-2a)](https://doi.org/10.25378/janelia.32029575.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We cropped, resampled and thresholded data from [OpenOrganelle](https://www.openorganelle.com/datasets/jrc_mus-lung-2a). The [OME-Zarr metadata](https://janelia-cosem-datasets.s3.amazonaws.com/jrc_mus-lung-2a/jrc_mus-lung-2a.zarr/recon-1/em/fibsem-uint16/zarr.json) gives 8 nm spacing along all three axes at level s0.

From the repository root, the [runner](../../../microscopy/validation/dense.py) reads 36 chunks (11.55 MB compressed plus index and metadata) using byte ranges. It verifies the shard version, CRC32C and assembled tile hashes. Local arrays and the download manifest stay under `.nomad/validation/dense/`. Only the first command needs the data service.

```powershell
uv run --project microscopy --locked --with zstandard==0.25.0 --with google-crc32c==1.7.1 python -m microscopy.validation.dense --download
uv run --project microscopy --locked python -m microscopy.validation.dense
uv run --project microscopy --locked python -m pytest -q microscopy/validation/test_dense.py
```
