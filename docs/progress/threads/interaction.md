# Does the encoder change the brightness effect?

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=interaction)

**Mixed** · With T40 excluded, the local gain shrank by 0.421 percentage points after adding the encoder. The global control reversed in the opposite direction. The local combination lost to W+E. This is a retrospective contrast in one search, with no causal claim.

## What would distinguish the explanations?

If the local brightness signal supplies the same independent benefit on both parents, the two absolute Dice gains should agree.

Use the same training coordinates and four validation regions for W, local, global, W+E, local+E and global+E. Subtract each native gain from the corresponding joint gain. Record both changes and their difference.

## How much does the second change add?

T40 excluded · seed offset 0 · 4 matched folds. The last column is the brightness effect on W+E minus the effect on W.

| Channel | W | W + channel | Native gain | W+E | W+E + channel | Joint gain | Interaction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-local | 13.65% | 14.03% | +0.38 pp | 37.21% | 37.18% | -0.036 pp | -0.42 pp |
| B-global | 13.65% | 12.70% | -0.95 pp | 37.21% | 37.28% | +0.066 pp | +1.02 pp |

The global channel is a negative control. Only a complete set of matched arms can enter this table. The underlying coordinates are identified in the [inner receipts](../../../artifacts/reports/inner01/inner-receipts.json).

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-local+E vs W | T40 excluded · Seed +0 | 13.65% | 37.18% | +23.53 pp | +172.40% | +28.72 pp | +5.52 pp | 4/4 |
| B-local+E vs B-local | T40 excluded · Seed +0 | 14.03% | 37.18% | +23.14 pp | +164.93% | +28.43 pp | +5.59 pp | 4/4 |
| B-local+E vs W+E | T40 excluded · Seed +0 | 37.21% | 37.18% | -0.036 pp | -0.097% | -0.075 pp | +0.069 pp | 1/4 |
| B-global+E vs W | T40 excluded · Seed +0 | 13.65% | 37.28% | +23.63 pp | +173.16% | +29.37 pp | +4.10 pp | 4/4 |
| B-global+E vs B-global | T40 excluded · Seed +0 | 12.70% | 37.28% | +24.58 pp | +193.62% | +29.95 pp | +3.30 pp | 4/4 |
| B-global+E vs W+E | T40 excluded · Seed +0 | 37.21% | 37.28% | +0.066 pp | +0.18% | +0.57 pp | -1.35 pp | 3/4 |

[inner01 / adaptive-receipts.json](../../../artifacts/reports/inner01/adaptive-receipts.json)

## Next decision

Keep the missing replications visible. A changed input to the encoder tests a different mechanism from a downstream channel. The broader prospective matrix remains paused.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Measured** · [Test brightness alignment at the encoder input](../literature/agenda.md#encoder-alignment)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

**Requires evidence** · [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](../literature/agenda.md#gradient-histogram)

First complete encoder-alignment. In at least two validation regions of one search, the ordinary histogram must reduce mean gray-distribution distance relative to affine yet lose both Dice and faint reach to affine. Review clipping and level mergers per field before a separate registration and budget decision.

## Worklog

### The local brightness gain shrank by 0.421 points with the encoder

2026-12-16 · 23:06 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2306-et--the-local-brightness-gain-shrank-by-0421-points-with-the-encoder)

One existing development search contains all six matched arms. With T40 excluded, W scored 13.647% and local brightness scored 14.032%. W+E scored 37.211% and its local variant scored 37.175%. The relative effect of adding the local channel went from +2.820% to −0.097%. The absolute interaction was −0.421 percentage points.

## Related questions

- [Brightness with the encoder](joint-brightness.md)
- [Local brightness on native features](brightness.md)
- [Controlled combinations](interactions.md)
