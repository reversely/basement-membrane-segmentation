## Follow one field through the comparison

The area comes from the earlier acquired view. Repeating the selection
on two grids gives six comparisons. Each uses the same nine marked
acquisitions.

```mermaid
flowchart TD
  A["Acquire the original and transposed views"] --> B["Restore the transposed map to native coordinates"]
  B --> C["Verify both maps and their frozen mean"]
  C --> D["Count pixels above the acquired training cutoff"]
  D --> E["Set the 80%, 100% and 120% budgets"]
  E --> F["Take exactly k pixels per view, ordering ties by row and column"]
  F --> G{"Cubed scores select the same pixels?"}
  G -->|No| H["Stop before using drawings"]
  G -->|Yes| I["Seal all fields and grids"]
  I --> J["Recover ordered drawn chains and physical pitch"]
  J --> K["Count gained and lost marks, measure longest misses"]
  K --> L["Average fields within regions, then regions equally"]
  L --> M{"Four regional wins against both views and all exclusions retain gains?"}
  M -->|Any case fails| N["Reject the forecast"]
  M -->|All six pass| O["Consider a separate replication"]
```

[Compare the six outcomes](../../maps/axis-budget-result.md)
