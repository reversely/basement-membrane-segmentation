# Frozen DINOv2 integration

The real-image benchmark now supports L, W, E and W+E. E is the official
DINOv2 ViT-S/14, not the fixture transform. The upstream inference source is
vendored without modifications, with its Apache 2.0 license and per-file hashes
in `third_party/dinov2/SOURCE.json`. The checkpoint URL and SHA256 are pinned in
`config/encoder.json`. PyTorch 2.9.1 is an optional, locked dependency.

Extraction replicates grayscale, applies ImageNet normalization, extracts final
normalized patch tokens in evaluation mode, and uses 448-pixel reflected tiles
with 224-pixel cores and 112-pixel halos. Only the 18 by 18 tokens that affect each
core are cached. This preserves float32 tokens and the original interpolation
grid while using 49,766,528 bytes per field instead of a dense 6.4 GB feature map.
The cache identity includes clean image bytes, shape, source hashes, checkpoint,
adapter, package versions and preprocessing. It contains no drawing or fitted
state. Readers verify each cache file's content hash.

Training uses the same 4096 positive and 4096 negative coordinates per field as
the native baseline. E has 384 channels; W+E has 393. Linear projection before
interpolation avoids materializing dense feature images. Tests compare this with
explicit sampled features and restored numeric model state, including tile
boundaries and cropped final cores. A separate test compares interpolation with
PyTorch's full 32-to-448 implementation. The first test exposed float32 division
versus reciprocal-multiplication rounding; the adapter now follows PyTorch's
coordinate calculation.

Initial full-field timing on this machine (T26): 22.68 seconds wall, 48.94 CPU
seconds, peak process RSS 380 MB. This is an extraction timing, not a fit or
accuracy result. All nine marked fields are being cached with progress logged
in `.nomad/encoder-extraction.log`.

```sh
./nomad prepare-encoder
NOMAD_ENCODER=1 ./nomad benchmark --id native02 \
  --data-root .nomad/inputs/nomad --methods L W E W+E
./nomad status --id native02 --json
```

This fixed benchmark does not implement or validate the full Phase 5 adaptive
search. Outstanding work includes explanatory endpoints, controlled intervention
selection, all eight families, scoped coding-agent execution, and enforced
search isolation. Real benchmark findings must not be described as a completed
adaptive study.
