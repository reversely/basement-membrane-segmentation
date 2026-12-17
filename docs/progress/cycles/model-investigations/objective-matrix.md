# Does additional positive supervision still help when the classifier improves?

[Five-region factorial](../../threads/five-joint-t28-0.md) · [Training objective](../../threads/loss-five-nonlinear-head-layout.md) · [Site comparison](specificity.md) · [Policy](objective-matrix.json)

The best joint result reached 48.398% Dice. Its T40 precision rose by 25.01 points while recall fell by 14.21 and Dice by 4.12 relative to archived overlap. The centerline penalty separately gained 0.986 points over the same unweighted tanh classifier. Its contribution may overlap with the effects of positive weighting and encoder depth. The separate score gains do not predict their sum.

The [combination investigator](transfers/joint-t28-0/report.json) also requested a precision-matched test on previously unstudied fields. That needs new tissue and remains a separate question. This comparison is explicitly exploratory on the same nine images. It cannot answer the independent transfer question or influence an adaptive outer search.

## What opens the experiment?

Use completed, signed five-region training and combination decisions with the same parent, study, samples and classifier. Reconstruct every required Dice difference from the released native pixel counts. Every candidate must have beaten all its own prespecified controls in unrounded mean overlap Dice. A loss or tie stays closed. Include supported secondary cases even if the original primary failed. A previous rejection of a mechanistic explanation stays in the record.

Each additional objective is considered separately. The original centerline objective must have passed the signed implementation review. The uniform foreground alternative must have passed its own registered four-control comparison and have its own completed review. Do not replace one with the other after reading a new result. Both run if both qualify. Count-matching determines attribution separately. The original neural parent is held fixed in the entire matrix.

Give the area investigator all signed decisions and measured effects for that comparison. Ask for competing explanations, a testable interaction, two public Valency queries and an explicit risk. Require screening of every distinct returned work, with the transfer limits, control and refutation recorded. An investigator may defer if the registered crossed intervention and the available inputs cannot answer the question. No subset selection by the investigator.

## Which models are fitted?

For every eligible parent containing the nonlinear head, enumerate every subset of its additional factors. Cross each distinct nonempty subset once with the approved objective. Controls shared by more than one candidate are fitted once. The empty subset with that objective already exists. Reuse the original predictions of all untreated combinations and the trained objective by itself. Keep a weaker base such as difficult examples plus head when needed to interpret a larger crossing. Its status stays control-only unless it qualified separately.

With three optional factors the upper bound is seven models per region, or 35 fits per objective across the five groups. Reserve all the fits for a complete comparison together. The two possible objective families share a ceiling of 70 fits. The fitted factors keep their original meanings.

- Course coverage reweights only the painted training rows.
- Difficult examples reweight only the unmarked rows. Keep the original teacher.
- Encoder depth substitutes the same frozen intermediate readout on both ordinary and penalty rows.
- The penalty uses exactly the signed implementation, with unit weight and per-drawing normalization. Use the original thinned indices or the registered cached foreground indices. All rows must come from training fields.

Match the parent’s feature hashes, sample indices, per-class mass, scaler, initialization, seed, minibatch permutations, optimizer and update count. Recompute thresholds separately on training fields for both grids. Seal the complete prediction set before seeing any evaluation.

## How is a gain decided?

Freeze the primary as the highest scoring supported untreated parent. Resolve an exact tie by arm ID. Score original spacing secondarily. On the overlap grid require positive equal-region Dice changes against archive, fresh refit, head, the added objective alone, the untreated parent, the strongest supported untreated parent and every immediate removal of a modifier while retaining the objective. This prevents a positive single effect from being credited to the interaction.

For each case report Dice, precision, recall, relative gain, the five regional changes, longest omissions, faint reach, route preference, profile error and ten-slot retrieval. Compute the interaction as the objective’s effect with those modifiers minus its effect on the head alone. Positive and negative effects keep their signs. An overall Dice gain can coexist with a loss in one region or worse morphology. The investigator receives the full result for interpretation including reversals and the strongest contrary result. Preserve a failed primary even if another supported crossing leads.

```mermaid
flowchart TD
    A["Published joint cases"] --> B["Reconstruct every paired comparison"]
    C["Reviewed positive supervision"] --> B
    B --> D{"Both positive on identical folds?"}
    D -->|No| E["Close with the failed comparison"]
    D -->|Yes| F["Agent reviews scores and competing explanations"]
    F --> G["Two Valency queries and complete screening"]
    G --> H{"Question feasible with existing drawings?"}
    H -->|No| I["Defer and name missing observation"]
    H -->|Yes| J["Freeze primary and reserve union of all subsets"]
    J --> K["Fit each missing objective and modifier combination"]
    K --> L["Training calibration and complete two-grid prediction barrier"]
    L --> M["Whole-field effects and interactions on all five regions"]
    M --> N["Rank supported candidates and interpret every loss"]
```
