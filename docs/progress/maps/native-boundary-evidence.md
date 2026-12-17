# Can two edges predict the native TEM profile?

17 December 2026 · [INTERPLANE §§1 and 6](../../INTERPLANE.md) · [Evidence map](interplane.md) · [Current results](../../handoff/CURRENT.md)

**Keep recognition fixed. Test whether a dark band fitted against a sloping
background predicts both transitions on a reserved row better than the
existing gradient pair.** This is a proposal for an investigator to review.
No new arm has run. The endpoint is reproducible image evidence for an
apparent intercept. Anatomical boundary truth is unavailable.

## What prompted the question

The [directional comparison](../experiments/directional-continuity/results.json)
used eight TEM fields in four regions outside T28. The two training draws
reuse those fields. At 50% drawing recall, Dice averages regions equally.
Error averages eight field medians of the absolute change in 100 nm contrast
between the marked centre and the admitted score peak. Lower is better.
The [protocol](../experiments/directional-continuity/protocol.md) uses the
drawing to obtain this diagnostic operating point.

| Aligned minus control | Dice change in draws 1 / 2 | Contrast error change in grey levels | Error change on shared sites |
|---|---:|---:|---:|
| Frozen block 6 | +0.710 / +0.519 pp | −0.185 / −0.180 | −0.180 / −0.170 |
| Shuffled directions | +1.909 / +1.013 pp | +0.304 / +0.125 | +0.309 / +0.222 |

The [shared-site check](directional-continuity.md) requires both arms to
reach a site at every contributing cutoff. Against block 6, T39 still lost
0.391 grey levels on 703 sites and 0.678 on 714. The paired change in
median absolute displacement was +5.51 nm on the first draw and zero
on the second. An unchanged median can hide individual shifts. The
[score reader](../cycles/profile-localization/interpretation.json) also
identified a first-draw loss of 0.263 on T46 at matched recall. Coverage
alone cannot account for T39. Position, surrounding tissue and brush placement
remain confounded. The [earlier perturbation test](../cycles/profile-localization/disposition.json)
stays deferred.

The [masked TEM study](../microscopy-interplane.md) supplies a second
warning. Of 52 locked windows, 36 came from fields with drawings. Five
contained marks, totalling 521 pixels. Pooled Dice was 42.42% for the
released W+E mask (357 marks recovered), 41.98% after unguided native
gradients (322) and 42.39% after either geometry or linear guidance (333).
The [individual records](../microscopy-interplane.json)
show that **only T38-1 changed under unguided gradients among those 36**.
The other changes were T25-1, T25-2 and T25-4, all without drawings.

| T38-1, 365 native pixels | Changed pixels | Marked pixels retained | Mismatch fraction | Drawing Dice |
|---|---:|---:|---:|---:|
| Original W+E | 0 | 74/74 | 63.56% | 38.95% |
| Native gradients | 149 | 39/74 | 41.92% | 33.77% |
| Geometry or linear guidance | 112 | 50/74 | 46.03% | 37.31% |

Reducing predicted area can improve mismatch while losing the marked
course. The [48.81% five-region score](../threads/centerline-joint-t28-0.md)
uses another predictor and full fields. Neither comparison supplies true
edge coordinates. An unpainted interval cannot certify a gap.

## Two Valency searches

Valency MCP `semantic_search_papers`, 17 December 2026, relevance order,
all sources, six hits per query. Screened titles and abstracts only. The
transfer decisions below are local judgments.

**1 · Native boundary measurement** · Request `e8c09c440b034981a82ce749c3d7aac1`

> Automatic localization of both boundaries of the glomerular basement membrane in transmission electron micrographs to measure thickness from grey level intensity profiles despite variable background contrast

