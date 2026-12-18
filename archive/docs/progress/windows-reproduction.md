# Windows reproduction of the lung TEM benchmark

On 16 December 2026, the Windows checkout verified the 22 NeXus files against
the frozen inventory and rebuilt the nine marked fields' DINOv2 feature caches.
The official checkpoint passed its pinned digest. All 20 saved native02 heads
were restored with their original training thresholds. Each prediction was
written before opening its held-out drawing for scoring. No refitting or
selection took place.

The [report](../../artifacts/reports/transfer01/report.md) and
[field differences](../../artifacts/reports/transfer01/differences.json)
show agreement to two decimal places in mean Dice. Across 36 field-method
comparisons, 24 had identical counts and scores. The largest absolute Dice
difference was 0.00117 percentage points on E for T11. The cause of these
small differences is unverified. This comparison establishes a local reference
for subsequent work. It cannot establish challenge-wide ranking.

## Reproduce and inspect

From the repository root in PowerShell, use a new ID for a changed runtime.

```powershell
$env:PYTHONPATH = 'src'
uv run --locked --python 3.13 --extra encoder python scripts/fetch_inputs.py
.\interplane.cmd prepare-encoder
.\interplane.cmd reproduce --archive artifacts/reports/native02 --id transfer01
uv run --locked --python 3.13 --extra encoder python -m nomad_harness.dashboard --open
```

Read the challenge and numbered sections, then compare native01 and native02
in Research progress. Select transfer01, choose a region, and click an image
score. Compare the clean field, mask and error layer. Orange marks missed
drawing pixels, pink marks extra predictions and green shows overlap.
Preview images are downsampled. The counts use the original 2048 by 2048 grids.
A visible Edge session verified the figure, data section, score tables and T05
image inspection at desktop width and checked page width at 390 pixels.

The full local ledger and score maps live in `.nomad/transfer01/`.
Regeneration can resume under the same ID with unchanged inputs. A complete
comparison requires all saved models. Keep the held-out scores outside the
development scheduler.
