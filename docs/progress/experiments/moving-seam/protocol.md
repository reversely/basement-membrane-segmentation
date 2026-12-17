# Did an edge discontinuity disappear or move?

[Question and sources](../../literature/agenda.md#moving-seam) · [Overlapping encoder tiles](../../threads/overlap.md) · [Grid position](../../threads/grid.md)

## Scope and timing

This is a retrospective explanation of the first development comparison
with T28 excluded. The mask results and route losses are known. Register
the following rules **before measuring one-pixel score jumps**. No part of
this observation changes a search, threshold, prediction or eligibility
rule. No image is refitted or passed through a model. Use the clean array
only. Do not open a drawing or include a field from another search.

The [area review](../../literature/context/README.md) separated two
questions. A visually smooth join can still send a trace onto the wrong
line. A lower error near the old tile boundary can also hide another
boundary introduced by the new tiling.

## Pairing

Use the four validation folds and eight fields in the recorded first
draw. Pair each W+E logit map with its overlap map at identical native
pixel locations. Both predictions must derive from the same frozen head.
Check the parent job, fold, split membership, score archive and underlying
clean image. Reject incomplete coverage, changed digests, non-finite
scores, rescaling, cropping or a different grid. Read the previously
reported Dice, precision, recall and route preference alongside the
diagnostic. Never optimize a cutoff against these observations.

## Measurement

1. For each axis take complete periods of the original core, starting
   one full core from the origin. Exclude the first period because the
   origin has no preceding pixel. Exclude a final truncated period. Keep
   all positions on the perpendicular axis.
2. Within each period use every token-aligned phase. For a line at index
   i, take the absolute difference of pixels i and i − 1. Cast both
   pixels to double precision before subtracting. Average these
   differences across the full line and all complete periods.
3. With this encoder there are sixteen phases. The original join is at
   zero and the added join at 112 pixels. Average the other fourteen
   phases for the matched control. Subtract this control from each join
   to obtain its excess. Preserve the full phase profile and the number
   of paired differences in each cell.
4. Repeat on unmodified image intensities. Assess alignment of image
   boundaries separately in grayscale units. Never subtract an image
   jump from a logit jump. A large phase effect in the image itself
   limits an interpretation about the model.
5. Average the two axes equally, then images within a region, then the
   four region means equally. Report all lower levels. The eight images
   and the pixels along a seam are not independent region replications.

## Decisions

Record the old and added excesses separately for each arm. A positive
change means the excess increased with overlap.

| Observation | Interpretation |
|---|---|
| Parent has no positive excess at the original join | No starting discontinuity to repair |
| Original excess stays the same or grows | No relief at the old join |
| Original excess falls and no positive excess grows at the added join | Evidence consistent with smoother joins |
| Original excess falls and a positive excess grows at the added join | Some discontinuity moved. Withhold the simple repair explanation |
| The added excess grows by at least as much as the original falls | The two-phase total did not improve |

Report any change in the sum of both excesses and the fraction removed
relative to a positive starting sum. A lower sum can coexist with
redistribution. A percentage relative to a nonpositive starting sum
is unavailable. Report how many regions support each interpretation.
Require at least two distinct regions with the same sign and no opposing
region for recurring directional evidence. Surface both directions for a
mixed result.

The existing route measurements use full seam bands. Their denominators
differ from the line diagnostic. Neither result establishes the cause of
the Dice improvement. A later weighting proposal still requires a matched
control and a separate protocol decision.
