## Trace the denominator without revealing the preferred route

Each node is one contest in one field and one grid. The total mass
before grouping equals the signed unequal count. Groups do not cross
field boundaries.

```mermaid
flowchart TD
  A["Reopen frozen pairs and ordered missed intervals"] --> B["Recover unequal contacts, discard direction"]
  B --> C{"Match the published count in every field?"}
  C -->|No| D["Stop the audit"]
  C -->|Yes| E["One unit per unequal contest"]
  E --> F["Same endpoint"]
  E --> G["Same newly selected pixel"]
  E --> H["Same bounded missed interval"]
  F --> I["Merge all linked contests transitively"]
  G --> I
  H --> I
  I --> J["Measure component sizes and concentration"]
  J --> K["Remove one largest component per nonempty field"]
  K --> L["Sum remaining mass by region"]
  L --> M{"Every region retains contests on both grids?"}
  M -->|No| N["Record insufficient support"]
  M -->|Yes| O["Review the next design independently"]
```

[Read the counts and limits](../../maps/route-dependence-result.md)
