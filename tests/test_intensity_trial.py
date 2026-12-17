"""Real first-draw contracts for the encoder-input study. No model fit or inference."""
import json
import os
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import encoder, intensity_trial as trial
from nomad_harness.data import GROUPS, MARKED, ROOT, study_field
from nomad_harness.intensity_reference import VARIANTS, build_reference


DESIGN = json.loads((ROOT / 'docs/progress/experiments/encoder-alignment/design.json').read_text())
SEARCH = DESIGN['search']
FOLDS = [g for g in GROUPS if g != SEARCH]


def source_root():
    root = Path(os.environ.get('NOMAD_DATA_ROOT', ROOT/'.nomad'/'inputs'/'nomad'))
    if not root.is_dir():
        pytest.skip('The clean NOMAD export is required')
    return root


def test_registered_scope_and_sealed_field_rejection(tmp_path):
    assert DESIGN['arms'] == list(VARIANTS)
    assert DESIGN['parent'] == trial.PARENT
    assert len(FOLDS) * len(VARIANTS) == DESIGN['limits']['max_fits']
    for variant in VARIANTS:
        for fold in FOLDS:
            training, validation = trial.split(SEARCH, fold, variant)
            assert not set(training) & set(validation)
            assert set(training + validation) == {f for f, row in MARKED.items() if row['group'] != SEARCH}
            sealed = next(f for f, row in MARKED.items() if row['group'] == SEARCH)
            with pytest.raises(ValueError, match='sealed'):
                trial.features({}, SEARCH, fold, variant, sealed, tmp_path, print)
            with pytest.raises(ValueError, match='training field'):
                trial.fit({}, SEARCH, fold, variant, DESIGN['seed_offset'],
                          {field: tmp_path for field in training + validation}, tmp_path, print)
    with pytest.raises(ValueError, match='distinct'):
        trial.split(SEARCH, SEARCH, VARIANTS[0])
    with pytest.raises(ValueError, match='Unregistered'):
        trial.split(SEARCH, FOLDS[0], 'local')
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('fold', FOLDS)
def test_matched_coordinates_and_encoder_input_diagnostics(fold):
    directory = ROOT/'artifacts'/'reports'/DESIGN['study']
    original = json.loads((directory/'inner-receipts.json').read_text())
    offset = DESIGN['seed_offset']
    receipt = original[f'inner/{SEARCH}/{fold}/{trial.PARENT}/{offset}']
    training, validation = trial.split(SEARCH, fold, VARIANTS[0])
    assert receipt['train_fields'] == training and receipt['validation_fields'] == validation
    root = source_root()
    images, masks = {}, {}
    for field in training:
        images[field], masks[field], _ = study_field(field, root)
    ids, digest = trial.coordinates(masks, offset)
    assert digest == receipt['coordinate_digest']
    for f, row in ids.items():
        labels = masks[f].ravel()[row]
        assert labels[:4096].all() and not labels[4096:].any() and len(row) == 8192
    reference = build_reference(images, search=SEARCH, fold=fold)
    for field in validation:
        original = trial._clean(root, field)
        mappings = []
        for variant in VARIANTS:
            pixels, binding = trial._project(original, field, reference, variant)
            assert binding['clean_hash'] == trial.digest_bytes(original.tobytes())
            assert binding['reference_digest'] == reference['digest']
            assert binding['encoder_input_hash'] == trial.digest_bytes(pixels.tobytes())
            assert binding['diagnostics']['variant'] == variant
            assert json.loads(json.dumps(binding, allow_nan=False)) == binding
            mappings.append(pixels)
            details = binding['diagnostics']
            print(field, variant, {k: details[k] for k in ('clipped_low', 'clipped_high', 'merged_levels',
                  'collided_pixels', 'source_distance', 'output_distance')})
        assert not np.array_equal(*mappings)


def test_local_development_encoder_identity():
    path = ROOT/'.nomad'/DESIGN['study']/'config.json'
    if not path.is_file():
        pytest.skip('Requires the original development environment')
    config = json.loads(path.read_text())
    _, identity = trial._inputs(config)
    assert encoder.identity(Path(config['encoder_checkpoint']), identity['checkpoint_sha256']) == identity
