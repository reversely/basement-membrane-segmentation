## From missed stretches to a decision

```mermaid
flowchart TD
    A["Two frozen depths improve Dice on both grids"] --> B["Longer omissions and repeated recall losses in T01 and T28"]
    B --> C["No shorter regional omission after straight correction"]
    C --> D{"First investigator admits a timed fold?"}
    D -->|No| E["Keep the deferral and its reason"]
    D -->|Yes| F["Hold out T24 · eight training fields"]
    F --> G["Two isolated fits · twelve calibrations"]
    G --> H{"Forecast passes all four limits with margin?"}
    H -->|No| I["Report the resource shortfall · no held scoring"]
    H -->|Yes| J{"Second investigator approves?"}
    J -->|No| E
    J -->|Yes| K["Verify T24 training artifacts · reuse both states"]
    J -->|Yes| L["Four other folds · eight fits and 48 calibrations"]
    K --> M["Lock all 108 held maps before evaluation"]
    L --> M
    M --> N["Nine fields on two grids · 18 assessments"]
```

## What is held constant?

```mermaid
flowchart TD
    P["Same excluded region for both parent states"] --> Q["Block 6 and 12 logits · native pixel lattice"]
    Q --> A["Frozen arithmetic mean L"]
    A --> B["Fixed five-point mean"]
    A --> C["50 and 100 nm Gaussian filters"]
    Q --> D["Original sampled training rows and centerline sites"]
    D --> E["Center logits plus tanh · five learned parameters"]
    D --> F["Center logits plus axial differences · five learned parameters"]
    E --> G["Pointwise correction added to L"]
    F --> H["Spatial correction added to L · sole candidate"]
    A --> I["Training Dice cutoff and matched training recall per grid"]
    B --> I
    C --> I
    G --> I
    H --> I
    I --> J["Score held fields at frozen cutoffs"]
    J --> K{"Beat every rival and the archive on overlap?"}
    K -->|No| O["Record failed contrasts and local losses"]
    K -->|Yes| M{"Keep precision and recall, shorten omissions and pass sensitivity checks?"}
    M -->|No| O
    M -->|Yes| N["Request replication with new training coordinates"]
```

[Model equations and controls](../../maps/spatial-head.md) · [Training decision](cost/assignment.json) · [Registration](../../experiments/spatial-head-cost/registration.json)
