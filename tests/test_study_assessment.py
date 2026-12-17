"""Exercise the private bridge with all four genuine isolated T01/T28 split returns."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import study_assessment, study_build, study_products, study_queue, study_roles as roles
from nomad_harness.data import ROOT
from nomad_harness.ledger import digest_bytes
from nomad_harness.study_recipe import BASES, Procedure
from nomad_harness.trial_control import read


ARCHIVE = ROOT/'artifacts'/'reports'/'inner01'
LOCAL = ROOT/'.nomad'/'inner01'
SPLIT = roles.Split('T01', 'T28')
FIELD = 'T28'


@pytest.fixture(scope='module')
def replay(tmp_path_factory):
    if not (LOCAL/'config.json').is_file():
        pytest.skip('Requires the original development images, token cache and released score maps')
    config = read(LOCAL/'config.json')
    config['measurement_version'] = config['runtime']['files'][str(Path('src/nomad_harness/metrics.py'))]
    source = read(ARCHIVE/'inner-receipts.json')
    build = study_build.identity(study_build.package())
    storage = tmp_path_factory.mktemp('private-assessment')
    products = {}
    for method in BASES:
        key = study_queue.identity(SPLIT, method)
        fitted = roles.train(config, storage, SPLIT, Procedure(method), build=build)
        assert fitted['threshold'] == source[key]['threshold']
        predictions = {field: roles.infer(config, storage, fitted, field,
                                           alignment=method == 'W+E' and field == FIELD)
                       for field in SPLIT.targets}
        product = products[method] = study_products.evaluate(config, storage, method, fitted, predictions)
        assert product['record']['fields'] == source[key]['fields']
    return config, storage, products


def test_one_real_field_joins_exact_split_maps_controls_and_original_review(replay):
    config, storage, products = replay
    original = read(ARCHIVE/'mechanisms-evidence.json')[SPLIT.search+'.json']['fields'][SPLIT.fold][FIELD]
    controls = read(ARCHIVE/'controls-evidence.json')[SPLIT.search+'.json']['fields'][SPLIT.fold][FIELD]
    reviews = read(ARCHIVE/'review-evidence.json')
    result = study_assessment.observation(config, storage, SPLIT.search, SPLIT.fold, FIELD, products)
    row = json.loads(json.dumps(result, allow_nan=False))
    roles.verify(row)
    observed = study_assessment._join(SPLIT, FIELD, row, products)
    native = study_assessment._compact(SPLIT, products)
    evidence = row['evidence']
    assert evidence['controls'] == controls
    assert evidence['loss_counts'] == original['losses']
    assert all(evidence['methods'][m]['0.02']['F'] == 0 for m in ('L', 'W'))
    for method in BASES:
        key = study_queue.identity(SPLIT, method)
        product = products[method]
        assert native[key] == study_products.compact(product)
        assert 'training_coordinates' not in native[key]
        assert native[key]['fields'][FIELD] == evidence['counts'][method]
        assert row['products'][method] == product['receipt']
        archived = study_products.verify_archive(LOCAL, original[method]['score_hash'])
        with np.load(archived, allow_pickle=False) as maps:
            assert evidence['score_hashes'][method] == digest_bytes(maps[FIELD].tobytes())
        returned = product['predictions'][FIELD]
        mask = roles.load(storage, returned['mask'], kind=np.bool_)
        assert observed[method]['mask'] == evidence['masks'][method] == digest_bytes(mask.tobytes())
        review = reviews[f'{SPLIT.search}/{SPLIT.fold}/{method}/{FIELD}.json']
        assert observed[method]['source']['pool_hash'] == review['pool_hash']
        assert observed[method]['results']['contrast']['summary'] == review['results']['contrast']['summary']
    shifted = roles.load(storage, products['W+E']['predictions'][FIELD]['displaced'])
    assert evidence['displaced'] == digest_bytes(shifted.tobytes())
    exchanged = dict(products, E=products['W'])
    with pytest.raises(ValueError, match='different split products'):
        study_assessment._join(SPLIT, FIELD, row, exchanged)
    with pytest.raises(ValueError, match='partition'):
        study_assessment.diagnose(SPLIT.search, {SPLIT.fold: {FIELD: row}}, {SPLIT.fold: products})


def test_reject_foreign_scope_and_mixed_products_before_opening_drawings(replay):
    config, storage, products = replay
    with pytest.raises(ValueError, match='partition'):
        study_assessment.observation(config, storage, SPLIT.search, SPLIT.search, FIELD, products)
    with pytest.raises(ValueError, match='marked validation field'):
        study_assessment.observation(config, storage, SPLIT.search, SPLIT.fold, SPLIT.training[0], products)
    with pytest.raises(ValueError, match='native procedure'):
        study_assessment.observation(config, storage, SPLIT.search, SPLIT.fold, FIELD, dict(products, E=products['W']))
    unbound = dict(products['W'], predictions=products['E']['predictions'])
    with pytest.raises(ValueError, match='Modified numeric receipt'):
        study_assessment.observation(config, storage, SPLIT.search, SPLIT.fold, FIELD, dict(products, W=unbound))
