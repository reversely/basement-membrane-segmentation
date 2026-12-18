# Interplane

Tracing lung basement membranes in paired TEM images and SBF-SEM volumes

## 1. Purpose

A gap in a two-dimensional trace can arise when the basement membrane leaves the section plane, when the segmentation misses part of the membrane or when the membrane itself is interrupted.

Interplane is a proposed analysis harness for comparing a basement membrane trace in a transmission electron microscopy (TEM) image with a surface reconstructed from a paired serial block-face scanning electron microscopy (SBF-SEM) volume. For a selected gap, the harness locates the corresponding region in the volume, extracts a virtual section and measures how closely the resulting profile follows the membrane visible in the TEM image.

An autonomous agent uses these measurements to select the next operation. The harness records each operation and links the resulting profile to its source images and contours. A researcher can inspect those images, correct a contour and resume the analysis from that revision.

![A TEM trace and a virtual section aligned at the visible ends of a gap, followed by three recorded iterations.](Interplane-Harness.png)

*Figure 1. Comparison of a TEM trace (A) with a virtual section through the paired SBF-SEM volume (C). The overlay (B) shows the predicted path across the gap as a dashed line. The example history (D) shows how omitting one contour changes the evidence for that path.*

## 2. Methods

### 2.1. Specimen pairing and spatial calibration

The unit of analysis is a membrane interval bounded by two endpoints on a TEM trace. The acquisition record links the TEM field and SBF-SEM region by specimen, tissue block and section position. It includes the orientation of the TEM section relative to the block and the spatial extent of the two acquisitions.

