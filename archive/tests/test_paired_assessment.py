"""Public arithmetic and independent checks against actual completed microscope releases."""
from collections import Counter
import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from interplane import paired_assessment as assessment, paired_scoring
from nomad_harness import comparisons, course_trial, evidence, fixed_board, review, smoothing
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256
from test_frontier_models import _product, _release


def _public(name):
    path = PUBLIC/name
    if not (path/'results.json').is_file():
        pytest.skip('Waiting for the actual '+name+' release')
    registration, record = (read(path/(k+'.json')) for k in ('registration','results'))
    assert digest(registration) == record['registration']
    assert digest(record['results']) == record['result_digest']
    return record['results']


def test_registered_primary_contrast_balances_each_trained_head():
    reg = read(PUBLIC/'five-split-depth'/'registration.json')
    scheme = paired_scoring.scheme(reg)
    left, right = assessment.CONTRASTS[assessment.PRIMARY]
    assert assessment.CELLS[left] == ('cross-ab', 'cross-ba')
    assert assessment.CELLS[right] == ('u', 'v')
    for cell in (left, right, 'shared'):
        uses = Counter(k for arm in assessment.CELLS[cell] for k in scheme['blends'][arm])
        assert uses == Counter(scheme['heads'].keys())


def test_region_weights_reproduce_the_published_five_draw_study():
    # This prior study compared supervision sites. Its observed counts exercise
    # aggregation only, and cannot stand in for a new depth comparison.
    released = {p:_public('paired-draws-'+p[1:]) for p in assessment.PAIRS}
    estimates = read(PUBLIC.parent/'cycles'/'paired-draws'/'summary.json')['results']['estimates']
    for grid in GRIDS:
        effects = []
        for r in released.values():
            candidate, control = (grid+'-'+k for k in ('centerline','foreground'))
            expected = r['comparisons' if grid == 'overlap' else 'original_grid'][control]['estimate']
            fields = {}
            for field, values in r['fields'].items():
                arms = {a:fixed_board.counts(values['metrics'][a]['whole']) for a in (control,candidate)}
                delta = comparisons.effect(arms[control], arms[candidate])
                fields[field] = dict(arms=arms, comparisons={control:delta})
            regions = assessment._regions(fields)
            for g, row in regions.items():
                assert row['arms'][candidate] == expected['regions'][g]['candidate']
                assert row['comparisons'][control] == pytest.approx(expected['regions'][g]['delta'])
            totals = assessment._average(regions.values())
            assert totals['arms'][candidate] == expected['candidate']
            assert totals['arms'][control] == expected['parent']
            effects.append(totals['comparisons'][control]['dice'])
        assert effects == pytest.approx(estimates[grid]['dice']['draws'])
    with pytest.raises(ValueError, match='both grids'):
        assessment.aggregate({p:r['fields'] for p,r in released.items()})


@pytest.mark.parametrize('grid', GRIDS)
def test_native_counts_two_omissions_profiles_and_retrieval_match_release(grid):
    reg, result = _release('five-split-depth')
    path = PRIVATE.parent/reg['design']['study']/'config.json'
    if not path.is_file():
        pytest.skip('Needs the local released panel configuration')
    root = Path(read(path)['data_root'])
    field = 'T05'
    fold = MARKED[field]['group']
    if not all((root/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Needs the original audited microscopy files')
    arm = reg['design']['primary']
    key = grid+'-'+arm
    score_path, prediction = _product(reg, 'predict', fold, arm+'-'+field, grid+'.npy')
    pool_path, _ = _product(reg, 'predict', fold, arm+'-'+field, grid+'.proposals.json')
    details, receipt = _product(reg, 'evaluate', fold, grid+'-'+field, 'details.json.gz')
    observed = result['fields'][field]
    assert sha256(details) == observed['details'][key]
    assert prediction['matched'][grid] == result['calibration'][fold][arm]['matched'][grid]
    image, truth, pitch = study_field(field, root)
    score = np.load(score_path, mmap_mode='r', allow_pickle=False)
    ref = evidence.reference(image, truth, pitch)
    cutoff = observed['thresholds'][key]
    matched = observed['matched'][grid]['threshold']
    row, trace = assessment._measure(score, truth, ref, assessment._chains(ref),
                                     review.targets(image, truth, pitch), read(pool_path), cutoff, matched)
    expected = observed['metrics'][key]['whole']
    assert all(value == expected[k] for k,value in row['whole'].items())
    assert row['omission_nm'] == observed['extra'][key]
    assert row['matched']['whole'] == observed['matched'][grid]['whole']
    assert row['matched']['omission_nm'] == course_trial.longest_missed(score >= matched, truth, pitch)
    for k in assessment.DIAGNOSTICS:
        assert row['diagnostics'][k] == receipt['assessment']['methods'][key][k]
    with gzip.open(details, 'rt', encoding='utf-8') as stream:
        profiles = json.load(stream)['methods']
    other = grid+'-late'
    assert trace['profiles'] == profiles[key]['profiles']
    shared = assessment._shared(profiles, (key, other))
    prior = smoothing.shared_errors(profiles[key]['profiles'], profiles[other]['profiles'])
    assert shared['shared'] == prior['shared'] and shared['eligible'] == prior['eligible']
    for k in assessment.PROFILE:
        assert shared['values'][key][k] - shared['values'][other][k] == prior[k]


def test_released_cost_pilot_is_training_only():
    result = _public('depth-pair-cost')
    witness, row = result['measurement'], result['assessment']
    assert row['role'] == witness['role'] == 'training'
    assert row['prediction'] == witness['receipt']
    assert MARKED[row['field']]['group'] != row['fold']
    assert row['product_bytes'] == row['sizes']['details'] > 0
    assert row['sizes']['maps'] == witness['storage']['npy_bytes']
    assert row['sizes']['proposals'] == witness['storage']['proposal_bytes']
    for grid in GRIDS:
        for arm, values in row['grids'][grid]['arms'].items():
            assert values['map'] == witness['arms'][arm]['maps'][grid]
            assert values['threshold'] == witness['arms'][arm]['thresholds'][grid]
            assessment._scores(values, row['field'])


def test_released_depth_decision_replays_and_rejects_crossed_rows():
    result = _public('five-depth-pairing')
    rows, summary = result['observations'], result['summary']
    assert assessment.validate(rows, summary)
    assert set(summary['grids']['overlap']['regions']) == set(GROUPS)
    assert summary['decision']['score_supported'] == (summary['attribution']['interval'][0] > 0)
    with pytest.raises(ValueError, match='five registered'):
        assessment.aggregate({p:r for p,r in rows.items() if p != 'p5'})
    with pytest.raises(ValueError, match='pair identity'):
        assessment.aggregate(dict(rows, p1=rows['p2']))
