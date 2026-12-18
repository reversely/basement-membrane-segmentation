# Can endpoint direction recover marked membrane beyond native contrast alone?

17 December 2026 · [Plan](../../cycles/late-correction/plan.json) · [Research map](../../maps/directional-gaps.md) · [Original question](../../cycles/shared-readouts/representation/followup/review.json) · [Omission check](../../cycles/omission-check/assessment.json)

## Why make this comparison?

Averaging the two frozen TEM heads raised five-region overlap Dice to
52.30%. Their mean longest marked omission still grew by 71.34 nm
against the middle head. On T28 it grew by 174.80 nm. We can now
reproduce every assignment, and the inventory found 50 bounded misses
in T28 on the original grid and 47 on overlap. The drawings do not show
whether those gaps are true anatomical interruptions.

The question is whether **two opposing predicted endpoints** can
locate additional marked pixels more selectively than the same native
intensity evidence alone. This is an exploratory comparison on nine
previously examined acquisitions. The five anatomical regions remain
the units of comparison.

## Evidence and authority

```mermaid
flowchart TD
    A["Signed investigators' question"] --> B["Deferred for an apparent missing assignment"]
    B --> C["Verify trained weights, routing and the complete two-grid inventory"]
    C --> D{"Verified resolution of that exact question?"}
    D -->|"No"| E["Stop before fitting"]
    D -->|"Yes"| F["Independent admission and separate allowance"]
    F --> G{"All five folds approved?"}
    G -->|"No"| E
    G -->|"Yes"| H["Five training-only strength fits"]
    H --> I["Seal every field, grid and treatment"]
    I --> J["Reopen drawings and measure the registered endpoints"]
    J --> K["Interpret all failures and review mechanism and rival through Valency"]
```

Verify the source review, input decision, independent reassessment,
inventoried folds, trained states and published scores. The only
unresolved input eligible for resolution here is the original example
assignment. Verify that it is unchanged. Neither this review nor the
inventory grants a training allowance.

## Freeze each fold on its four training regions

Use the original and overlapping image grids. Reproduce the exact score,
cutoff, mask, drawing, pitch and model identity of each training field
from the registered late-average release. Keep its two encoder depths,
weights, mixing proportion and training split unchanged.

Derive the physical rule from predicted endpoints and native intensity
only. Use the [endpoint and profile specification](../../maps/directional-gaps.md)
for skeletons, partner ties, competing chords, tangent support, contrast,
length, flank offsets, regional medians and positive support. The rule
does not receive a drawing or a marked gap coordinate. The intensity
arm omits only the opposing-tangent requirement. Both arms use the same
ranking and receive the same number of pixels on each field and grid.
Abstain on both when that number is zero.

```mermaid
flowchart LR
    A["Frozen training projections"] --> B["Native witnesses on both grids"]
    B --> C["Physical limits and pixel cap from training regions"]
    C --> D["Supported intensity lanes"]
    D --> E["Require opposing tangents"]
    D --> F["Keep intensity alone"]
    E --> G["Same pixel count on both arms"]
    F --> G
    G --> H["One additive strength for both arms and grids"]
    I["Training drawings"] --> H
    H --> J["Training Dice cutoff and matched recall per arm and grid"]
    A --> K["Unchanged late logits"]
    K --> J
    J --> L["Freeze and exclude this fold from further selection"]
```

For each exclusion fold fit one shared nonnegative float32 increment.
Add it only to the selected logits. Include zero and the first
representable increment that brings each selected negative pixel to the
frozen late cutoff. Check that its immediate predecessor fails.
Count tied events together. Maximize the exact mean training Dice at
those frozen cutoffs with equal weight for arms, grids, groups and
fields within a group. Select the smallest maximizer and verify its
counts by applying it to the training projections. Record a zero
increment or identical selections as a measured null intervention.

Then calibrate all three methods on their training fields, once per
grid, retaining ordinary Dice cutoffs and the nearest training recall
to the late arm's original training recall. Use the same shared sweep
and tie rules verified in the paired-depth rehearsal. Preserve the
actual rate and residual in every case. Never tune a cutoff on the
held group. Store full tip and lane traces with the local products.
Publish counts, hashes, selected overlap, support and abstentions.

## Prediction lock and decision

Seal three score maps and their proposals on each grid for every field.
Verify all 54 maps, their training identities, unchanged late bytes and
matched budgets before opening any held drawing for this evaluation.
Reproduce the late inventory, including registered chain spans.

For each grid subtract **each** control from the directional result.
Average over fields in a region and then weight regions equally. Apply
the following fixed decision.

| Measure | Required result |
| --- | --- |
| Absolute training recall residual | At most 0.000001 for every group, grid and arm |
| Mean longest marked omission | Strictly shorter on both grids |
| T28 longest marked omission | Strictly shorter on both grids |
| Each mean after leaving out one group | Strictly shorter on both grids |
| Held recall at matched training recall | At least as high on both grids |
| Overlap Dice | At least as high against each control |

A single failed condition closes the claim. Keep every failure and
counterexample. The registered omission includes terminal and whole-chain
misses. Separately count newly covered and lost chain pixels inside
original internal, terminal and other misses. Identify gains requiring a
raised logit and those accounted for by the operating point alone.
These counts explain the comparisons. They cannot validate biological
continuity, previously unmarked structures, native physical boundaries
or robustness under a different acquisition process.

[Signed admission](../../cycles/late-correction/interruptions/assignment.json)
