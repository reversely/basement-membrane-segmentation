# Microscopy interface verification · 17 December 2026

The [v3 brief](../NOMAD_Complete_Implementation_Brief_v3.md) sets the design question.

> Can AI learn how basement membrane morphology is expressed across different electron microscopy techniques, and use that relationship to improve the automated quantification and discovery of structural variations?

The [join investigation](microscopy-join.md) owns the experimental protocol and worker results. This record covers the existing Flask application, migration, native viewers, calibrated geometry and the browser client of that API. The segmentation study on port 8765 remains separate.

## Two runs verified in Edge

The [current offline run](http://127.0.0.1:8766/?collection=2b46778b35936775efa4d2d1&view=virtual&batch=f92c6294-c852-4e3d-9cee-ee2cf1802e95&trial=0a3abcf7-55e7-4585-b6e1-68722fa1fd5d) completed with 24 intervals and six patches. The browser suite passed again on a disposable copy of this run. The [T05-width cut](microscopy-ui/offline-cut.png) shows a 46.83 nm median absolute width residual over 20 jointly measured stations for S05. The mask touches an expert mark at all 21 stations. This is a row contact check, with no estimate of boundary accuracy. The [replayed branch](microscopy-ui/offline-replay.png) contains a test decision.

The earlier VLM run (`d85f6da1`) used different masks. The remaining captures and the intervention results below refer to that earlier run. The 13 storage, geometry and scientific checks passed with `python -m pytest microscopy/checks.py microscopy/check_science.py -q` in the locked microscopy environment. Node syntax checks passed on all eight browser modules.

## What opens

The [collection](microscopy-ui/collection.png) resolves images from the registered manifest and intervals and patches from the explicitly commissioned run. The tested project contained 13 TEM fields, seven serial planes, 23 measured TEM intervals and six candidate surfaces. Select a measured interval to see its saved comparisons or choose a raw field. No acquisition is selected on first open.

The old app created a question, paired fields, a selected section, two profile lines and custom camera positions in its initial state. Its layout, correspondence panel, notes, profile legend and undo path could reintroduce parts of the example. Those paths and the estimated cross-magnification footprint were removed. The only available linked magnification navigation comes from actual manifest repeat translations. The browser has no production fixture imports, service worker or generated profile arrays. Static UI and JSON responses bypass caches. Immutable tiles use the collection digest.

The SQLite upgrade archives the previous row, including its original client or revision metadata, in `legacy_archive`. It distinguishes the old formats by collection provenance, example flags, endpoint fingerprints and generated question signatures. Edited profiles and authored text remain associated with the original collection and revision. Ambiguous camera-only changes remain recoverable in the archive. Old revision numbers remain reserved. The previous browser draft and pending-save keys are archived on upgrade before removal. The archive is outside normal history, exports and session restoration. To inspect an uncertain record, open a backup of the database read-only and query `SELECT collection, kind, id, original FROM legacy_archive`. Review provenance before manually recovering a note or line. Never copy the entire old snapshot into an active draft.

The local installation initially contained one old camera draft and no saved revisions. After upgrade it had one archive row, zero active drafts from that snapshot and no test-authored judgments. Test changes used a disposable SQLite backup with hard links to content-addressed arrays.

## Browser checks

| Check | Observed result |
|---|---|
| [Empty](microscopy-ui/empty.png), single modality, [upgraded](microscopy-ui/upgraded.png) | Opened empty, imported images with generated identifiers and unequal pitches, navigated a four-plane serial-only collection and recovered an edited browser profile and note twice. Forced an unavailable run endpoint and a stale trial URL. Neither produced a cut. |
| [TEM](microscopy-ui/tem.png) and [serial](microscopy-ui/serial.png) | Opened exact source revisions, toggled the automated mask, drew a region and native profile, exported a saved revision, stepped the stack and returned to a comparison. |
| [Original cut](microscopy-ui/cut.png), [31° preview](microscopy-ui/tilt.png), [original reopened](microscopy-ui/original.png) | T05-width remained the target. Orbit kept the computed image identical. Changing the slab angle changed the image. Escape restored it. A delayed request for the original could not replace the next selected patch. |
| [Alternative cut](microscopy-ui/preview.png), [source contour](microscopy-ui/contour.png), [replayed decision](microscopy-ui/replay.png) | Saved a branch from the competing S02 patch at 18°, 14 nm axial offset and 54 nm slab thickness. Recorded an unresolved test disposition. After process restart and removal of the local draft, the server checkpoint recovered the branch and decision. Both saved projections matched their original canvas bytes. |
| Reverse retrieval | Opened a surface without a TEM target and retrieved TEM intervals using that cut. Tested the candidate evidence and effect panels. |
| [Withheld patch](microscopy-ui/revision-0.png) and [revised contour](microscopy-ui/revision-1.png) | Opened two separate real-data reruns in the intervention workspace. For T05-width, S02 became first after withholding S04 and after expanding its central contour. The earlier test disagreement stayed linked to the old trial. |

Acquired images are native EM evidence. Colored masks and reconstructed surfaces are estimates. The gold crop is computed occupancy, with unsupported pixels hatched. The 70 nm section increment in this run was assumed. TEM and serial data are unpaired. In T05-width the leading virtual section achieved a 0 nm median absolute width difference while the supplied drawing contained **zero marked stations in the interval**. The result demonstrates agreement between two estimated profiles and gives no independent confirmation of membrane identity. Simulation scores are separate in Run details.

## Verification and limits

Windows Edge ran at 1.25 device scale with a 1440 × 900 viewport and overflow checks at 1366 × 768, 390 × 844 and 1536 × 960. See [operating commands](../handoff/OPERATIONS.md#microscopy-workspace). The storage tests include two migration passes, edited and unedited old revisions, rejection of obsolete saves, reimport under identical filenames, empty manifests, missing faces, calibrated geometry, native sampling and revision races. The browser test requires an existing completed mixed run with at least two eligible surfaces. Set `MICROSCOPY_CAPTURES` to a new directory to capture a test pass.

Observed [WEBKNOSSOS](https://webknossos.org/datasets/Demo_Organization/liconn_expid146) in Edge with its coordinate URL, spatial views, layer controls and depth navigation. Reviewed [MoBIE collection tables](https://mobie.github.io/tutorials/mobie_collection_table.html), [CLEM](https://mobie.github.io/use-cases/clem.html), [napari layers](https://napari.org/stable/getting_started/layers.html) and [Amira interaction documentation](https://documents.thermofisher.com/TFS-Assets/MSD/manuals/users-guide-amira-software-6-5.pdf#page=172). Only WEBKNOSSOS was exercised as a live third-party instrument. Local desktop installations, the separate AFM example and REA were unavailable. The physical controls follow the written brief.

Remaining interface work includes verification of live agent following during a concurrent edit, explicit agent refinement requests beyond the commissioned policy, standalone committed targetless cuts, arbitrary contour tracing, validated cross-magnification alignment, calibrated uncertainty, group commissioning, independent deployment testing and the 30-minute latency and memory study. The follow panel reads recorded follow-ups separately from the human cut and updates on new run events. The browser test exercised a completed run. Corrections use intercept edits or contour rejection in a derived run. Replay and numerical retrieval work without a live model. No clinical interpretation or improvement in blinded review has been established.
