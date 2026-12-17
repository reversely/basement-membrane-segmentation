## Why the comparison closed

The proposed ranking can only swap pixels if both sides of its cutoff
supply a full band. This diagram explains the [recorded count check](check.json)
and the [investigator's decision](assessment.json). The protocol above
retains the text used for that review.

```mermaid
flowchart TD
    A["Reproduce the late-average mask on nine fields"] --> B["Count selected and unselected pixels"]
    A --> C["Check 238 marked routes across five regions"]
    B --> D["Deployed threshold"]
    B --> E["Fixed area of 2%"]
    F["Signed exchange needs 5% on each side"] --> G{"Can either convention supply the band?"}
    D --> G
    E --> G
    G -->|"No in every region"| H["Smallest deployed shortfall is 79,134 pixels in T24"]
    H --> I["Close before permutations or reranking"]
    C -->|"All routes evaluable"| J["Route scoring is possible if enough pixels exist"]
    J --> G
    G -->|"If sufficient"| K["Resolve match, tie and displacement rules before any test"]
    I --> L["No estimated effect on segmentation"]
```

See the [regional and field counts](../../maps/reference-consistency.md)
for both conventions. The conditional path describes what sufficient
area would have allowed. Only the closure path was taken.
