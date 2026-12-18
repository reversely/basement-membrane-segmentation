# Can the clean image guide score propagation along a membrane?

[Recorded investigator proposal](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json) · [Phase 4](../../NOMAD_Phase_4.md) · [Phase 5](../../NOMAD_Phase_5.md) · [Image-only operator](../../../src/nomad_harness/directional_filter.py) · [Implementation checks](../../../tests/test_directional_filter.py)

**Hypothesis.** A frozen middle-block predictor may place scores more accurately along drawn membrane profiles when nearby image texture has a consistent direction. The test changes the spatial distribution of existing scores. It learns no new head, adds no encoder depth and makes no assumption about the pathological identity of unmarked tissue.

The investigator asks whether profile error falls at the same marked-region recall on both draws, while Dice holds up against the middle block. A coherent texture can belong to a different structure. Propagation can also bridge a real gap. Keeping the amount of mixing fixed across the five arms helps isolate the value of the chosen direction.

## What the operator does

```mermaid
flowchart TD
    A["Clean uint8 acquisition, pitch and stable field seed"] --> B["Compute the 20 nm gradients and integrate at 100 nm"]
    B --> C["Smaller eigenvector gives the axis. Relative eigenvalue gap gives confidence"]
    C --> D{"Reliable axis and complete circle within the image?"}
    D -->|No| E["Copy the original score in every arm"]
    D -->|Yes| F["Use the same physical radius for every arm"]
    F --> G["Aligned axis, two opposite donors"]
    F --> H["Perpendicular axis, two opposite donors"]
    F --> I["Permuted axes, unchanged confidence map"]
    F --> J["Uniform circular mean"]
    F --> K["Circular mean weighted by clean contrast"]
    G --> L["Normalize each pair by total orientation agreement"]
    H --> L
    I --> L
    L -->|Zero total in any pair| E
    L -->|Supported| M["One normalized neighbor vote per arm"]
    J --> M
    K --> M
    N["Frozen native score plane"] --> M
    N --> E
    M --> O["Apply the same training-locked strength times local confidence"]
    E --> P["Native float32 scores"]
    O --> P
```

### Physical choices and their provenance

| Quantity | Source and use |
|---|---|
| Gradient and integration scales | [Phase 5 D](../../NOMAD_Phase_5.md) specifies 20 nm Gaussian derivatives and 100 nm integration. The code reuses [tensor_components](../../../src/nomad_harness/proposals.py) and its reflected image boundary. |
| Reliability gate | [Phase 4 §4C](../../NOMAD_Phase_4.md) requires the leading tangent variance to exceed four times the smaller variance. Applying that ratio to the image gradient tensor is a design assumption in this experiment. The original variance rule concerned coordinates on a skeleton. No skeleton, drawing or score enters orientation estimation here. |
| Propagation radii | The 50 and 100 nm scales occur in the native L features and the [smoothing comparison](../../../src/nomad_harness/smoothing.py). Here each is a physical centre-to-donor distance. The experiment must select the radius and strength using training fields only. |
| Contrast-only control | Phase 4 §4C smooths the clean image at 10 nm and compares the centre with side samples 100 nm away. Averaging this signed difference over all orientations removes the need for a reference normal. Taking its magnitude and applying the Phase 5 B floor of one original gray level gives positive donor weights. This is an image-only adaptation of those definitions. |
| Shuffled control | The [existing field shuffle](../../../src/nomad_harness/contour_decisions.py) uses PCG64 and the numeric field suffix. The caller supplies that integer seed. Only the axes at reliable sites move. Their confidence stays at its original location. |

For eigenvalues λ₁ ≥ λ₂, the centre confidence is **c = (λ₁ − λ₂) / (λ₁ + λ₂)** where λ₁ > 4λ₂, and zero elsewhere. A flat image location or a tied direction receives zero confidence. The complex field **z = c exp(2iθ)** encodes the smaller-eigenvalue axis θ. Doubling the angle makes the two signs of an eigenvector equivalent.

The aligned and perpendicular arms sample the frozen score bilinearly at the two ends of a diameter. The shuffled arm uses the same operation after permuting the axes. At an endpoint y, the relative vote is proportional to **1 + Re(z(y) exp(−2iθ))**. The implementation interpolates the axial components before taking the dot product. At full donor confidence this is twice the squared directional cosine. At zero donor confidence the vote has the angular mean, without a directional preference. Rotating both axes by a right angle preserves their mutual angular difference while changing the sample locations.

Each pair is normalized to total weight one. The two circular controls integrate the bilinear interpolation weights over the entire circle, splitting the integral where the circle crosses pixel boundaries. The isotropic arm uses these weights directly. The contrast arm multiplies each donor pixel's weight by its unsigned image contrast and normalizes the result. The angular integration avoids picking a preferred number of orientations.