| PubMed record | Screening decision |
|---|---|
| [19646774](https://pubmed.ncbi.nlm.nih.gov/19646774/) | Include. Two edge distances about a manually supplied course motivate fixing the course and saving each side separately. Smooth envelopes can bridge interruptions. |
| [20675608](https://pubmed.ncbi.nlm.nih.gov/20675608/) | Include. Unrelated sharp edges constrain fitted circles. Require a single supported route and preserve competing transitions. Kidney-specific exclusions have no established lung equivalent. |
| [19225841](https://pubmed.ncbi.nlm.nih.gov/19225841/) | Background. The active-contour pilot compared width with a renal pathologist. The lung drawings lack that measurement reference. |
| [19163353](https://pubmed.ncbi.nlm.nih.gov/19163353/) | Exclude as independent corroboration. The split-and-merge cohort size and reported measurements coincide with the next record. |
| [19760293](https://pubmed.ncbi.nlm.nih.gov/19760293/) | Include the [previously reviewed pilot](interplane-literature.md). Skeleton and width analysis support separate outputs. Its renal width error cannot set a lung tolerance. |
| [31019546](https://pubmed.ncbi.nlm.nih.gov/31019546/) | Exclude. Random forest stacks address recognition across intensity ranges. Thickness estimation was future work. |

**2 · Competing profile model and rejection** · Request `9a1a4e26c7c3408f950a8350ebce41ed`

> Estimating vessel width from transverse intensity profiles with varying background illumination in retinal images using paired edge detection, model fitting and rejection of unreliable measurements

| PubMed record | Screening decision |
|---|---|
| [29668759](https://pubmed.ncbi.nlm.nih.gov/29668759/) | Include. A tilted multiplier permits asymmetric retinal profile fits. Test whether a slope helps locally. The supervised width regressor and its labels do not transfer. |
| [15493688](https://pubmed.ncbi.nlm.nih.gov/15493688/) | Include. Comparing a two-dimensional fit with rectangular and Gaussian profiles motivates a simple band control. Fundus subpixel precision gives no TEM accuracy bound. |
| [22255463](https://pubmed.ncbi.nlm.nih.gov/22255463/) | Exclude. The abstract reports preliminary vessel appearance extraction without a boundary rejection criterion. |
| [22254875](https://pubmed.ncbi.nlm.nih.gov/22254875/) | Include. Paired edge models address uneven illumination. The retinal reflection model and upsampling cannot supply additional native TEM samples. |
| [24001930](https://pubmed.ncbi.nlm.nih.gov/24001930/) | Background. Expert-labelled width benchmarks report measurement availability. Preserve that denominator here. No equivalent training widths exist locally. |
| [18693508](https://pubmed.ncbi.nlm.nih.gov/18693508/) | Include as a competing explanation. A central reflex changes the preferred retinal profile model. A split trough here warrants ambiguity review. Its optical mechanism is unverified in TEM. |

## Proposed comparison on acquired pixels

**Trigger.** Refer for registration only if both draws gain matched Dice
against shuffling while losing shared-site contrast fidelity and the
released windows lack anatomical edge labels. Both observations hold.
Require the original study `fe6bf521-70cb-46d5-8cd3-721ff23631f4`, its
lock, all 52 site coordinates, calibrated raw images and the original
flank rows. Missing provenance leaves the comparison unresolved. This is
a new development question on known windows. The previous experiment
already revealed their outcomes.

1. **Freeze the sample.** Reuse the [recorded stations](../../../microscopy/interplane_inputs.py).
   On each side take the nearest distinct recorded context row by actual
   distance to the centre, regardless of edge strength. Use identical
   rows, native pitches and transverse samples for every estimator.
   Reserve the entire central row. No target pixels, drawings, full-image
   logits or guide predictions enter row selection or fitting. The original
   selector favoured bilateral gradient support, limiting transfer.
   For each flank record the absolute difference of median intensities
   in the two exterior strips, 200–400 nm from the axis. Average the two
   differences per site. This measures observed asymmetry. Adjacent tissue
   can contribute alongside illumination.
2. **Compare four models.** Use the original source line extending at least
   400 nm either side. Require edges within ±200 nm, spacing 15–200 nm,
   and midpoint within 60 nm of the fixed site axis for all band arms.
   Keep the original gradient detector's internal strength test. Report
   the common midpoint restriction as a new comparison rule.

   | Arm | How the flank endpoints are obtained |
   |---|---|
   | Gradient control | Call the existing `edge(line, pitch, centre=0, prior=None)` on each flank. |
   | Flat control | Minimize squared residuals of a constant minus a positive dark-band depth. |
   | Sloping candidate | Use the same search with an additional linear background term. |
   | No-band control | Fit a line to intensity alone. It supplies no edge or width. |

3. **Lock predictions.** Enumerate pairs of native pixel midpoints for
   the two searches. Use the band model
   `I(x) = a + b x − d·1[L ≤ x < R]` with `b = 0` for the flat search.
   Require samples inside and on both exterior sides, full rank, positive
   depth and a unique minimum. Reject unresolved alternatives. After
   choosing endpoints, refit **the same affine intensity model** at each
   band's fixed endpoints on its flank, including the gradient and flat
   controls. This isolates placement from extra freedom in the intensity
   readout. With two valid flanks interpolate each parameter and both
   endpoints to the centre by native distance. Record every abstention,
   including failed depth or unsupported flanks. Seal all sites before
   revealing any central row.
4. **Score the reserved profile twice.** Within ±200 nm
   measure mean absolute prediction error in original grey levels. At
   each predicted transition take the single adjacent pixel difference
   straddling that boundary, with no search or recentring. Use the last
   pixel strictly before the endpoint and the first at or beyond it.
   Count a supported
   pair only when intensity falls on entering and rises on leaving.
   Report each side, the joint sign result, apparent transverse width and
   abstentions. A horizontal intercept need not be perpendicular to the
   course. Nearby rows share tissue and noise.

**Falsifier.** Compare errors on the intersection of all three band arms
with the no-band fit at exactly those sites. Average sites within field,
then fields within tissue group, then the five groups equally. Report each
group and field, including the paired candidate-minus-flat errors ordered
by observed flank asymmetry. Use the same averaging for joint support.
Require lower error than *every* control and a higher proportion of pairs
with both signs correct than either band control on the common sites.
Also require no reduction versus either band control in supported pairs
per **all 52 sites**. Any tie on a strict comparison or loss fails.
A field with no common sites leaves the claim unresolved. Report coverage
and reasons even then. A better intensity fit without two supported
transitions cannot justify moving an edge.

Keep W+E, the locked geometry prediction and any [post-reveal revision](../../../microscopy/interplane_eval.py)
separate. This test changes no mask. Empty, split, unsupported or divergent
courses remain visible. Even a pass would justify reviewing apparent edges
on these sites only. Establishing anatomical accuracy requires independent
paired boundary measurements. A gap diagnosis requires independent event
evidence.
