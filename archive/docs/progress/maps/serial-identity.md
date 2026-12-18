# Can an automatic source predict the intervening serial faces?

[INTERPLANE](../../INTERPLANE.md) · [Earlier comparison](../microscopy-interplane.md) · [Transfer protocol](../cycles/serial-recognition/protocol.md) · [Valency screen](../literature/serial-identity/README.md)

**Proposed experiment, 17 December 2026 UTC.** Freeze a source on 0025, follow its course on alternate faces and predict where an independent image operator will see a dark band on each skipped face. A separate endpoint check asks whether the tracked course reaches the drawing on 0031. This design uses no pending result. It changes no registration and grants no run. Any execution requires its own admission after the transfer is public. The arm, tests and thresholds below apply regardless of which readout scores highest.

## Why test the source before cutting it?

The [earlier commissioned detector](../microscopy-join.md) reached 9.26% Dice on 0031. Five of six patches tracked seven faces. In the [unfitted comparison](../microscopy-interplane.md), Dice was 4.87%. Four of six paths reached 0031. Three of those crops contained paint, yet **zero tracked masks touched it**. The later six drawing-guided patches required contact for entry. They cannot validate a selection procedure.

A stable path can follow the wrong band. [SBF-SEM contour propagation](https://pubmed.ncbi.nlm.nih.gov/17870180/) and [neighbouring-section cues](https://pubmed.ncbi.nlm.nih.gov/23285567/) motivate testing the path. [Drift bias](https://pubmed.ncbi.nlm.nih.gov/32081999/) and [alignment of planar structures](https://arxiv.org/abs/1810.01159) give a competing explanation. Optimizing registration on the proposed membrane could make its continuation look convincing. Those studies used neuronal material. Their error sizes and anatomical landmarks cannot calibrate this stack.

## One acquisition, three locks

The [importer](../../../microscopy/nomad_data.py) binds the seven 4068 × 4638 native uint8 NeXus images, consecutive 0025–0031, to 7 nm lateral axes. The [original audit](../../NOMAD_Phase_1.md) distinguishes approximately 70 nm section thickness from a 50 nm sample record. Neither establishes distance between cuts. Keep `step_nm` unknown. Interpolation below is a prediction by face number. Report lateral errors in nm and depth by index only. No fitted spacing, surface angle, aperture or thickness follows.

Use [serial_sources.inventory and plane](../../../src/interplane/serial_sources.py) with published batch `f92c6294-c852-4e3d-9cee-ee2cf1802e95`. A separate verifier checks file, array, pitch, registration, head, cutoff and product hashes against the release. Use [transfer_heads.bind](../../../src/interplane/transfer_heads.py) and [audit_plane](../../../src/interplane/serial_evaluation.py). The selector receives only the allowed data below. Withhold prior masks, drawing, recognition outcomes and all withheld-face predictions, including whole-image statistics. The six unmarked faces have no manual truth.

| Lock | Data visible to the procedure | Frozen before proceeding |
| --- | --- | --- |
| A · Source | 0025 and its registered `block-6-overlap` majority mask | Entire ordered candidate ledger, rejection reasons, N anchors, frames, donor assignment |
| B · Trajectories | Clean odd faces and their same-arm masks | Both registration solutions on odd faces, component choices and alternatives, all three arms’ predictions in 0025 coordinates, endpoint points and failures |
| C · Registration | Only the two reserved exterior strips of 0026, 0028, 0030 | Direct translations and native sampling coordinates for every prediction. No reranking |
| Reveal | Central pixels on skipped faces, then 0031 drawing through `truth` | Independent profile measurements, exact contact counts, all denominators and decisions |

Commit each lock with source and operator digests. Replay through separate restricted inputs. An inventory verifier can hash a whole acquisition without exposing it to the selector. The clean 0031 image participates in tracking. Only its drawing is hidden, and earlier studies have already used that drawing.

## Select once and keep every attempt

1. Use the [frozen detector](../../../src/interplane/serial.py) exactly as registered. Each of five TEM heads votes at its own overlap training cutoff. Three votes suffice. Agreement is uncalibrated. No alternative grid, readout, scale or cutoff may replace a failed source.
2. Reserve the first and last quarter of native rows for separate drift estimates. Use the first 2,500 [windows](../../../microscopy/acquire.py) on 0025 in generator order, including rejections in this budget. Pin the implementation and save ordinal, trace, arc bounds and frame. The windows span 200 nm along a skeleton with 100 nm stride. Require the complete 505 × 305 nm half-extent guard in the central half. Apply [patches.component](../../../microscopy/patches.py) at the frame origin on the existing 5 nm sampling grid. Require at least 17 single measured runs on the [21 stations](../../../microscopy/sectioning.py) from −100 to +100 nm every 10 nm over ±400 nm transversely.
3. Greedily retain the first qualifying window per trace with centre at least 500 nm from any retained centre. Keep **all N** under this budget. No six-patch truncation or subsequent replacement. Before tracking, scan forward through retained traces cyclically and assign the first other trace whose guarded rectangle is disjoint from this anchor's as its motion control. Record donor reuse and all overlapping footprints. Different traces can share tissue. A missing donor stays missing in the fixed cohort. If N is below two or no disjoint pair exists, the comparison is unavailable.

## Separate drift from contour motion

For each face, register directly to 0025 separately on top and bottom strips. Apply the [existing drift preprocessing](../../../microscopy/acquire.py) within each strip alone, sampling every third pixel, subtracting the Gaussian at sigma four sampled pixels and using phase cross-correlation without normalization. Convert the returned row and column shift to x,y native pixels with factor three. Subtract that shift from the 0025 frame origin for sampling. Retain peaks, ties, both vectors and their difference in nm. A flat strip, tied peak or invalid transform leaves the corresponding comparison unresolved. Do not accumulate adjacent shifts or pick the better fit after reveal. Top is primary. Repeat the full comparison with bottom as the independent spatial check. Agreement cannot exclude common distortion.

On each registration, follow 0025 → 0027 → 0029 → 0031 at fixed orientation. Use the existing component overlap, reach, precision and ambiguity rules at each transition. Require the reverse component search from the selected component to return the exact previous component. Stop at the first failed or ambiguous link. An unavailable crop, branch, empty run, boundary or multiple intercept stays recorded. There is no restart, gap filling or credit for unsupported stations. Keep valid earlier brackets. The two-face jumps deliberately test whether support survives withholding. Failure can reflect sampling or large motion.

At station s let x(t) be the measured transverse centre in nm on the tracked odd face t. Require a measured anchor x(25) and a continuous chain of measured station centres up to the required odd face. For each omitted t use p(t) = [x(t−1) + x(t+1)] / 2. At 0031 use p(31) = x(31). This endpoint tests contact with an observed track. It is not a forecast of 0031 intensities.

| Arm | Predicted transverse coordinate in the same anchor frame | Question |
| --- | --- | --- |
| Own path | p(t) | Is the motion specific to this course? |
| Drift only | x(25) | Would a stationary course explain it? |
| Other path | x(25) + p<sub>donor</sub>(t) − x<sub>donor</sub>(25) | Does another real trace’s motion work equally well? |

Use the same signed station and local normal convention for the donor. All arms receive identical drift, station count and point support. No altered images. A donor failure makes the matched comparison unavailable at that station. Keep the stationary result even if tracking fails.

## Score once

On each omitted face sample one common transverse intensity profile per station, from −399 to +399 nm every 7 nm by bilinear interpolation. Require the full sampling footprint inside the central half. Use [edge](../../../microscopy/interplane_inputs.py) at pitch 7 with no prior, independently at every sampled centre within ±200 nm. Deduplicate identical gradient pairs. Keep midpoint candidates within ±200 nm. Select the unique pair maximizing the weaker absolute opposing gradient on the same smoothed line. Preserve every alternative. Ties or absence give no measurable image support. No arm may choose a different pair. A hit requires a prediction within ±200 nm and at most one native pitch from this midpoint. This tolerance is a proposed localization criterion. The 5 nm frame adds no spatial resolution.

On 0031 count a hit only at the single nearest native pixel of each projected centre, rounding ties to even. Use the same ±200 nm domain. Count unique pixels and duplicated station visits separately. No dilation, matching to nearby ink or area credit. Report zero contact as uncorroborated. An unpainted point does not establish absence.

* Each registration has **21N opportunities per face**, **63N** across the three withheld faces and **21N** at the endpoint. For each arm publish hits divided by these fixed totals, issued predictions, unsupported predictions, ambiguous profiles, track failures and paired counts. A missing observation has no measured distance. Keep its reason and give it no hit credit.
* For each rival publish 100 times (own-only hits minus rival-only hits) divided by the same fixed total, in percentage points. Count differences only where both predictions and the observation are valid. Else contribute no difference and report the missing count. Publish the same contrast restricted to common valid observations with that explicit denominator. A zero valid count makes a contrast unavailable. Also require superiority in unconditional hit yield so attrition cannot manufacture a win.
* Require positive paired and unconditional differences against **both** rivals on **each** omitted face, pooled and on 0031, under **both** registrations. Require at least one identical anchor and station with own hits at all three omissions and the endpoint in both registrations. Publish these linked witnesses and the per-anchor table for all N, ordered by A. No source substitution, independence assumptions over stations or population inference.

```mermaid
flowchart TD
  A["Lock every eligible 0025 source"] --> B{"Two or more traces?"}
  B -->|No| U["Unresolved and retain failures"]
  B -->|Yes| K{"Disjoint donor available?"}
  K -->|No| U
  K -->|Yes| C["Track odd faces under two drift estimates"]
  C --> D["Seal own, stationary and donor points"]
  D --> E["Lock external drift on three omitted faces"]
  E --> F["Reveal profiles and endpoint drawing"]
  F --> G{"All comparisons measurable?"}
  G -->|No| U
  G -->|Yes| H{"Both controls beaten and linked witness?"}
  H -->|No| I["Serial support criterion failed"]
  H -->|Yes| J["Request independent tracing of the candidate"]
```

Even a pass supports repeatable image correspondence and endpoint contact in one stack. Verifying anatomical identity on intervening faces would require independent tracing or equivalent landmarks, including disagreement and branch adjudication. Preserve the raw crop, projected point, reference profile, drift alternatives and loss of support together for each station in the evidence viewer.

## Keep TEM retrieval isolated

The five-head ensemble learned from TEM drawings across the panel. **Quarantine this audit and every derived selection from held TEM retrieval.** For a query in tissue group g, rebuild the entire serial bank using only a head and training cutoff with all of g excluded. Verify train and test membership against the fold receipt. Repeat source selection, tracking, filters and ranking without ensemble proposals, retained coordinates, guided patches or outcome-selected hyperparameters. Exclude g from the TEM comparison library too. If upstream model selection used g, label the comparison exploratory or repeat selection inside training groups for a protected claim. Unknown or unverifiable membership blocks learned retrieval.

For a later [conditional prediction](../../INTERPLANE.md), keep all poses of each source together. Rank on visible context alone before revealing the target, then compare against continuation and a TEM-only bank. A positive serial check alone supplies no TEM improvement.
