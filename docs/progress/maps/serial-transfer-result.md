# Why did TEM recognition fail on the marked serial face?

17 December 2026 · [Study design](../cycles/serial-recognition/protocol.md) · [Signed forecast](../cycles/serial-recognition/recognition/assignment.json) · [Full counts](../experiments/serial-frozen-depth/results.json) · [Inspect the native pixels](http://127.0.0.1:8765/research?area=representation&thread=serial-frozen-depth#serialEvidence)

**The registered transfer failed all three comparisons.** The middle block at half-core spacing selected 107 of 18,867,384 pixels on 0031. None overlapped the drawing. The two middle-block layouts tied at zero Dice. The final block recovered some marks but fell well short of the earlier serial detector. Keep the earlier mask available for inspection and quarantine all four transfer arms from downstream geometry selection.

## How the decision was reached

At 17:35 UTC the investigator admitted the comparison after reproducing the training evidence and the contrary T40 effect. All five TEM training groups supplied separately calibrated heads for each of two encoder depths. Each retained its training cutoff for each grid. A pixel needed three votes. The native planes received no adaptation. No labels, detector masks or serial statistics informed that choice.

At 20:01 UTC the evaluator opened 0031 after all seven faces had committed. This was one 4,638 × 4,068 acquisition with 136,179 marked pixels. The table counts recovered and lost marked pixels relative to the earlier detector. Dice changes are absolute percentage points and relative percentages.

| Method | Selected px | True positives | Precision | Recall | Dice | Change | Relative | Recovered | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Earlier serial detector | 1,407,552 | 71,501 | 5.08% | 52.51% | 9.26% | — | — | — | — |
| Middle, original | 147 | 0 | 0.00% | 0.00% | 0.00% | −9.26 pp | −100.00% | 0 | 71,501 |
| **Middle, overlap** | **107** | **0** | **0.00%** | **0.00%** | **0.00%** | **−9.26 pp** | **−100.00%** | **0** | **71,501** |
| Final, original | 37,485 | 2,097 | 5.59% | 1.54% | 2.42% | −6.85 pp | −73.93% | 458 | 69,862 |
| Final, overlap | 21,774 | 575 | 2.64% | 0.42% | 0.73% | −8.54 pp | −92.14% | 19 | 70,945 |

The strongest alternative gained 0.51 precision points and lost 50.97 recall points. The primary lost 575 marked pixels to the matched final block. Overlap cost the final block 1.69 Dice points with 51 gains and 1,573 losses. The apparent +1.69 point interaction occurs because the middle block had no hits to lose on either grid.

## Does the sparse response recur?

Each cell counts selected native pixels. There is no correctness score for 0025–0030.

| Face | Middle, original | Middle, overlap | Final, original | Final, overlap |
|---|---:|---:|---:|---:|
| 0025 | 149 | 131 | 33,839 | 18,979 |
| 0026 | 168 | 67 | 21,888 | 15,646 |
| 0027 | 219 | 19 | 51,129 | 46,146 |
| 0028 | 193 | 48 | 69,351 | 47,611 |
| 0029 | 8 | 29 | 43,574 | 19,594 |
| 0030 | 13 | 16 | 56,030 | 32,937 |
| 0031 | 147 | 107 | 37,485 | 21,774 |

Only 1,693 pixels on 0031 received even one middle-block overlap vote. The response is already sparse before majority voting. This count cannot distinguish a shifted cutoff from a representation that has lost the ability to order useful locations. The [viewer](http://127.0.0.1:8765/research?area=representation&thread=serial-frozen-depth&plane=0031&arm=block-6-overlap&show=votes#serialEvidence) offers a vote histogram, raw pixels and a jump to the middle selected pixel in row order. On the marked face use **Marked changes** to distinguish losses against the prior from marks missed by both.

```mermaid
flowchart TD
    A["Seven clean planes and ten frozen heads"] --> B["Seal both grids and both readouts on every face"]
    B --> C["One evaluation on the 0031 drawing"]
    C --> D{"Does the middle overlap mask beat all three controls?"}
    D -->|No| E["Reject this transfer and retain the original evidence"]
    D -->|Yes| F["A distinct source identity audit would still be needed"]
    E --> G["Very few votes even before taking a majority"]
    G --> H["Possible source cutoff mismatch"]
    G --> I["Possible loss of useful feature ordering"]
    H --> J["Need independent, exhaustively adjudicated regions for confirmation"]
    I --> J
    E --> K["Continue TEM context ranking independently"]
```

## What follows from the failure?

At 20:02 UTC the [investigator](../cycles/serial-recognition/recognition/interpretation.json) proposed comparing continuous score rankings. The harness ran separate Valency searches on [domain shift](../cycles/serial-recognition/recognition/followup/search-1.json) and [calibration](../cycles/serial-recognition/recognition/followup/search-2.json). At 20:03 UTC the [review](../cycles/serial-recognition/recognition/followup/review.json) deferred confirmation. The supplied material has one exposed marked plane. It lacks independent specimens and blinded positive and negative adjudication. A new threshold chosen on this drawing would reuse evaluation information.

The [source tracking proposal](serial-identity.md) remains separate. A consistent path through dark structures cannot establish anatomical identity. The [TEM context test](context-selection.md) asks whether the original censored fields support a better review order without using a serial mask.

All eight ledger jobs committed on the first attempt in 145.93 elapsed minutes and 8.38 CPU hours. The independent replay reproduced the complete receipt, including the per-fold classifications and the marked-face scores. Native products occupy 15.85 GB locally. The repository stores the decision and checksums.
