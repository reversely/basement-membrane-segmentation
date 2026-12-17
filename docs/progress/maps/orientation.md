# Does exchanging the image axes recover missed basal lamina?

17 December 2026 · [INTERPLANE](../../INTERPLANE.md) · [Released depth comparison](../experiments/five-split-depth/results.json) · [Grid evidence](context.md) · [Valency review](../literature/orientation/README.md)

**Proposal for admission.** Test one exact transpose of each encoder view. The first question is whether changing the view changes localization. The second is whether combining views beats each one on its own. No transposed output or score has been produced for this proposal.

The [original discussion](../../agent_log.md#L3364) suggested test-time geometric changes as a way to measure sensitivity. Here the hypothesis concerns agreement with the basal lamina drawing. The original image-derived segmentation remains available. Physical edges, width, geometry and conditional recovery of hidden targets require separate experiments. A transpose uses the same acquired pixels and supplies no additional biological observations.

## What the released scores show

The [original overlap study](../../../artifacts/reports/overlap01/comparison.json) increased W+E Dice from 41.04% to 43.59%, with gains in four regions. T26 lost 6.34 recall points. The [grid investigation](context.md#where-the-jump-went) found nearly equal gains near and away from seams on the first development draw. That weakens a seam-only account. It leaves open whether changing the orientation with the crop held fixed would help.

For the stronger [late control](depth-readouts-result.md), I verified the published registration and result digests and recomputed the following comparison from the nine field records. Each row gives **overlap minus original** for the same two frozen heads. The two grids use their own training cutoffs. Changes in rates use percentage points. A positive omission change is worse.

| Region | Drawn fields | Dice | Precision | Recall | Omission (nm) |
|---|---|---:|---:|---:|---:|
| T01 | T05, T11, T17 | +1.854 | +1.641 | +1.962 | −63.706 |
| T24 | T26 | +0.932 | +1.779 | +0.142 | +131.019 |
| T28 | T28 | +2.475 | +0.422 | +2.932 | +1.559 |
| T32 | T38, T39 | +0.244 | −0.226 | +2.604 | −71.102 |
| T40 | T44, T46 | +2.545 | +0.145 | +2.367 | −159.884 |
| **Equal regions** | **9** | **+1.610** | **+0.752** | **+2.002** | **−32.423** |

Dice rose from 50.694% to 52.304% (+3.175% relative). Precision moved from 59.808% to 60.560%, recall from 52.173% to 54.175% and mean omission from 753.151 to 720.728 nm. The average Dice change in seam bands was +1.606 points and in interiors +1.567 points. All nine fields gained Dice and recall. T17, T26 and T28 had longer missed stretches. T38, T39 and T46 lost precision. A larger score can hide each loss.

Across 37,748,736 pixels, the original grid selected 803,592 and overlapped 410,772 of 846,152 marks. Overlap selected 815,959 and reached 427,979 marks. The difference of 17,207 is a **net** count. Identifying exactly which marks changed requires paired masks. The headline averages fields within regions and weights each region one fifth.

## Proposed numerical trigger

Rebuild each Dice as twice the intersection divided by the sum of painted and predicted counts from `results.fields[field].metrics[arm].whole`. Use `extra[arm]` for omission. Check the [registered folds](../experiments/five-split-depth/registration.json), [manifest](../../reference/nomad_inputs.json), scores and thresholds. Require all of the following on the prior release.

1. Late overlap exceeds late original in equal-region Dice and recall, with both rising in a majority of the five regions. Five regions qualified.
2. On both grids late beats its block 6 parent in mean Dice but has longer mean omission. Late gained 2.578 and 3.497 Dice points. Its mean longest missed stretch per chain increased by 165.052 and 71.335 nm, original and overlap respectively.
3. At least two of the same regions lose recall to block 6 on both grids. T01 lost 6.845 and 5.155 points. T28 lost 4.848 and 2.156. The T28 overlap gain above is relative to late original. Against block 6 overlap, late lost 0.176 Dice points and added 174.799 nm of omission.

These proposed gates describe a repeatable loss alongside sensitivity to view aggregation. They were formulated after inspecting earlier outcomes. No orientation effect follows from that observation. An independent investigator must assess the forecast, controls, cost and strongest alternative before a new registration.

## Keep the tissue and the window fixed

The [Valency screen](../literature/orientation/screen.json) supports testing whether the two orientations make complementary errors. A single orientation may dominate. Calibration alone could move the operating point, or both views could miss the same weak course. Test these alternatives without changing the weights, number of heads or represented tissue.

| Arm | Exact operation | Role |
|---|---|---|
| A · acquired | Reproduce the original late average separately for each grid | Active control |
| T · transpose | Exchange rows and columns of each completed 448 × 448 encoder tile. Restore spatial axes before combining with native features | Orientation control |
| M · mean | Compute the pointwise float32 arithmetic mean of A and T after each map is complete | Sole primary on overlap |

* Use the existing five group exclusions. Verify both fitted states, scalers, source identities, held membership and physical pitch. The nine image axes have equal lateral steps within each field. Reuse the original nine [native channels](../../../src/nomad_harness/methods.py) in acquired coordinates. This isolates the encoder response and avoids differences from exchanging the order of separable native filters.
* Preserve the [original reflected support](../../../src/nomad_harness/encoder.py), 112 px halo, 224 px cores, origin, normalization and [112 px overlap grid](../../../src/nomad_harness/grid_features.py). Each image supplies 19 × 19 dense origins, of which 10 × 10 also supply the original grid. Extract blocks 6 and 12 in the same frozen pass. Transpose the two spatial axes of the normalized 18 × 18 token crop back before the standard [native projection](../../../src/nomad_harness/five_models.py). The same operation on a complete square crop undoes the axis exchange. Keep the original bilinear expansion and crop partial cores in acquired coordinates. There is no geometric resampling of acquired pixels.
* Preserve per-view nonlinear logits and overlap accumulation, then the [late mean](../../../src/nomad_harness/frontier_prediction.py) of the two completed depth maps. Do not use block 9, which has a similar name in the extraction code. Retain both maps, the mean, absolute disagreement and their identities. Bind transformed tokens to the input checksum, encoder, crop, grid and transform. Verify double transpose restores input bytes, identical origin coverage, cropped dimensions and archived A scores. Count 3,249 additional transposed encoder views with verified label-free reuse across folds. There are 36 training and nine held field assignments. Record actual CPU time, storage and retries.
* Apply [the same training-only cutoff sweep](../../../src/nomad_harness/metrics.py) to each fold, grid and arm. Preserve tied scores and the higher-cutoff rule. Also evaluate all three at A's original training threshold for that fold and grid. This isolates sensitivity to recalibration. Persist both policies before assessment. No held-field optimization, selection among views or refit.

## What would reject the forecast?

```mermaid
flowchart TD
    A["Check the three prior conditions"] --> B{"All met and admitted?"}
    B -->|No| C["Record reason and stop"]
    B -->|Yes| D["Freeze sources, transposition, criteria and cost"]
    D --> E{"Acquired replay exact and support identical?"}
    E -->|No| F["Unresolved and retain discrepancy"]
    E -->|Yes| G["Seal maps and training cutoffs on both grids"]
    G --> H["Independent scoring on the nine drawings"]
    H --> I{"Does the mean beat both single views?"}
    I -->|No| J["Reject complementary averaging"]
    I -->|Yes| K{"Does the gain survive shared cutoff and region checks?"}
    K -->|No| L["Report operating point or concentration sensitivity"]
    K -->|Yes| M{"Did recall or omission deteriorate?"}
    M -->|Yes| N["Record coverage tradeoff and withhold promotion"]
    M -->|No| O["Support exploratory localization and request separate review"]
```

Proposed decision before registration. Require M to beat both A and T in unrounded equal-region overlap Dice, gain against A in at least three regions, remain positive against A after omitting any region, and beat A on the original grid. Require a positive overlap Dice change against A at the shared A cutoff too. Ties fail strict improvements. Withhold advancement for lower equal-region overlap recall or longer [mean chain omission](../../../src/nomad_harness/course_trial.py) relative to A. Report every precision change and mark any decline, even when the other criteria pass. Report T01 and T28 explicitly, including a failure to recover their recall relative to block 6. A missing comparison stays unresolved.

Release field and regional scores, relative and absolute changes against both controls, selected area, lost and recovered marks, and changes inside and away from seam bands. Retain the four membership classes for paired decisions. Compare disagreement to missed marking at the same native coordinates. Disagreement measures sensitivity to this particular axis exchange. It cannot certify general rotation robustness or calibrate anatomical uncertainty. Chain omissions include ends. Preserve apparent interruptions for review. Any later context-only experiment must censor the complete hidden support **before** constructing either view.
