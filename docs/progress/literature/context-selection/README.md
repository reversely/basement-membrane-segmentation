# Can visible tissue help choose more informative TEM windows?

17 December 2026 · [Proposed comparison](../../maps/context-selection.md) · [Complete screen](screen.json) · [Original measurements](../../microscopy-interplane.md)

The original detector found drawing pixels in **5 of 36** scored windows. Spatial context might distinguish a basal lamina from a similarly dark structure. The strongest competing explanation is that selected windows are easier to mark or come from a favorable tissue group or pixel pitch. The proposed comparison therefore fixes every candidate location before changing the ranking and reports paired gains and losses by acquisition group.

## Evidence inspected

Two Valency MCP semantic searches returned six records apiece. Both reported a good match. The [machine-readable screen](screen.json) records the exact arguments, request IDs, author lists, titles, identifiers, source links, relevance and limitations in return order. This is an abstract-level review. Six records inform the design, four give background, one repeats a journal article and one falls outside the question. No effect size from another tissue determines the decision threshold.

### Mechanism

> Automated detection of rare membrane structures in electron microscopy using contextual features to nominate candidate regions for sparse annotation and review

| Source | Disposition | What transfers and where it stops |
|---|---|---|
| [Shi et al. · SparseSeg](https://doi.org/10.64898/2026.07.13.738355) | Background | Context-specific examples can support discovery. Its training, label propagation and volume refinement change several factors together. |
| [Becker et al. · Synapses in EM volumes](https://pubmed.ncbi.nlm.nih.gov/23285599/) | Background | Nearby tissue can disambiguate texture. The same authors and problem recur in the following study. Treat them as one line of evidence. |
| [Becker et al. · Learning context cues](https://pubmed.ncbi.nlm.nih.gov/23771317/) | Include | Compare contextual rankings against active local features. The target was a synapse in a stack, with different contextual cues. |
| [Seyedhosseini et al. · Neuron membranes](https://pubmed.ncbi.nlm.nih.gov/22003676/) | Include | Multiple spatial scales helped neural membrane detection. This motivates retaining both single depths as diagnostics. The reported model used different features and saw its targets. |
| [Vyncke et al. · Preprint](https://arxiv.org/abs/2610.06020) | Duplicate | Same title, authors and retrieval mechanism as the journal entry below. Count once. |
| [Vyncke et al. · Patch querying](https://pubmed.ncbi.nlm.nih.gov/42863279/) | Include | Measure how many relevant windows a reviewer sees within a fixed budget. Their interactive queries and volume annotations would compromise drawing-blind selection here. |

### Competing explanation

> Selection bias in medical image segmentation evaluation with incomplete annotations, biased region sampling and spatial leakage when patches from the same specimen enter training and testing

| Source | Disposition | What transfers and where it stops |
|---|---|---|
| [Parikh et al. · Label bias](https://arxiv.org/abs/2605.06891) | Background | Annotation style can alter an audit. Brush coverage is a plausible confound, while their analysis concerns demographic groups. |
| [Gaggion et al. · Unsupervised bias discovery](https://arxiv.org/abs/2309.00451) | Exclude | Their quality proxy addresses fairness without labels. It cannot establish paired window availability on this panel. |
| [Ivchenko · CTSCAN](https://arxiv.org/abs/2604.15561) | Include | Mixing related slices can inflate apparent performance. Exclude entire tissue regions. These groups alone cannot establish donor independence. |
| [Henschel et al. · Resolution bias](https://arxiv.org/abs/2206.14919) | Include | Report pitch, unique rows and sampled pixels per opportunity. Their study changes resolution during training. This design cannot isolate magnification as a cause. |
| [Müller et al. · Evaluation metrics](https://pubmed.ncbi.nlm.nih.gov/35725483/) | Include | Separate a hit per offered slot from pixel-weighted overlap. Their review supplies no pulmonary decision threshold. |
| [Thomas et al. · Background reliance](https://arxiv.org/abs/2610.41763) | Background | Context can encode nuisance variation. Examine regional losses and delete each region in turn. The histopathology intervention procedure is outside this comparison. |

The [signed study record](../../microscopy-interplane.json) and its archived selection counts determine the opportunity set. Only a locked, matched test on these fields can establish improvement in finding drawn targets. Independent acquisitions and blinded adjudication remain necessary to evaluate biological recognition.
