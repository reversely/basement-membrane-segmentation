# Does the direction of the outer window matter?

[Image context](context.md) · [Phase 4 benchmark](../../NOMAD_Phase_4.md) · [Phase 5 decision rules](../../NOMAD_Phase_5.md) · [Operator](../../../src/nomad_harness/directional_support.py) · [Checks](../../../tests/test_directional_support.py)

A 500 nm square half-width gives the classifier more context. At a bend, that window can include a different structure close to the drawn course. The D investigation asks whether collecting information along the local image direction helps the segmentation follow that course.

**Current evidence.** The two directional operators passed the image and projection checks below. The [earlier development review](context.md#model-comparisons) recorded only one region with a persistent W versus L route reversal when T01 was excluded. That observation alone cannot authorize a directional refit. There is no directional efficacy estimate from the operator checks.

## When to compare the two orientations

```mermaid
flowchart TD
    A["W moments present"] --> B{"Admissible D trigger in at least two development regions?"}
    B -->|No| C["Keep the individual observations and measurement checks"]
    B -->|Yes| D["Remove only the 500 nm pair and refit all four splits"]
    D --> E{"Does route preference rise while recovery falls in the same regions?"}
    E -->|No recurring effect| F["Retain the observed trade-off or failure"]
    E -->|Recurring effect| G["Reserve both orientations and all four splits"]
    G --> H["Long axis along the estimated course"]
    G --> I["Long axis across the estimated course"]
    H --> J["Compare both with W and with each other"]
    I --> J
    J --> K["Whole-field Dice, precision and recall"]
    J --> L["High-bend route preference and recovery"]
    J --> M["Faint reach, placement error and ten-slot retrieval"]
```

Use the controller's qualifying D observations and geometry checks from Phase 5 §5.2. A training draw repeated on the same region still counts as one region. The removal probe costs four fits. A complete orientation comparison costs eight more. Keep the same training coordinates, scaler procedure, head recipe and encoder settings in both arms. Fit scalers and cutoffs separately using only each split's training fields.

Higher route preference on bends for the along arm than the transverse arm supports a directional effect. A similar improvement in both arms leaves the shape and size of the support as an explanation. Report any loss of recovery alongside the route effect. A deployment comparison still requires Dice against W, with precision and recall, each region weighted equally.

## What changes for each pixel

1. Start from the native clean image and its measured pitch. Keep intensity and both square moments at 50, 100 and 250 nm exactly as in W.
2. Use the same [structure tensor](../../../src/nomad_harness/proposals.py) as the tracing investigation. Compute Gaussian derivatives at 20 nm and smooth their products at 100 nm. The eigenvector of the smaller eigenvalue estimates the local course. Its sign makes no difference to the support.
3. Center an ellipse with semiaxes 500 and 100 nm at the pixel. The along arm uses the estimated direction for the long axis. The transverse arm rotates the long axis 90°. When the eigenvalues tie, both arms use the same circle of radius √(500 × 100) nm. Equal area refers to physical area. The number of pixel centers inside the support depends on the pitch and orientation.
4. Include each integer pixel center inside or on the ellipse. Reflect at the half-pixel field boundary as for the original square moments. Add the mean and population standard deviation after scaling intensity by 255. The output has nine native channels. W+E appends the unchanged 384 frozen token channels.

The operator uses the exact quadratic boundary at each center. It sums whole scanlines with integer row prefixes, using the shorter projected axis to reduce the number of scans. For a scanline at offset `dy`, the opposite line at `−dy` uses the reflected interval. Packed 64-bit sums carry both intensity and squared intensity. A bound on the padded row and full support prevents overflow. The direction is continuous throughout.

## Integration and evidence

Use `sample_features` with the registered flat training positions. Pass the same variant to `predict`, together with its own fitted W or W+E model. The caller must bind the variant to the fitted state in the experiment receipt. Only W+E receives tokens. Dense prediction preserves the clean image origin and shape and returns finite float32 signed scores. The evaluator owns masks, scores and admission decisions.

On 17 December 2026 the attached Windows workspace ran `./interplane.cmd submit test -q --tb=short --durations=6 tests/test_directional_support.py`. All six checks passed in 16.86 seconds.

| Input | Observed result |
|---|---|
| Native T05, T11 and T17 crops covering all three pitches | Both arms matched independently enumerated ellipse masks at corners, edges and interior positions. Rotating the crop by 90° rotated the output exactly. |
| A constant patch found in the T05 acquisition | Both tensor eigenvalues tied. The operators used the same equal-area circular support, recovered the measured intensity and gave zero standard deviation. |
| Original T05 training draw | Both arms retained the seven common columns exactly and differed in the two outer columns. The native projected logits matched direct classification on a crop. |
| T05 and the verified frozen encoder cache | The 384 sampled token columns were unchanged. Full-field logits matched direct classification at sampled positions within absolute and relative tolerance 0.00002. This check took 8.46 seconds including sampling and fitting. |

These checks establish the behavior of the feature operators on observed inputs. They do not measure held-out improvement or authorize a new trial.
