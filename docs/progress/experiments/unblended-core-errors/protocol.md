# Are center predictions more accurate before averaging?

[Evidence review](../../literature/context/rounds/edge-reliability/README.md) · [Preceding observation](../moving-seam/README.md) · [Proposal](../../literature/agenda.md#unblended-core-errors)

The combined seam excess fell 12.98% while the other phases fell 13.78%.
Smoother joins do not answer whether the more central contributor
better identifies tissue. This separate exploratory comparison holds out
T28 and uses the existing eight first-draw validation fields. No outcome
changes the original G procedure or the sealed outer comparison.

```mermaid
flowchart TD
    A["Same W+E head and saved token crops"] --> B["Project each view on its own"]
    B --> C{"Uniform recombination reproduces every original logit?"}
    C -->|No| D["Stop and inspect projection"]
    C -->|All eight fields| E["Seal individual views before opening drawings"]
    E --> F["Match centers and edges at the same pixel"]
    F --> G["Painted coverage and predictions off the drawing"]
    F --> H["Compare axes, directions, reflection and single coverage"]
    G --> I{"Recurring center advantage?"}
    H --> I
    I -->|No| J["Publish mixed or negative result and close weighting"]
    I -->|Yes| K["Calibrate uniform, center Hann and reversed Hann on training folds"]
    K --> L["Seal all masks and review proposals"]
    L --> M["Compare Dice with both controls, then route and profile errors"]
```

## Pairs and denominators

Use frozen W+E heads with their original training cutoff. Project the
cached 18 × 18 token arrays to each 224-pixel core using the original
native term, interpolation and intercept. Each field must reproduce the
archived uniform overlap logits byte for byte before its components enter
evaluation. No new encoder pass or model fit is allowed.

Compare two adjacent origins separated by 112 pixels on one axis with
the other origin fixed. Orient by distance from the pixel center to the
full core center, even for a clipped final tile. Preserve whether the
earlier or later origin was nearer. The first 112 pixels along the axis
have only one contributor and no pair. Count them separately.

For each axis, split pairs into fully contained inputs and those touching
reflected padding on either tile. Report these and the union. Multiple
pairs at one pixel receive equal shares of a single vote. Show raw
discordances, pair counts, weighted discordances and unique pixels.
Average pixel differences within class and axis, then the two axes,
fields within a region and the four regions equally.

* In the drawing, a positive difference means more marked pixels recovered
  by the center. Subtract edge-only from center-only and divide by eligible
  marked pixels.
* In unmarked tissue, a positive difference means fewer predictions off the
  drawing. Subtract center-only from edge-only and divide by eligible
  unmarked pixels. These locations are not confirmed anatomical negatives.

## Predicted directions and stopping rule

The center wins if either difference is positive and the other is
nonnegative. A reversed result favors the edge. Opposing signs are a
trade-off. Two zeros are a tie. Missing support stays unavailable.

For the weighting branch require a center win in the mean and in at
least two regions with no opposing sign or missing support. Require this
on both all pairs and fully contained pairs. In contained pairs check
each axis separately and restrict it in turn to earlier and later
central origins. A trade-off, edge advantage or missing directional
estimate withholds the branch. This rule tests a general reliability
claim. It does not prove that another aggregation cannot help Dice.

## Contingent comparison

If the rule passes, use a separable Hann window evaluated at pixel
centers. Reverse it by exchanging the positions half a core apart along
each axis. Normalize by the weight actually covering each pixel, so a
single view gets weight one. Compare with uniform on the same contributors.
Recalibrate each arm on the three training regions, require the original
uniform threshold and reuse all validation projections.

Center weights must exceed both controls on equal-region Dice to establish
a mask gain. Record precision, recall and individual losses. A failure to
improve preference on seam routes with either control precludes a route
claim. Keep recovery, faint reach, profile error and review retrieval.
This reserves one contributor comparison and at most two changed map arms,
24 additional training field projections shared by the conditional arms,
and no refits. All stages and limits are in [the design](design.json).
