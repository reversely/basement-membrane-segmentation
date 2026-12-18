# Does a better whole-image detector find more informative hidden intervals?

[Plan](../../cycles/context-ranking/plan.json) · [Original masked study](../../microscopy-interplane.md) · [Opportunity map](../../maps/context-selection.md) · [Valency review](../../literature/context-selection/README.md) · [Depth comparison](../../threads/five-split-depth.md)

The first automatic correspondence study found marked pixels in only five of 36 review slots. Two regions had no marked reviews. Before asking what a serial surface predicts, ask whether the reviewer has enough relevant windows to compare. The outcome here is **access to a mark** under a fixed budget. Segmentation, physical delineation and conditional prediction require their own evidence.

## Admission

Require a verified depth comparison where the late average beat every registered rival in mean Dice on both grids and exceeded both constituent readouts in the same three or more regions on both. Require the original selector to have reached some but fewer than half the review slots, with at least one entirely missed region. An investigator evaluates whether these two observations justify testing the ranking. The investigator may defer. The current question changes only the order of an unchanged candidate pool.

## Inputs and shared controls

Use the original acquisition manifest, original study archive and released operator identities. Reproduce all 52 archived choices, edge records, strengths and the censored raster hashes. A missing site or a changed group, pitch, sample or source invalidates the comparison.

* Exclude every native row within 30 nm of every target centre across the whole field before feature extraction, padding, normalization or ranking. The original censor uses only the adjacent visible samples. Keep the intervening guard unavailable to the flank estimator. The visible stations are 50 to 100 nm from each centre. Score the hidden stations from −20 to +20 nm. Use each sampled native row once.
* Keep the original W column in each eligible band. There are 16 such bands in each of 13 fields. All arms use the identical 208 candidates, sites, visible rows and four slots per field. No rescanning peaks, drawing prompts, full-image activations or target-dependent shifts.
* Keep all training fields from the queried acquisition group out of both frozen readouts, including on repeats. Recompute the complete 448 px views with 224 px cores and 112 px spacing. Apply the two source scalers and nonlinear heads within each view and average logits on the registered overlap grid. There are no new fits, cutoff adjustments or model choices after the reveal.

| Ranking | Evidence available before reveal |
|---|---|
| W | Original localizer, held group excluded, sole source of candidates |
| Middle | Held block 6 readout |
| Final | Held block 12 readout |
| Late | Pixelwise arithmetic mean of the two completed float32 maps, sole primary |

On each map, average each flank separately down the visible rows. Take the columnwise minimum and smooth horizontally with a Gaussian of sigma 15 nm. Read the value at the fixed column. Sort by descending strength, breaking ties by ascending row then column. Save flank means, strengths, complete order, all equal-score blocks and both sides of the fourth-place cutoff. Retain the four native score maps and their checksums.

```mermaid
flowchart TD
    A["Reproduce depth gains and sparse original reviews"] --> B{"Investigator admits?"}
    B -->|No| C["Record deferral"]
    B -->|Yes| D["Censor all bands in a field together"]
    D --> E["Reproduce W candidates, slots and original evidence"]
    E --> F["Recompute both held readouts on the censored field"]
    F --> G["Seal four rankings for all 13 fields"]
    G --> H["64 repeat opportunities for description only"]
    G --> I["Open nine drawings for 144 site outcomes"]
    I --> J["Compare the same 36 review slots"]
    J --> K{"All four conditions survive adverse ties?"}
    K -->|Yes| L["Support a ranking gain on this panel"]
    K -->|No| M{"Pass under favorable ties?"}
    M -->|Yes| N["Unresolved tie sensitivity"]
    M -->|No| O["Reject the forecast and retain lost hits"]
```

## One reveal and decision

Verify the orderings again from all 52 score maps before opening the nine drawings. Score the original native rectangle within ±200 nm transversely at the unique hidden rows. One or more marked pixels counts as one hit. Check every original W slot against the earlier reveal, including origin, total pixels and marked pixels. Four repeat-only fields have no drawing denominators.

Report shared windows, retained, lost and gained hits, marked-pixel and sampled-pixel counts, empty slots and cutoff ties. Compare each ranking with W. Report pooled and equal-region hit rates, relative changes, all regional signs and means without each region. Each field counts equally within its region. Only late versus W decides the forecast.

A gain requires strictly more pooled hits, a positive equal-region change, positive changes in at least three regions, and a positive mean on every subset omitting one region. Compare exact fractions. For a tie with h hits among n windows competing for k slots, the hits contributed range from max(0, k − n + h) to min(k, h). Require every condition even using the lowest late and highest W count in each field. Reject if any condition fails using the highest late and lowest W count in each field. Otherwise leave the comparison unresolved.

Report the maximum possible hits per field as the lesser of four and its number of marked opportunities. This retrospective ceiling distinguishes limited opportunity from lost ranking signal. Never use the revealed hits to rerank, choose a future evaluation set or claim independent validation. The comparison reuses the same drawings. A lack of marks cannot establish biological absence. A positive result cannot establish a cross-modal advantage.

A separate investigator reads the paired outcomes, identifies the hardest counterexample and submits two competing queries to Valency. The next comparison needs its own controlled admission and budget.

[Signed admission](../../cycles/context-ranking/selection/assignment.json)