For a TEM section that falls within the reconstructed volume, the comparison uses the corresponding plane. For a TEM section cut adjacent to the imaged block, the comparison uses the nearest observed face. The record includes the cutting direction and the measured or estimated distance from that face to the TEM section ([Russell et al., 2017, Fig. 6C–G](https://doi.org/10.1242/jcs.188433)). The intervening tissue remains unobserved.

Pixel spacing determines the in-plane coordinates in nanometres. Cumulative cutting increments determine the depth of each block face. Where axial spacing is uncertain, the reconstruction retains the original face indices and the spacing assumed for each calculation.

### 2.2. Segmentation and interval selection

For each TEM field and SBF-SEM face, the segmentation model estimates the probability that each pixel belongs to the basement membrane. Thresholding the probability map produces a binary mask. Morphological thinning reduces the mask to a one-pixel-wide centreline ([Ma et al., 2025, Fig. 3](https://doi.org/10.1001/jamanetworkopen.2025.34985)).

An endpoint is a centreline pixel with exactly one neighbouring centreline pixel in its eight-connected neighbourhood. Each endpoint retains its coordinates, local tangent and distance to the image boundary. The researcher or agent selects two endpoints and the visible segments on either side of the gap. These segments provide the reference for alignment. The original image, probability map, threshold and unmodified mask remain available for review.

### 2.3. Serial contour tracing and surface reconstruction

The tracker maps successive SBF-SEM faces into a common coordinate system using the recorded alignment transforms. It compares candidate contours on adjacent faces by their displacement, tangent alignment and the normalised cross-correlation of greyscale profiles sampled perpendicular to the contours. The record preserves each measurement, alternative matches and the faces on which the trace ends.

Matched contours are oriented in the same direction and sampled at equal fractions of their respective arc lengths. Triangles connect corresponding samples on adjacent faces to form a surface mesh ([IMOD, *imodmesh*](https://bio3d.colorado.edu/imod/doc/man/imodmesh.html)). Each vertex points to its source face, contour revision and position along the contour. The triangles interpolate between observations. Where a match is missing, the mesh ends at the last observed contour.

### 2.4. Virtual sectioning

The harness reslices the SBF-SEM volume in three orthogonal planes through the selected point ([Lettau et al., 2022, Fig. 1A–E](https://doi.org/10.1152/ajplung.00020.2022)). One plane lies parallel to the block face. The other two extend along the cutting axis, one parallel to the image rows and the other parallel to the columns. These two views show where the membrane passes above or below the selected face.

When the TEM section lies within the reconstructed volume, its recorded position and orientation define the comparison plane. Let $\mathbf{o}$ denote the centre of the first pixel in a virtual section and let $\mathbf{u}$ and $\mathbf{v}$ be orthogonal unit vectors along the section axes. A point at signed distances $s$ and $t$ along these axes has volume coordinates

$$
\mathbf{x}(s,t)=\mathbf{o}+s\mathbf{u}+t\mathbf{v}.
$$

For zero-based column and row indices $i$ and $j$, the distances are $s=i\Delta_{\mathrm{col}}$ and $t=j\Delta_{\mathrm{row}}$, where the two spacings are expressed in nanometres ([DICOM PS3.3, § C.7.6.2.1.1, Eq. C.7.6.2.1-1](https://dicom.nema.org/medical/dicom/2026c/output/chtml/part03/sect_C.7.6.2.html)).

The sectioning routine intersects the plane with the surface mesh and joins the resulting line segments along shared triangle edges. Disconnected contours remain separate.

A physical section of finite thickness can superimpose structures at different depths ([Schneider et al., 2021, “Electron tomography”](https://doi.org/10.1007/s00418-020-01916-3)). To represent a section of thickness $h$, the sectioning routine clips the mesh to a slab extending $h/2$ on either side of the plane and projects the retained triangles along the plane normal. The projection describes the extent of the membrane in the image plane. It does not predict TEM intensity. Selecting an area of overlap retrieves the depths, contours and block faces that contributed to it.

### 2.5. Registration to the TEM image

Registration maps the physical coordinates of the virtual section to pixel coordinates in the TEM image. The harness applies a supplied transform or estimates an in-plane affine transform from at least three non-collinear pairs of corresponding landmarks outside the selected interval. The registration record specifies the transform direction, landmark coordinates and area of overlap.

Residual distortion can persist after global alignment ([Konishi et al., 2025, Fig. 5](https://doi.org/10.1111/jmi.13436)). To estimate local registration error, the harness measures the distance between corresponding landmarks near the interval that were excluded from the fit. When no independent landmarks are available, the record identifies the local error as unknown.

### 2.6. Profile comparison and boundary tracing

The visible TEM trace on either side of the gap is sampled at equal arc-length intervals. At each sample, the normal to the trace intersects the registered virtual profile at zero, one or several points. The signed distance to each intersection measures transverse displacement. Multiple intersections define alternative paths. For a slab projection, each contributing contour retains its depth.

For each path with matches on both sides of the gap, the mean signed displacement estimates a constant transverse offset. The comparison reports the offset, the root-mean-square residual after correction in nanometres and the proportion of samples with a match. The original registration and the corrected profile remain available as separate overlays.

To assess image support along each proposed path, the tracing routine samples TEM intensity perpendicular to the path. Opposing intensity gradients identify candidate pairs of membrane edges. Dynamic programming selects a sequence of edge pairs by balancing gradient strength against changes in edge position between successive samples. The search permits missing observations and evaluates each path independently, including paths that depart from the original mask throughout the gap.

The distance between paired edges along the local normal gives the apparent membrane width in the TEM section. Separate measurements give the distance between endpoints, the total path length and the length supported by paired edges. It saves the edge coordinates, sampling interval, search width, gradient weights, continuity penalty and cost assigned to a missing observation.

### 2.7. Autonomous iteration

After each operation, the agent uses the returned images and measurements to select a follow-up or end the run. In the example in Figure 1D, two profiles agree on either side of the gap and diverge within it. The agent traces the discrepancy to a source contour, omits that contour and repeats the reconstruction with all other settings unchanged. It measures displacement where both profiles remain visible and records where the revised profile loses coverage. The same procedure can isolate the effect of section orientation, thickness or axial spacing.

### 2.8. Evaluation on withheld intervals

For blinded evaluation, the harness hides the target pixels and annotation before segmentation, registration and path selection. It saves each predicted path and a record of the inputs available to the agent before revealing the reference trace. A second run uses the same masked TEM field alone. Differences in error and coverage between runs measure the contribution of the paired volume.

The harness samples the reference trace at equal arc-length intervals and measures the transverse distance to each predicted path along the reference normals. Root-mean-square error includes matched samples only. Coverage is the proportion of all reference samples with a match. When coverage is zero, the error is undefined. Comparisons selected after inspection of the target are exploratory.

## 3. Execution record

The viewer and analysis tools share a record of each operation on the selected interval. A run can continue after the researcher closes the viewer.

| Record | Contents |
|---|---|
| Identification | Investigation, interval, run, iteration and preceding iteration identifiers, operator and timestamps |
| Inputs | Image and contour revisions, spatial calibration, visible regions and preceding result |
| Execution | Operation, software or model version, parameters, elapsed time and completion status |
| Evidence | Measurements and units, source images, overlays and alternative traces |
| Decision | Attributed observation, supporting evidence and next operation or reason for stopping |

The history includes failed, interrupted and cancelled operations. A run ends on completion, a request for review or a configured time or operation limit. The service stores the last completed result and any pending action. On restart, it checks the iteration identifier to avoid repeating completed work.

## 4. Review and revision

Opening an iteration restores its source images, section plane, profiles and measurements. The researcher can compare iterations side by side and inspect the original mask, alternative paths and proposed edits independently.

A contour edit creates a new revision. The harness recomputes affected projections with the saved settings and retains the earlier results for comparison. The agent resumes from the revised evidence and the researcher’s annotations. Each accepted edit links the original trace, alternatives, supporting images and reviewer. For training and evaluation, all images, patches and virtual sections from a specimen remain in the same data partition.

## 5. Verification

| Test | Expected behaviour |
|---|---|
| Unattended run | After the viewer closes, each new operation links to the result that prompted it. |
| Recovery | Restarting restores the saved inputs and outputs without duplicating completed operations. |
| Concurrent revision | A calculation based on an earlier contour cannot overwrite a later correction. |
| Divergent paths | Both paths remain selectable. The viewer distinguishes unsupported segments from those with paired edges. |

### Demonstration data

The [NOMAD collection](https://nomad.physik.hu-berlin.de/projects/NE1mfyAZTMGXYMzBg_bhCQ) includes seven SBF-SEM images from one specimen and an annotation on face 0031. These images illustrate contour tracing, virtual sectioning and revision history. The collection provides no spatial transform linking the TEM fields to those faces. The paired evaluation in Section 2.8 requires a registered view of the same tissue region and a reference trace.
