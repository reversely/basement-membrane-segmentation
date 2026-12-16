# Phase 3 · Grounding hypotheses

**Objective. Improve automatic segmentation of the basal lamina in human lung electron micrographs.**

Every method receives the same test. Given a whole, unmarked image, how closely does its predicted mask agree with the supplied drawing? Use **Dice** as the common score. Report precision and recall to distinguish extra predictions from omissions.

## Two hypotheses guide the work

**Robustness.** Using surrounding tissue as well as local appearance should reduce omissions and departures from the marked course as contrast, magnification and direction change. Test whether correcting those errors improves whole-field Dice on held-out regions.

**Usefulness for morphological review.** Errors in the course of the membrane can distort what a reader would measure. Correcting those errors should improve the segmentation and preserve more of the original image evidence. Check both effects on the same stretches.

| Segmentation error | Why it matters for review | What to check alongside Dice |
|---|---|---|
| A faint stretch disappears | A continuous band can appear interrupted | Where the prediction breaks and how much marked length is lost |
| The trace takes a shortcut | A bend can disappear from the measured shape | Displacement and deviation from the drawn course |
| The trace follows an adjacent line | A transverse profile samples different tissue | How the profile changes when the sampling position moves |

**For each change, ask three questions.** Did segmentation improve overall? Which errors changed? What difference did that make to the observation? For example, filling a gap can raise Dice while hiding a local change in appearance. Record both effects.

[Phase 1 · Available evidence](NOMAD_Phase_1.md) · [Phase 2 · Methods and rationale](NOMAD_Phase_2.md) · [Phase 4 · Scoring protocol](NOMAD_Phase_4.md) · [Phase 5 · Agent decisions](NOMAD_Phase_5.md)
