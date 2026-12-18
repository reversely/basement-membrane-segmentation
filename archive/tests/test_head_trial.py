"""Original training draws and actual cached W+E rows only."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import head_models, head_trial
from nomad_harness.data import GROUPS, ROOT
from nomad_harness.ledger import canonical, digest_bytes


DESIGN = json.loads((ROOT/'docs/progress/experiments/nonlinear-head/design.json').read_text())
SEARCH = DESIGN['search']
FOLDS = sorted(set(GROUPS) - {SEARCH})


def test_nonlinear_design():
    assert DESIGN['arms'] == list(head_models.ARMS)
    assert DESIGN['limits']['max_fits'] == len(FOLDS) * len(DESIGN['arms'])
    assert head_models.DIM == 393
    assert head_models.SHAPES['first'] == (head_models.DIM, head_models.WIDTH)
    with pytest.raises(ValueError, match='development'):
        head_trial.split({}, SEARCH, SEARCH, 'identity', None)


@pytest.mark.parametrize('fold', FOLDS)
def test_registered_head_sample_coordinates(fold):
    study = DESIGN['study']
    config_path = ROOT/'.nomad'/study/'config.json'
    if not config_path.exists():
        pytest.skip('Original study cache unavailable')
    config = json.loads(config_path.read_text())
    data = json.loads((ROOT/'artifacts/reports'/study/'inner-receipts.json').read_text())
    receipt = data[f'inner/{SEARCH}/{fold}/W+E/0']
    training = receipt['train_fields']
    validation = receipt['validation_fields']
    for arm in head_models.ARMS:
        assert head_trial.split(config, SEARCH, fold, arm, None) == (training, validation)
    with pytest.raises(ValueError, match='development'):
        head_trial.split(config, SEARCH, fold, 'unknown', None)
    with pytest.raises(ValueError, match='development'):
        head_trial.split(config, SEARCH, fold, 'identity', {})
    coords = {}
    for field in training:
        _, drawing, _ = head_trial.study_field(field, Path(config['data_root']))
        ids = head_trial.methods.sample_indices(drawing, 'study', int(field[1:]))
        coords[field] = ids.tolist()
    assert digest_bytes(canonical(coords).encode()) == receipt['coordinate_digest']
    if fold == FOLDS[0]:
        field = training[0]
        rows, labels, ids, mask, key = head_trial.sample(config, field, 0)
        assert rows.shape == (len(ids), head_models.DIM) and np.isfinite(rows).all()
        assert ids.tolist() == coords[field] and key
        assert np.array_equal(labels, mask.ravel()[ids])
        assert labels.sum() * 2 == len(labels)
