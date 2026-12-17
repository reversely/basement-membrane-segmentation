# Combine positive interventions on the same training draw

This exploratory design follows the first four model observations and precedes the joint fits. There is no claim of independent selection. A separate adaptive search cannot consume these outcomes.

## Eligibility

A candidate enters a group only when the original grid is available, the original-grid mean Dice difference is positive against both the unchanged parent and the active control, and both gains occur together in at least two acquisition regions. Compare only treatments with the same study, omitted region, training draw, validation fields, feature source, input head digests, sampled rows and parent thresholds. Treat a repeated change in one factor as a different question. Do not choose a reduced subset because of its estimated gain.

Four implemented changes can be crossed independently. The positive-row assignment acts only on painted rows. The difficult-unmarked assignment uses scores from the original frozen final-block logistic parent even when a different block supplies the fit features. This keeps the chosen weights identical in all combinations. The intermediate block replaces the final representation at equal width. The classifier changes the whole training recipe to the registered tanh network. Its interaction cannot by itself establish an activation-specific effect. The identity network is the control in the individual comparison.

## All cells

For each eligible group, a dedicated investigator inspects the matched effects, designs two public Valency searches, screens the retrieved studies and states its prediction before fitting. Freeze every subset of the admitted factors, including the original parent and each single. The original-grid parent and single arms reuse their verified score arrays, proposal lists and training-only thresholds. The worker trains a fresh model for each previously unobserved combination and fold. The complete matrix must fit in the remaining exploratory reserve or the controller records a block.

The primary contrast is the combination of all eligible factors against the strongest single on the same inputs. Report every cell against the parent, each lower-order neighbor, and the strongest single. Estimate each interaction by inclusion and exclusion over the corresponding subsets. Also report pairwise interactions conditional on each setting of all remaining factors. Never add effects from different draws. A pairwise contrast is the difference in the benefit of one factor with and without the other.

Score equal-region whole-field Dice, precision and recall. Track region and image reversals. The full combination has to improve on every immediate predecessor before claiming an advantage from including every factor. An interaction can be negative even when the combination improves the score. Rows with no change in the selected mask still count. Keep a distinct record of every cell, including valid losses and resource failures.
