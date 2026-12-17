## Where can a curved path change the result?

The [Valency review](../late-correction/interruptions/followup/review.json) identified native contrast as the main rival explanation for recovered pixels. The operator therefore generates the same two choices before considering any image-based score.

```mermaid
flowchart TD
    A["Frozen late logits and training cutoff"] --> B["Find tips on distinct fragments"]
    B --> C{"Within the 350 nm limit?"}
    C -->|No| D["Count excluded tip pairs"]
    C -->|Yes| E["Test each allowed bend and its central inversion"]
    E --> F{"Simple routes with one missing run?"}
    F -->|No| G["Keep the reason for rejection"]
    F -->|Yes| H{"Identical length and added area but different pixels?"}
    H -->|No| G
    H -->|Yes| I["Seal all choices in each of the 18 field and grid jobs"]
    I --> J["Compare to the independent inventory of internal misses"]
    J --> K{"Can one path reach marks missed by the other on each grid?"}
    K -->|No| L["Defer and report absent coverage"]
    K -->|Yes| M["Inspect concentration and request a separate scoring decision"]
```

A contest can share pixels with other contests. Summing the contacts of every path would count the same mark repeatedly. The published site counts deduplicate native coordinates within each field and grid. The union remains an upper bound because only one alternative in a contest can win.
