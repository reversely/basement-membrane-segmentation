"""Check released T28-excluded maps and their unmodified original predictors. No fits."""
import json

import numpy as np
import pytest

from nomad_harness import directional_sources as sources
from nomad_harness.data import GROUPS, MANIFEST, MARKED, ROOT
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


@pytest.fixture(scope='module')
def pair():
    if not (ROOT/'.nomad'/'inner01'/'config.json').is_file() or not (PRIVATE/'encoder-depth'/'ledger.sqlite').is_file():
        pytest.skip('Requires the original development encoder, sealed jobs and clean microscopy export')
    return sources.open_pair()


def test_reference_sources_and_bitwise_validation_replay(pair):
    jobs = read(PUBLIC.parent/'cycles'/'model-investigations'/'refinements'/'encoder-depth-repeat'/'jobs.json')
    assert list(pair) == jobs['order']
    records = []
    for name, draw in pair.items():
        reg = read(PUBLIC/name/'registration.json')
        release = read(PUBLIC/name/'results.json')
        record = json.loads(json.dumps(draw.record, allow_nan=False))
        assert record.pop('receipt_digest') == digest(record)
        assert record['registration'] == jobs['jobs'][name] == digest(reg)
        assert record['outcome'] == release['result_digest']
        assert draw.search == 'T28' and set(draw.folds) == set(GROUPS)-{draw.search}
        assert set(record['fields']) == {f for f,r in MARKED.items() if r['group'] != draw.search}
        assert {'T44', 'T46'} <= set(record['fields'])
        records.append(record)
        for g, fields in draw.folds.items():
            assert fields == sorted(f for f,r in MARKED.items() if r['group'] == g)
            for f in fields:
                with pytest.raises(ValueError, match='training partition'):
                    draw.predict(g, f)
                proof = draw.replay(g, f)
                assert proof.pop('receipt_digest') == digest(proof)
                assert proof['sources'] == record['fields'][f]['sources']
                for arm in sources.ARMS:
                    score = draw.reference(g, f, arm)
                    origin = proof['sources'][arm]
                    assert score.shape == tuple(MANIFEST['shape_yx']) and score.dtype == np.float32
                    assert not score.flags.writeable
                    assert proof['score_hashes'][arm] == sources._raw(score)
                    assert origin['trial'] == name and origin['fold'] == g and origin['method'] == f
                    assert origin['fitted_state_hash'] == release['results']['fits'][g]['arms'][arm]['fitted_state_hash']
                    assert origin['product'] == arm+'.npy'
    first, second = records
    assert first['seed_offset'] != second['seed_offset']
    assert first['training'] == second['training'] and first['folds'] == second['folds']
    for f in first['fields']:
        assert first['fields'][f]['feature'] == second['fields'][f]['feature']
    for g in first['folds']:
        assert first['fits'][g]['middle']['coordinate_digest'] != second['fits'][g]['middle']['coordinate_digest']


def test_original_training_projection_and_full_calibration(pair):
    for name, draw in pair.items():
        original = read(PUBLIC/name/'results.json')['results']['fits']
        for g, fields in draw.training.items():
            assert fields == sorted(f for f,r in MARKED.items() if r['group'] not in (g, draw.search))
            scores = {f:draw.predict(g, f) for f in fields}
            with pytest.raises(ValueError, match='validation field'):
                draw.reference(g, fields[0], 'middle')
            with pytest.raises(ValueError, match='all and only'):
                draw.calibration(g, {f:scores[f] for f in fields[1:]})
            result = draw.calibration(g, scores)
            assert result.pop('receipt_digest') == digest(result)
            anchor = original[g]['arms']['middle']
            assert result['threshold'] == anchor['original']['threshold']
            assert result['target'] == anchor['original']['recall']
            assert result['score_hashes'] == {f:sources._raw(v) for f,v in scores.items()}
            for key in ('training', 'matched', 'original', 'cutoffs', 'residual', 'coordinate_digest', 'fitted_state_hash'):
                assert result[key] == anchor[key]
