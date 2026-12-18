# Can training weights recover more of the drawn course?

The [earlier morphology review](../../README.md) proposed `course-weighting`. This round examines whether a comparison is warranted and which controls it needs. The [retrieval thread](../../../../threads/retrieval.md) separates missed search responses from suppression and ranking. The [overlap thread](../../../../threads/overlap.md) reports a Dice increase with some local losses. Those are separate findings. A review target lost to suppression supplies no evidence of a missed course in the calibrated mask.

## Existing predictions to inspect

Use the T28-excluded search in `inner01`. Compare the registered overlapping W+E map with the original W+E map on the same validation fields, with the same head and each map’s own previously selected training cutoff. Include all four development groups. Exclude all T28 data, previously released fixed comparisons and other search results. Reconstruct the second draw only from committed predictions. The same images on a different draw are a sensitivity check.

Before opening the length results, operationalize the existing trigger, recurrent losses of continuous marked length. Use the [Phase 4 §4A1](../../../../../NOMAD_Phase_4.md) longest missed run in nm on each reference chain in the calibrated binary mask. Compute overlap minus original on each chain, then the mean over chains within each field and the mean over fields within each validation region. A positive regional difference indicates longer omissions. Require positive differences in at least two distinct regions on the original draw under the [Phase 5 §5.1](../../../../../NOMAD_Phase_5.md) recurrence rule. Report the same signs on the second draw and flag disagreement. Do not replace the rule after seeing the measurements.

Keep total missed length, number of affected chains, the single longest omission and the number of wholly missed components as diagnostics. A long omission present in both arms is an absolute failure. It cannot establish deterioration after changing the grid. A loss of marked pixels could also mean a narrower response without a missing centreline. Keep the shared whole-field Dice, precision and recall comparison visible.

## Evidence search

Use [four registered Valency searches](queries.json) of up to ten records each. Query only public PubMed, arXiv and bioRxiv records. No clinical images, search identifiers or measurements leave the workspace. Look for the following evidence in priority order.

1. Paired changes in location-specific training weights under a fixed pixel classifier or frozen representation, with thin structures or microscopy preferred.
2. Weighting by centreline, represented length or width, compared with uniform pixel weighting.
3. Controls that distinguish changes in spatial emphasis from changes in class mass, threshold or calibration.
4. Counterevidence about diameter bias, large connected components and losing precision or field coverage.

Record each unique ID, match duplicate publications by DOI or shared report, and distinguish new evidence from the prior morphology review. Retain a study only for a specific control, mechanism, transfer limit or adverse finding. Report what is actually visible in the abstract. Treat a change of loss, network and sampling together as indirect evidence. A result on a vessel tree cannot establish true anatomical continuity in a lung image.

## Decision

The first decision concerns recurrent errors on the registered parent. The second concerns the plausibility of the weighting mechanism. Document a matched comparison for the existing proposal without creating a duplicate proposal. An eligible question still requires a prospective training policy and independent assessment. This review neither launches nor authorizes a fit.
