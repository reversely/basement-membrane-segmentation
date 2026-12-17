"""Phase 5 N contracts using published splits and an authenticated training field."""
from pathlib import Path

import numpy as np
import pytest
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from nomad_harness import capacity_control as control, encoder, methods
from nomad_harness.data import GROUPS, ROOT, study_field
from nomad_harness.trial_control import digest, read


RECEIPTS = read(ROOT/'artifacts/reports/inner01/inner-receipts.json')


def test_private_partitions_match_both_archived_controls():
    for search in GROUPS:
        with pytest.raises(ValueError, match='distinct'):
            control.split(search, search)
        for fold in set(GROUPS) - {search}:
            train, valid = control.split(search, fold)
            for method in ('W', 'W+E'):
                parent = RECEIPTS[f'inner/{search}/{fold}/{method}/0']
                assert train == parent['train_fields']
                assert valid == parent['validation_fields']
                assert set(train).isdisjoint(valid)


def test_native_expansion_and_dense_replay_on_original_training_data(tmp_path):
    source = ROOT/'.nomad/inner01/config.json'
    if not source.is_file():
        pytest.skip('Requires the audited inner01 export and frozen token cache')
    config = read(source)
    root = Path(config['data_root'])
    parent = RECEIPTS['inner/T28/T01/W+E/0']
    coordinates = {}
    for field in parent['train_fields']:
        _, mask, _ = study_field(field, root)
        coordinates[field] = methods.sample_indices(mask, 'study', int(field[1:])).tolist()
    assert digest(coordinates) == parent['coordinate_digest']
    assert digest(coordinates) == RECEIPTS['inner/T28/T01/W/0']['coordinate_digest']

    field = parent['train_fields'][0]
    image, mask, pitch = study_field(field, root)
    tokens, meta = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    assert meta['sha256'] == parent['feature_cache_hashes'][field]
    x, labels, ids = methods.sample_rows(image, mask, pitch, 'W', 'study', int(field[1:]))
    np.testing.assert_array_equal(ids, coordinates[field])
    pair = np.column_stack((methods._native(image, pitch, 'W').reshape(-1, 9)[ids],
                            encoder.sample_features(tokens, image.shape, ids)))
    np.testing.assert_array_equal(x, pair[:, :9])
    with threadpool_limits(limits=1):
        model = control.fit([(x, labels)])
        matrix = (np.random.default_rng(control.SEED).normal(size=(9, 384))/np.sqrt(9)).astype(np.float32)
        native = StandardScaler().fit(x)
        expected = np.column_stack((x, np.maximum(native.transform(x) @ matrix, 0)))
        assert expected.shape == pair.shape == (8192, 393)
        assert not np.array_equal(expected[:, 9:], pair[:, 9:])
        standardized = StandardScaler().fit_transform(expected)
        np.testing.assert_array_equal(model.scaler.transform(expected), standardized)
        direct = model.head.decision_function(standardized).astype(np.float32)

        path = tmp_path/'state.npz'
        state_hash = control.save(path, model)
        with pytest.raises(ValueError, match='digest'):
            control.load(path, meta['sha256'])
        restored = control.load(path, state_hash)
        np.testing.assert_array_equal(restored.matrix, matrix)
        assert not restored.matrix.flags.writeable
        dense = control.predict(image, pitch, restored)
        assert dense.shape == image.shape and dense.dtype == np.float32
        np.testing.assert_array_equal(dense.ravel()[ids], direct)
