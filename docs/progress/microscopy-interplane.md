# INTERPLANE · Predicting a hidden TEM interval

17 December 2026 · [Method](../INTERPLANE.md) · [Original study](http://127.0.0.1:8766/?collection=2b46778b35936775efa4d2d1&batch=f92c6294-c852-4e3d-9cee-ee2cf1802e95&view=prediction&study=fe6bf521-70cb-46d5-8cd3-721ff23631f4&site=T38-1) · [Drawing-guided follow-up](http://127.0.0.1:8766/?collection=2b46778b35936775efa4d2d1&batch=f92c6294-c852-4e3d-9cee-ee2cf1802e95&view=prediction&study=dd0e0712-6041-4b42-a5da-2ef5852d2d29&site=T38-1) · [Operating commands](../handoff/OPERATIONS.md#conditional-prediction)

**The automatic serial references failed a basic anatomical check.** Four
of six patches tracked to 0031. Three of those crops contained drawing
pixels. None of the four tracked masks touched the drawing. The unfitted
serial detector scored 4.87% Dice across that face. The
[earlier detector](microscopy-join.md) used different weights. The new result
tests a prediction procedure using candidate surfaces of unverified identity.
It supplies no evidence of recovery of anatomical thickness or apertures.

![Automatic study showing T38-1, the serial audit and the frozen agreement](microscopy-interplane/automatic.png)

## What was tested

The original study is `fe6bf521-70cb-46d5-8cd3-721ff23631f4`. The
[automatic receipt](microscopy-interplane.json) contains study, field,
group, candidate and site evidence. This is a development comparison on
reused human lung fields. No prospective research-loop outputs were opened.

* Define up to 16 transverse bands per field using dimensions and pitch
  alone. Censor all native rows within 30 nm of each centre, across the
  entire field, replacing them with the mean of their two exterior rows.
  Fit no frame on a whole-image segmentation. Use W excluding the field's
  tissue group on the censored raster for localization. The score can see
  surrounding tissue beyond the two flanks. It cannot see the withheld
  pixels. Unknown groups use local contrast and forgo the TEM library.
* Use horizontal native profiles across each band. Keep up to four sites per
  field with the strongest bilateral response and at least two distinct
  native gradient pairs on each flank. The 100 nm protocol uses context C at
  50–100 nm on either side. Target U comprises five nominal stations from
  −20 to +20 nm. Exclude guard rows. Record the actual native coordinates,
  deduplicate coarse sampling and evaluate within ±200 nm transversely.
  The fixed orientation selects a subset of morphologies. It does not
  estimate a perpendicular thickness.
* Make both banks from independent dark contrast masks without learned
  weights, prior target intervals or manual marks. The previous serial
  ensemble included TEM training groups. Reusing it would undermine this
  test. Keep other TEM acquisitions only outside the held tissue group.
  Generate up to 24 local examples per field. Reconstruct six masks tracked
  across a single stack. Project 25 angles and three assumed slab settings
  per surface using a 5 nm output pitch and assumed 70 nm serial increment.
* The matcher runs in a separate isolated-mode Python process with a packet
  containing flank intercepts, reference metadata and reference arrays.
  Code restricts scoring to C. Fit one transverse translation, bounded to
  ±150 nm, using median endpoint displacement. Rank by mean absolute flank
  edge residual plus 50 nm times the missing fraction. Select one best
  pose per parent, retain ties and normalize exp(−distance / 35 nm) across
  the top three. A parent means a serial patch or a TEM field. The serial
  patches are correlated. Their weighted occupancy is agreement, with no
  probability calibration. Unknown support in a selected prediction yields
  an abstention. Compare with straight interpolation between inner flanks.
* The SQLite journal stores all 13 field predictions and then one lock
  before the evaluator reads the original segmentation and drawing for
  scoring. Those assets already existed in the project. The packet boundary
  prevents the matcher receiving them. Python isolated mode is not a
  filesystem sandbox. A second audit inverted all withheld intensities
  at fixed acquisition identity and tissue split, regenerated the sites
  and descriptors, checked reference membership and reran the matcher.
  Both studies reproduced 52 of 52 predictions. The synthetic check also
  perturbed reference centres and verified unchanged ranks and weights.
* After reveal, retain the image mask and all predictions separately.
  Test one pair of opposing native gradients per eligible row under each
  guide. Require agreement within 35 nm of both proposed edges and overlap
  with the original course. Empty and ambiguous rows survive unchanged.
  The numerical thresholds are provisional. Preserve unsupported transitions,
  original score products, changed pixels and each derived mask.

## Acquired outcomes

All 13 TEM fields produced four sites. Nine fields have drawings, yielding
**36 paired sites** and 15,660 evaluated native pixels. Only five sites
contained any of the 521 marked pixels. The other four acquisitions have
no manual reference. Drawing absence cannot certify an interruption.

| Method | Predicted pixels | Dice pooled over 36 sites | Sites with lower / tied / higher pixel error than automatic geometry |
| --- | ---: | ---: | ---: |
| Original released W+E mask, accessed after locking | 1,162 | 42.42% | 33 / 0 / 3 |
| Linear interpolation | 3,821 | 5.39% | 4 / 0 / 32 |
| Other-region TEM library | 1,902 | 0.00% | 22 / 0 / 14 |
| Automatic serial geometry | 2,125 | 6.73% | — |
| Drawing-guided serial geometry, exploratory | 1,473 | 6.62% | — |
| Native boundaries without guidance | 1,013 | 41.98% | — |
| Geometry-guided refinement | 1,050 | 42.39% | — |
| Linear-guided refinement | 1,050 | 42.39% | — |
| TEM-guided refinement | 1,105 | 42.19% | — |

The paired error compares binary mismatch fractions within each site.
The Dice column pools pixel counts, weighting finer acquisitions more.
The receipts also show field and tissue-group estimates. Empty unions are
undefined, so available-group means have different denominators. These
selected-window scores cannot be compared directly with the full-field
recognition benchmark. A small prediction can reduce error on undrawn
sites while missing the marked course. Geometry-guided refinement did
not improve pooled Dice over the original image mask.

T38-1 had 72.6% disagreement. The acquired mask scored 38.95% drawing Dice,
the locked prediction 29.57%, and the native revision 37.31%. It changed 112
pixels. T25-2 also changed, by 36 pixels, with no drawing to check the effect.
The remaining 50 sites retained the original mask under geometry guidance.

## What changed after seeing the failure

The [exploratory follow-up](microscopy-interplane-reference.json), study
`dd0e0712-6041-4b42-a5da-2ef5852d2d29`, selected patches with contact at
four or more central stations on the drawn serial face within 100 nm of
the axis. It reused the original 52 sites and both 2D control predictions,
checked by equality. The six patches contacted the drawing at 9, 7, 14, 9,
21 and 18 stations. This is a selection criterion. No independent serial
face remained to validate the traces.

The selected bank had lower pixel disagreement than the TEM library at
28 sites, higher at seven and a tie at one. It predicted 652 fewer pixels
than the automatic bank. Its pooled overlap fell slightly. In particular,
T26-4 fell from 68.57% to 55.17% Dice and T38-1 from 29.57% to 19.05%.
A benefit from volumetric information remains unestablished.

## Interface and verification

[Follow-up view](microscopy-interplane/prediction.png) · [Exploratory cut](microscopy-interplane/cut.png) · [Evidence panel](microscopy-interplane/evidence.png)

The live [DeepScan Pro](https://deepscanpro.streamlit.app/) initially slept.
After waking it, Edge showed a persistent model and scale sidebar, separate
visual scan, metrology and analytics states and expandable settings. The
[overall winner](https://github.com/tyh0123/RL_STEM) documents a simulation,
verification and handback workflow. Its instrument was unavailable here.
INTERPLANE keeps physical controls beside the evidence and separates a
post-reveal exploration from the locked result. The [reading record](maps/interplane-literature.md)
documents the references and transfer limits.

The 19 numerical, integrity, storage and recovery tests passed. Edge checked
the existing workspaces and the new view in a disposable backup. It switched
candidate, control, layer and source face, changed a cut, saved an exploration
and test judgment, reopened them after restart and compared original pixels.
The primary project contains no test judgments from those checks. Both
exports passed ZIP checks and product hashing, with 1,092 nominal intercept
rows each. Back up native arrays and SQLite separately for full restoration.

Remaining work includes serial identity on independent tissue, calibration
of the native boundaries, site selection with better marked-course coverage,
multi-orientation sampling and blinded biological event labels. The new
procedure is numerical. The earlier VLM choices were made for whole-profile
matches. No agent decision is attributed to this conditional study.
