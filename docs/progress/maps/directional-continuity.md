# Directional continuity improved overlap and failed the localization test

[Decision](../threads/directional-continuity.md) · [Field inspector](http://127.0.0.1:8765/research?area=representation&thread=directional-continuity#profiles) · [Protocol and flowchart](../cycles/profile-localization/protocol.md) · [Field counts and endpoints](../experiments/directional-continuity/results.json)

**Keep the current five-region model.** A single step along estimated
tangents slightly improved Dice against the frozen middle block. The
shuffled orientation control preserved contrast more accurately on both
training draws. On T46 the first draw also lost profile fidelity at equal
recall. Either failure rules out a claim of consistent improvement.

## What the harness did on 17 December 2026

| UTC | Evidence and action |
| --- | --- |
| 12:57 | The [depth reviewer](../cycles/model-investigations/refinements/encoder-depth-repeat/followup/review.json) proposed following image tangents after a Dice gain coincided with worse localization. |
| 13:28 | [New controls](../cycles/model-investigations/fusion-controls/encoder-depth-repeat/report.json) could not attribute the depth advantage to the spatial gate. |
| 15:39 | The [source check](directional-sources.md) reproduced 32 held projections and the 48 training projections used for eight original calibration sweeps. |
| 15:55:58 | A separate [investigator](../cycles/profile-localization/assignment.json) checked the complete design and authorized one comparison. |
| 15:56:08 | The controller [registered](../cycles/profile-localization/registrations.json) both draws and every arm together. It dispatched the comparison at 15:56:30 after numeric slots opened. |
| 16:04:26 | All 24 jobs committed once each. Eight training-only locks preceded eight clean prediction jobs. Only then did the eight assessments read the held drawings. Total job time was 457.91 seconds, with 453.41 CPU seconds and 1.345 GB stored. No new heads were fitted. |
| 16:04:52 | The [score reader](../cycles/profile-localization/interpretation.json) discussed the shuffled control, field reversals and shared-site sensitivity, then requested two targeted searches. |
| 16:05:33 | The [Valency review](../cycles/profile-localization/followup/review.json) screened ten records. Its proposed controlled perturbations fall outside the [acquired-data scope](../cycles/profile-localization/disposition.json). |

## Which comparison changed the conclusion?

The table reports aligned minus comparator. For error, a negative value
favors alignment. Error is the mean of eight field medians, in image grey
levels. For Dice, a positive value favors alignment. Fields are averaged
within each of four regions, then regions equally. T28 stayed outside
both draws. These are development results on previously studied images.

| Operating point | Draw | Comparator | Error change | Dice change | Relative Dice |
| --- | ---: | --- | ---: | ---: | ---: |
| 50% marked recall | 1 | Block 6 | −0.185 | +0.710 pp | +1.66% |
| 50% marked recall | 1 | Shuffled axes | +0.304 | +1.909 pp | +4.59% |
| 50% marked recall | 2 | Block 6 | −0.180 | +0.519 pp | +1.20% |
| 50% marked recall | 2 | Shuffled axes | +0.125 | +1.013 pp | +2.37% |
| Frozen training cutoff | 1 | Block 6 | −0.278 | +0.427 pp | +1.07% |
| Frozen training cutoff | 1 | Shuffled axes | +0.179 | +2.606 pp | +6.94% |
| Frozen training cutoff | 2 | Block 6 | −0.196 | +0.328 pp | +0.84% |
| Frozen training cutoff | 2 | Shuffled axes | +0.092 | +1.462 pp | +3.86% |

At equal recall the aligned filter beat five of the six required
comparators on error in each draw. The remaining loss survives a direct
check of which sites were reached. Restricting each pair to sites reached
by both arms at all contributing cutoffs gave mean error changes of
+0.309 and +0.222 grey levels against shuffling. Against block 6 on the
corresponding common sites they were −0.180 and −0.170.

## How to inspect the reversal

Open [T46 on the repeated draw](http://127.0.0.1:8765/research?area=representation&thread=directional-continuity&field=T46&draw=fusion-encoder-depth-repeat&control=shuffled#profiles).
At the frozen cutoff the error difference against shuffling is −0.106.
At common recall it is +0.510. The first comparison uses two real
predicted masks. The second interpolates measurements using the drawing.
No interpolated mask is displayed. Select block 6 and the first draw
to inspect the +0.263 guard failure. T44 improved against block 6 in
both draws.

The visible browser check exercised both draw and comparator selectors,
the native image links and desktop and mobile widths. The sealed-state
test denied all 14 keys before publication. After release, the test
reconstructed every T46 overlay from its original plane and training cutoff.
These checks establish what the viewer displays. They do not identify
the true anatomical membrane outside a partial drawing.
