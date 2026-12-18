# Brightness with the encoder

[Research map](../research-map.md) · Contrast and physical scale · [Open in the dashboard](http://127.0.0.1:8765/research?area=robustness&thread=joint-brightness)

**Discard** · Local scaling lost to both W+E and the matched global addition. The native result did not transfer to this parent in the one eligible search.

## What would distinguish the explanations?

A native brightness correction adds useful information to W+E.

With T40 excluded, compare W+E against local and global single-channel additions using matched coordinates across all four splits.

## Paired results

Fields are averaged within regions. Each region then has equal weight. Relative change divides the Dice difference by the parent mean. Wins count positive regional Dice differences. The repeated training draws use the same fields.

| Comparison | Scope | Parent Dice | New Dice | Change | Relative | Precision Δ | Recall Δ | Wins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-local+E vs W+E | T40 excluded · Draw 1 | 37.21% | 37.18% | -0.036 pp | -0.097% | -0.075 pp | +0.069 pp | 1/4 |
| B-local+E vs B-global+E | T40 excluded · Draw 1 | 37.28% | 37.18% | -0.10 pp | -0.27% | -0.65 pp | +1.41 pp | 1/4 |

### Did the same change help review?

| Comparison | Scope | Recovery Δ | Faint reach Δ | Route preference Δ | Ten-slot retrieval Δ |
| --- | --- | --- | --- | --- | --- |
| B-local+E vs W+E | T40 excluded · Draw 1 | -0.025 pp | -0.43 pp | -0.81 pp | -2.26 pp |
| B-local+E vs B-global+E | T40 excluded · Draw 1 | +0.49 pp | -0.016 pp | +0.086 pp | -5.39 pp |

[inner01 / assessment-evidence.json](../../../artifacts/reports/inner01/assessment-evidence.json)

## Next decision

Require an explanation and a new discriminator before another brightness refit on this parent.

[Screened literature and proposals](../literature/robustness/README.md) · [Screening decisions](../literature/robustness/screening.json)

**Measured** · [Test brightness alignment at the encoder input](../literature/agenda.md#encoder-alignment)

Histogram changed Dice by -6.157 pp against the parent (-16.55% relative) and -5.945 pp against affine. Faint reach changed by -0.908 pp against the parent and -2.562 pp against affine.

**Requires evidence** · [Does weighting gray levels by local gradient reduce sensitivity to tissue coverage?](../literature/agenda.md#gradient-histogram)

First complete encoder-alignment. In at least two validation regions of one search, the ordinary histogram must reduce mean gray-distribution distance relative to affine yet lose both Dice and faint reach to affine. Review clipping and level mergers per field before a separate registration and budget decision.

## Worklog

### The local channel lost its advantage alongside the encoder

2026-12-16 · 21:18 ET · Result · [Full entry](../research-journal.md#2026-12-16--2118-et--the-local-channel-lost-its-advantage-alongside-the-encoder)

In the search with T40 sealed, mean Dice reached 37.175% with local scaling, 37.278% with global scaling and 37.211% with W+E. Local scaling did not improve the strongest parent. The small gain for the matched global control came with 1.35 percentage points less recall.

### The brightness effect depends on the parent

2026-12-16 · 21:25 ET · Decision · [Full entry](../research-journal.md#2026-12-16--2125-et--the-brightness-effect-depends-on-the-parent)

All 43 field comparisons completed. On the native model, local scaling reached more faint sites than global scaling on untouched images in every search. The advantage under reduced contrast varied. With encoder features, the local channel gave no mean gain in faint reach or retention.

### What happened to the faint sites that left the mask?

2026-12-16 · 21:55 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2155-et--what-happened-to-the-faint-sites-that-left-the-mask)

All 43 field comparisons finished in 156 seconds. Across seven native region comparisons with increased Dice and decreased recall, 91 low-contrast site appearances left the calibrated mask. At both 1% and 2% area, neither W nor the new method had reached any of those sites. At 4%, local scaling reached two. The other 89 stayed outside both methods’ reach.

### The brightness trial left the encoder input untouched

2026-12-16 · 22:48 ET · Research · [Full entry](../research-journal.md#2026-12-16--2248-et--the-brightness-trial-left-the-encoder-input-untouched)

Nine Valency searches returned 97 hits. The robustness worker screened 82 distinct IDs and retained ten abstracts. The original brightness trial added one channel after extraction. It could test redundancy with learned features, but it could not show whether normalizing the input would change those features.

### The local brightness gain shrank by 0.421 points with the encoder

2026-12-16 · 23:06 ET · Diagnosis · [Full entry](../research-journal.md#2026-12-16--2306-et--the-local-brightness-gain-shrank-by-0421-points-with-the-encoder)

One existing development search contains all six matched arms. With T40 excluded, W scored 13.647% and local brightness scored 14.032%. W+E scored 37.211% and its local variant scored 37.175%. The relative effect of adding the local channel went from +2.820% to −0.097%. The absolute interaction was −0.421 percentage points.

### Six literature proposals now have explicit decision criteria

2026-12-16 · 23:18 ET · Review · [Full entry](../research-journal.md#2026-12-16--2318-et--six-literature-proposals-now-have-explicit-decision-criteria)

The three area reviews yielded 223 hits across 21 Valency searches, 167 distinct source IDs and 31 distinct retained IDs. One topology paper was selected for two questions. It counts as two readings and one source. Each of the 21 original response digests matched before adding the first author and the reported date and precision. No query was repeated. The evidence is at abstract level.

## Related questions

- [Local brightness on native features](brightness.md)
- [Frozen features and local context](encoder.md)
- [Does the encoder change the brightness effect?](interaction.md)
