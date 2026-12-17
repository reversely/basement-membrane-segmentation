# Which edge estimates can be compared?

17 December 2026 · [Question and sources](native-boundary-evidence.md) · [Protocol](../cycles/flank-boundaries/protocol.md) · [Released evidence](../experiments/native-flank-boundaries/results.json) · [Inspector](http://127.0.0.1:8765/research?area=morphology&thread=native-flank-boundaries)

**Unresolved.** The native profile comparison had 18 common sites across
52 windows. Two fields had none. Computing a headline from 11 of 13
fields would silently change the registered population. The pipeline
retained the failures, returned no aggregate error and left every
segmentation unchanged.

## From locked flanks to a decision

At 18:19 UTC the [investigator](../cycles/flank-boundaries/boundaries/assignment.json)
accepted four estimators on the two nearest pre-recorded rows at each
station. At 18:21 UTC the harness sealed all 13 fields before opening
the reserved rows. All 26 jobs committed in 1.05 elapsed seconds and
0.80 CPU seconds. The independent replay reproduced the predictions,
measurements, support failures and joint seal. The microscopy test
also recovered the flank coefficients by least squares and verified
the target brackets using exact fractional coordinates.

| Estimator | Available | Abstentions | Both transition signs supported | Fraction of all 52 |
|---|---:|---:|---:|---:|
| Sloping band, primary | 52 | 0 | 18 | 34.62% |
| Flat band | 50 | 2 | 16 | 30.77% |
| Original gradient | 19 | 33 | 5 | 9.62% |
| Line without a band | 52 | 0 | No predicted edges | — |

The 18 common comparisons and the 18 supported sloping pairs are
different quantities. Common coverage means every arm made a prediction.
Support means intensity fell at the predicted entry and rose at the
predicted exit. A supported intercept can still belong to neighbouring
tissue. Counting support over every site gives the sloping band two
more pairs than flat and 13 more than gradient. These counts alone
cannot pass the accuracy rule.

## Where coverage failed

Each row below covers four automatic stations. The last two columns
report mean absolute error in native grey levels on common stations only.
The signed release preserves both flank fits, edge coordinates, observed
transitions, widths, every comparison and each abstention.

| Region | Field | Common | Supported sloping | Sloping error | Flat error |
|---|---|---:|---:|---:|---:|
| T01 | T05 | 3 | 2 | 11.53 | 11.99 |
| T01 | T11 | 1 | 1 | 12.75 | 13.64 |
| T01 | T13 | 1 | 2 | 22.08 | 26.86 |
| T01 | T17 | 0 | 2 | — | — |
| T01 | T18 | 2 | 2 | 38.24 | 36.54 |
| T24 | T25 | 0 | 0 | — | — |
| T24 | T26 | 1 | 0 | 25.42 | 25.06 |
| T28 | T28 | 2 | 2 | 17.15 | 18.81 |
| T32 | T38 | 1 | 3 | 27.32 | 27.32 |
| T32 | T39 | 2 | 1 | 21.28 | 24.57 |
| T40 | T44 | 2 | 0 | 35.26 | 33.10 |
| T40 | T45 | 2 | 1 | 25.98 | 26.08 |
| T40 | T46 | 1 | 2 | 21.71 | 21.71 |

The gradient arm supplied no usable pair in T17 or T25. Each window
either lacked a flank detection or violated the common edge bounds.
The sloping band returned four predictions on each field. Two had both
signs in T17 and none did in T25. Availability alone is a poor test.

## What changes next?

```mermaid
flowchart TD
  A[52 real TEM windows] --> B[18 stations shared by every estimator]
  B --> C[T17 and T25 lack shared stations]
  C --> D[Keep aggregate unresolved]
  D --> E[Inspect actual profiles and neighbouring tissue]
  E --> F[Require acquired evidence for every follow-up]
  F --> G[Exclude imposed competing structures]
  F --> H[Keep natural ambiguities available for tracing]
```

At 18:23 UTC the [reviewer](../cycles/flank-boundaries/boundaries/interpretation.json)
identified neighbouring dark tissue as a competing explanation. Two
Valency searches and the [article screening](../cycles/flank-boundaries/boundaries/followup/review.json)
followed. The independent [input decision](../cycles/flank-boundaries/boundaries/followup/inputs.json)
at 18:28 UTC excluded the proposed intervention because it required
imposed image content. No image modification, fitting or follow-up
trial occurred. Natural ambiguity remains a question for blinded
tracing of genuinely acquired structures.
