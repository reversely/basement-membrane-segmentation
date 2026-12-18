"""Check depth controls against the published first draw without inference."""
import json

import pytest

from nomad_harness import depth_features, depth_trial, encoder, methods
from nomad_harness.data import GROUPS, MARKED, ROOT


DESIGN = json.loads((ROOT/'docs/progress/experiments/encoder-depth/design.json').read_text())
SEARCH = DESIGN['search']
FOLDS = [g for g in GROUPS if g != SEARCH]


def test_depth_is_the_only_representation_change():
    assert DESIGN['operator'] == 'depth'
    assert [depth_features.BLOCKS[a] for a in DESIGN['arms']] == [9, 6]
    assert depth_features.FINAL == 12
    assert encoder.CHANNELS == 384
    assert DESIGN['parent'] == depth_trial.PARENT == 'W+E'
    assert methods.features_dim(depth_trial.PARENT, 'study') == 393
    assert DESIGN['limits']['max_fits'] == len(FOLDS)*len(DESIGN['arms']) == 8


@pytest.mark.parametrize('variant', DESIGN['arms'])
def test_matched_real_partitions_and_no_cross_fold_features(variant, tmp_path):
    receipts = json.loads((ROOT/'artifacts/reports/inner01/inner-receipts.json').read_text())
    assert SEARCH == 'T28' and DESIGN['seed_offset'] == 0
    held = []
    for fold in FOLDS:
        parent = receipts[f'inner/{SEARCH}/{fold}/W+E/0']
        training, validation = depth_trial.split(SEARCH, fold, variant)
        assert training == parent['train_fields']
        assert validation == parent['validation_fields']
        held.extend(validation)
        with pytest.raises(ValueError, match='training fields'):
            depth_trial.fit({}, SEARCH, fold, variant, 0,
                            dict.fromkeys(training+validation, tmp_path), tmp_path, print)
        with pytest.raises(ValueError, match='first-draw'):
            depth_trial.fit({}, SEARCH, fold, variant, 1,
                            dict.fromkeys(training, tmp_path), tmp_path, print)
    assert sorted(held) == sorted(f for f, row in MARKED.items() if row['group'] != SEARCH)
    assert len(held) == 8
    for field, row in MARKED.items():
        if row['group'] == SEARCH:
            with pytest.raises(ValueError, match='outside'):
                depth_trial.features({}, SEARCH, field, tmp_path, print)
    with pytest.raises(ValueError, match='fold'):
        depth_trial.split(SEARCH, SEARCH, variant)
