# Can the same contour be recognized across seven faces?

[Proposed test](../../maps/serial-identity.md) · [Search receipts and screening](screen.json) · [Existing acquisition evidence](../../microscopy-interplane.md)

17 December 2026 UTC. Two Valency MCP semantic searches, six records each, no source or category restrictions. I screened the titles and abstracts for serial membrane propagation, registration error or a direct control for either mechanism. Twelve hits gave eleven distinct IDs and six included records. The preprint and published vesicle work may share evidence. No count here measures independent replications.

The useful contrast is between **predicting a hidden face** and **making visible faces agree**. A1 and A4 motivate the prediction. A2, A5, B1 and B2 motivate checking plausible drift without letting target agreement choose the transform. The papers supply neither a pulmonary identity label nor the missing serial step. The endpoint, controls and decision rule are local design choices.

## A · Serial support

> Can registration across serial block-face electron microscopy sections track the same membrane contour and predict its location in a withheld intermediate section?

Valency returned `good_match`. Rows follow the returned rank.

| Hit | ID and article | Decision | Relevance and limits |
| --- | --- | --- | --- |
| A1 | [17870180 · Contour-propagation algorithms for semi-automated reconstruction of neural processes.](https://pubmed.ncbi.nlm.nih.gov/17870180/) | include | Semi-automated SBF-SEM membrane contour tracing motivates testing a continued local course. It provides no validation of lung sheet identity. |
| A2 | [35601904 · Neuronal Morphological Model-Driven Image Registration for Serial Electron Microscopy Sections.](https://pubmed.ncbi.nlm.nih.gov/35601904/) | include | Appearance changes complicate matches. Stable rounded neuronal structures motivate checking registration separately from the target. No equivalent lung landmark is established. |
| A3 | [36120082 · Expected affine: A registration method for damaged section in serial sections electron microscopy.](https://pubmed.ncbi.nlm.nih.gov/36120082/) | exclude | Damaged-section affine repair addresses a different failure. Damage has not been established in these seven acquisitions. |
| A4 | [23285567 · Anisotropic ssTEM image segmentation using dense correspondence across sections.](https://pubmed.ncbi.nlm.nih.gov/23285567/) | include | Neighbouring sections helped brain membrane segmentation in anisotropic serial TEM. Test that information gain against same-site controls here. |
| A5 | [32081999 · Restoring drifted electron microscope volumes using synaptic vesicles at sub-pixel accuracy.](https://pubmed.ncbi.nlm.nih.gov/32081999/) | include | Generic alignment can underestimate cumulative FIB-SEM drift. Check independent registration estimates. Its vesicle model and numerical drift estimate do not transfer. |
| A6 | [20713087 · Automatic mosaicking and volume assembly for high-throughput serial-section transmission electron microscopy.](https://pubmed.ncbi.nlm.nih.gov/20713087/) | exclude | Large tiled TEM mosaics and nonlinear deformation correction do not test a selected patch on native block faces. |

## B · Misregistration and false continuity

> How can repeated structures, specimen distortion or drift cause false correspondences in serial electron microscopy image registration despite a high image similarity score, and how can independent landmark checks detect this?

Valency returned `ambiguous_match`. The leading match was ambiguous. Rows follow the returned rank.

| Hit | ID and article | Decision | Relevance and limits |
| --- | --- | --- | --- |
| B1 | [1810.01159v1 · A Highly Accurate Model Based Registration Method for FIB-SEM Images of Neurons](https://arxiv.org/abs/1810.01159) | include | Optimizing adjacent image agreement can bias planar orientation in FIB-SEM. Separate drift from local contour motion. Treat as related to the vesicle paper, without counting independent replication. |
| B2 | [20529937 · As-rigid-as-possible mosaicking and serial section registration of large ssTEM datasets.](https://pubmed.ncbi.nlm.nih.gov/20529937/) | include | Landmark consistency and distortions motivate spatially separated registration checks. The ssTEM mosaic and its accuracy benchmark differ from these acquisitions. |
| B3 | [3193239 · Image registration in electron microscopy: application of a robust method.](https://pubmed.ncbi.nlm.nih.gov/3193239/) | exclude | Robust grey-level registration addresses outliers in two images without testing an unseen serial trajectory. |
| B4 | [19397789 · Marker-free image registration of electron tomography tilt-series.](https://pubmed.ncbi.nlm.nih.gov/19397789/) | exclude | Tilt-series pairwise alignment bias is relevant in principle. A rotating projection differs from successive cut faces. |
| B5 | [20508322 · Fast and accurate marker-based projective registration method for uncalibrated transmission electron microscope tilt series.](https://pubmed.ncbi.nlm.nih.gov/20508322/) | exclude | Projective tilt calibration requires a different geometry and marker trajectories. |
| B6 | [32081999 · Restoring drifted electron microscope volumes using synaptic vesicles at sub-pixel accuracy.](https://pubmed.ncbi.nlm.nih.gov/32081999/) | duplicate | Same PubMed record as A5. Count its drift caveat once. |
