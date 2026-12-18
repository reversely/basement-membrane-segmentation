# Five-region comparison for example-selection

[Source trial](../example-selection/protocol.md) · [Development scores](../example-selection/results.json) · [Assignment](../../cycles/model-investigations/assignments/example-selection.json) · [Shared protocol](../../cycles/model-investigations/five-region.md)

The common protocol fixes admission, training, controls, endpoints and reporting for every area. This investigator interpretation was recorded before fitting.

## Evidence

Score-based weighting improved equal-region Dice by 0.279 percentage points over W+E and 0.779 points over permuted weights. Precision improved by 0.208 and 0.653 points respectively. Dice exceeded W+E in all four regions and six of eight fields. The strongest evidence supports a modest improvement in agreement with existing paint. Against W+E, recall barely changed, faint reach fell 0.362 points and Q10 fell 0.104 hits. Lower Err and displacement are encouraging auxiliary results. The fixed five-region comparison is warranted, with the development repeat kept separate.

## Alternative explanation

Permutation may damage an otherwise effective uniform fit, exaggerating the apparent value of score-based selection. Region 4 gained 2.667 Dice points against permutation but only 0.106 against W+E. In region 2, image 4 lost 1.229 Dice points and 2.293 recall points against permutation despite beating W+E on Dice. Images 1 and 8 lost Dice against W+E, and image 3 lost against permutation. High-scoring unmarked pixels may include omitted or displaced membrane paint. Suppressing these predictions could improve measured precision while reducing faint reach.

## Investigation

Freeze the existing hard weighting rule and within-field permutation. Rotate through all five region groups, fitting hard, permuted and fresh uniform W+E on four groups and validating on the fifth. Derive weighting scores using training data only. Evaluate original and overlapping grids, calibrating each fitted arm separately for each grid on the four training groups. Preserve all paired field results and average fields within regions before weighting regions equally. Compare overlapping hard Dice first with archived W+E overlap. Report original-grid results, precision, recall, F, P, R, Q10, missed_nm, Err, displacement and unmarked predictions separately.

## Prediction

Overlapping hard will exceed archived W+E, fresh W+E and permuted overlap on equal-region Dice. Precision will exceed both fresh controls. A repeated image 4 loss against permutation accompanied by lower recall and faint reach would qualify even a mean win as a field-dependent tradeoff. A loss there against fresh W+E too would strengthen concern about suppressing useful membrane predictions.

## Matched control

Use identical folds, training coordinates, class mass, representation, fitting procedure and calibration protocol across fresh arms. Permute the same weights within each field to isolate score assignment. Fresh uniform W+E tests whether refitting explains an advantage over the archive. Keep archived overlap unchanged.

## Rejection rule

A nonpositive overlap Dice delta against archived W+E fails the primary comparison. A tie or loss against either fresh overlap control precludes attributing improvement to score-based weighting. A precision tie or loss against either fresh control leaves the precision prediction unsupported. Auxiliary or original-grid gains cannot rescue a failed overlap comparison. Retain all field reversals in the interpretation.