Every arm uses **(1 − s c) × original + s c × neighbor**, with one training-locked strength **s** in [0, 1]. The full circle must fit at the centre. A zero agreement sum in any directional pair closes that location for every arm. The common gate preserves the same contribution from the centre and the same total contribution from neighboring pixels. The number of donors and their individual weights differ by design. No score gets propagated a second time.

## Controller contract

- Call `prepare(image, pitch, seed=int(field[1:]))` on the original image. Pitch is in nanometres per native pixel. Reuse the geometry for each draw of that field. The operator receives no field identifier, drawing, annotation-derived orientation, training coordinate or calibration target.
- For training calibration, call `propagate(geometry, score, radius_nm, arms=('aligned',))`. The input is a finite native float32 score plane. This path skips the circular score convolutions and control outputs. Only exactly rank-one tensors can give zero total angular support, so these fields additionally check all directional supports.
- After locking radius and strength, call `propagate(geometry, score, radius_nm)`. The return has `score`, `confidence`, and `neighbors` keyed by `aligned`, `perpendicular`, `shuffled`, `isotropic` and `contrast`. Use `mix(arm, strength)` for the final native map. The maps are suitable for the separate calibration and assessment roles.
- The registration and evaluator own the two frozen references, training-only parameter choice, common recall and interpolation within shared recall support. The recorded rejection rule requires strictly lower mean field profile error than every control and both references on each draw, without a Dice loss against the middle block. Check T44 and T46 individually before claiming consistent field benefit. A lack of common support leaves this test unresolved.

## Valency evidence check

On 17 December 2026, Valency MCP 0.12.6 returned all four PubMed records named in the follow-up. The assessment below uses their indexed abstracts. None supplies a lung-specific propagation radius, strength, variance ratio, effect size or acceptable localization error.

| Record | What it contributes | Limit |
|---|---|---|
| [Enhancement of Cell Boundaries in Transmission Electron Microscopy Images](https://pubmed.ncbi.nlm.nih.gov/19169423/) | Contrast and continuity enhancement in noisy, textured TEM is a concrete research question. | The abstract proposes a partial differential equation and gives no comparative effect for this filter. |
| [Detection of neuron membranes using multiscale context and Radon-like features](https://pubmed.ncbi.nlm.nih.gov/22003676/) | Directional image context has precedent in neural EM membrane detection. | The method trains contextual classifiers. It cannot isolate propagation on a fixed lung score map. |
| [PS-Net](https://pubmed.ncbi.nlm.nih.gov/37505461/) | The observer study distinguishes structural perception from tolerance of positional error. | It supplies no threshold for acceptable displacement of lung basement membranes. |
| [Analyzing Image Segmentation for Connectomics](https://pubmed.ncbi.nlm.nih.gov/30483069/) | Downstream structural failures can escape aggregate segmentation scores. | Neuron connectivity and reconstruction metrics have different targets from local lung profile measurements. |

A targeted Valency abstract search combined `membrane continuity structure tensor electron microscopy`, `structure tensor coherence enhancing diffusion electron microscopy` and `orientation confidence structure tensor coherence segmentation` over PubMed and arXiv. It found no records. A second PubMed query combined `coherence enhancing diffusion orientation`, `structure tensor coherence orientation` and `membrane continuity TEM`. It returned the requested eight records and marked the set truncated. These bounded searches provide background only.

Two records supported the choice of a control for orientation. [Local orientation coherence and boundary-aware diffusion](https://pubmed.ncbi.nlm.nih.gov/27410834/) uses structure tensors to recognize discontinuities in fringe patterns. [Bayesian segmentation using local structural orientation](https://pubmed.ncbi.nlm.nih.gov/16238057/) uses an orientation tensor to express local coherence. Neither tests this score operator or lung TEM. The remaining six records concerned [vascular Hessian filtering](https://pubmed.ncbi.nlm.nih.gov/16876462/), [macaque diffusion imaging](https://pubmed.ncbi.nlm.nih.gov/22253659/), [white matter and loss aversion](https://pubmed.ncbi.nlm.nih.gov/41429841/), [cortical diffusion orientation](https://pubmed.ncbi.nlm.nih.gov/23247190/), [battery materials](https://pubmed.ncbi.nlm.nih.gov/40525742/) and [post-COVID white matter imaging](https://pubmed.ncbi.nlm.nih.gov/37953843/). They did not inform the operator.

## Implementation evidence

All 13 checks passed in the attached harness with `.\interplane.cmd submit test -q --tb=short tests/test_directional_filter.py`. The tests checked release state, registration, prediction receipts and exact score hashes for the archived middle-block predictor. They used the clean T05, T11 and T17 acquisitions at their three native pixel pitches. The independent calculations use direct eigendecomposition, two-sided bilinear sampling and adaptive angular quadrature. Quarter-turn checks cover the four spatially defined arms. Shuffling is checked against the exact field-seeded permutation.

On the complete T11 plane, the calibration path and full control bank produced bit-identical aligned output. No drawing or efficacy outcome was read for these checks. The checks establish implementation behavior. The investigator's directional hypothesis remains open until the registered paired evaluation.
