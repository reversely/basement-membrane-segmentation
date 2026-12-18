"""Replay one genuine private benchmark through the current independent evaluators."""
import base64
import gzip
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import controls, encoder, metrics, model_state, study_evidence, study_review
from nomad_harness.data import ROOT, study_field
from nomad_harness.ledger import digest_bytes
from nomad_harness.study_recipe import BASES
from nomad_harness.study_roles import verify
from nomad_harness.trial_control import read


SEARCH = 'T01'
ARCHIVE = ROOT/'artifacts'/'reports'/'inner01'
LOCAL = ROOT/'.nomad'/'inner01'


def _archive(identity):
    path = LOCAL/'objects'/(identity+'.npz')
    assert encoder.sha256(path) == identity
    return path


@pytest.fixture(scope='module')
def inputs():
    if not (LOCAL/'config.json').is_file():
        pytest.skip('Requires the original inner01 maps, heads, fields and frozen token cache')
    config = read(LOCAL/'config.json')
    native = {k: v for k, v in read(ARCHIVE/'inner-receipts.json').items()
              if k.startswith('inner/'+SEARCH+'/')}
    measured = read(ARCHIVE/'mechanisms-evidence.json')[SEARCH+'.json']['fields']
    rows, reviews = {}, {}
    for g, fields in measured.items():
        rows[g], reviews[g] = {}, {}
        fits = {m: native[f'inner/{SEARCH}/{g}/{m}/0'] for m in BASES}
        thresholds = {m: fit['threshold'] for m, fit in fits.items()}
        joint = fits['W+E']
        head = model_state.load_fitted(_archive(joint['fitted_state_hash']), 'study')
        for f, original in fields.items():
            image, truth, pitch = study_field(f, Path(config['data_root']))
            scores = {}
            for m in BASES:
                with np.load(_archive(original[m]['score_hash']), allow_pickle=False) as maps:
                    scores[m] = maps[f]
            tokens, receipt = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
            assert receipt['sha256'] == joint['feature_cache_hashes'][f]
            shifted = controls.displaced_encoder(image, pitch, head, tokens, scores['W+E'])
            params = dict(image=image, truth=truth, pitch=pitch, scores=scores, thresholds=thresholds)
            if f == 'T26':
                with pytest.raises(ValueError, match='displaced encoder'):
                    study_evidence.observe(SEARCH, g, f, **params, displaced=controls.half_roll(scores['W+E']))
                with pytest.raises(ValueError, match='Foreign development'):
                    study_evidence.observe(SEARCH, SEARCH, f, **params, displaced=shifted)
            row = study_evidence.observe(SEARCH, g, f, **params, displaced=shifted)
            rows[g][f] = json.loads(json.dumps(row, allow_nan=False))
            verify(rows[g][f])
            assert row['displaced'] == digest_bytes(shifted.tobytes())
            assert row['loss_counts'] == original['losses']
            raw = base64.b64decode(row['details'], validate=True)
            assert digest_bytes(raw) == row['losses']['details']
            details = json.loads(gzip.decompress(raw))
            shift = details['perturbations']['shift_E']
            assert shift['threshold'] == joint['threshold']
            assert shift['score_hash'] == row['displaced']
            assert all(shift[k] == v for k, v in metrics.binary_metrics(shifted >= joint['threshold'], truth).items())
            reviews[g][f] = {}
            for m in BASES:
                values = row['methods'][m]
                assert row['counts'][m] == fits[m]['fields'][f]
                assert all(values[k] == v for k, v in original[m].items() if k != 'score_hash')
                assert values['score_hash'] == digest_bytes(scores[m].tobytes())
                assert details['perturbations']['roll_'+m]['predicted'] == values['predicted']
                full = details['methods'][m]['diagnostics']
                assert set(full['routes']) == {'500:0', '1000:0', '2000:0', '1000:0.5'}
                assert full['routes']['1000:0']['P'] == original[m]['P']
                assert full['routes']['1000:0.5']['P'] == original[m]['shifted_P']
                assert set(full['profile_sensitivity']) == {'50', '150'}
                reference = [(r['id'], r['stratum']) for r in details['methods'][m]['profiles']]
                for sample in (*full['profile_sensitivity'].values(), full['profile_inclusive']):
                    assert [(r['id'], r['stratum']) for r in sample['records']] == reference
                assert full['profile_inclusive']['inclusive']
                for area, diagnostic in full['areas'].items():
                    assert all(diagnostic[k] == v for k, v in original[m][area].items())
                review = study_review.observe(SEARCH, g, f, m, image=image, truth=truth, pitch=pitch,
                                              score=scores[m], threshold=thresholds[m], metrics=values)
                reviews[g][f][m] = review['observation']
    return dict(native=native, observations=rows, reviews=reviews)


def test_evaluators_reproduce_original_geometry_controls_losses_and_review(inputs):
    original = read(ARCHIVE/'controls-evidence.json')[SEARCH+'.json']
    losses = read(ARCHIVE/'losses-evidence.json')[SEARCH+'/results.json']['fields']
    reviews = read(ARCHIVE/'review-evidence.json')
    result = study_evidence.diagnose(SEARCH, **inputs)
    verify(json.loads(json.dumps(result, allow_nan=False)))
    assert result['controls']['fields'] == original['fields']
    assert result['controls']['alignment'] == original['alignment']
    for g, rows in result['losses']['fields'].items():
        for f, actual in rows.items():
            expected = losses[g][f]
            assert actual['sites'] == expected['sites']
            assert set(actual['comparisons']) == {'W vs L', 'E vs W', 'W+E vs E', 'W+E vs W'}
            for key, v in actual['comparisons'].items():
                assert v == expected['comparisons'][key]
            for m in BASES:
                assert actual['thresholds'][m] == expected['thresholds'][m]
                previous = reviews[f'{SEARCH}/{g}/{m}/{f}.json']['results']['contrast']
                review = inputs['reviews'][g][f][m]
                assert review['results']['contrast']['summary'] == previous['summary']
                assert result['routes'][g][f]['arms'][m]['logits'] == review['score']
    assert result['native']['zero_faint']['T28']['status'] == 'confirmed'
    assert {p['cause']: p['regions'] for p in result['native']['probes'] if p['parent'] == 'W'} == {
        'zero_faint': ['T28'], 'route_loss': ['T32']}
    assert result['native']['training'][0]['arms'] == ['B-local', 'B-global']
    assert result['native']['training'][0]['support'][0]['regions'] == ['T32', 'T40']
    assert result['encoder']['grid'] == ['T40']
    assert result['encoder']['regions']['T40']['losses'] == ['Q10']
    assert result['encoder']['regions']['T40']['responses'] == dict(R='removed', F='removed')
    reversed_inputs = {k: dict(reversed(v.items())) for k, v in inputs.items()}
    assert study_evidence.diagnose(SEARCH, **reversed_inputs) == result


def test_scope_and_receipts_reject_incomplete_mixed_or_reassigned_evidence(inputs):
    observations, reviews = inputs['observations'], inputs['reviews']
    partial = {g: v for g, v in observations.items() if g != 'T28'}
    with pytest.raises(ValueError, match='partition'):
        study_evidence.diagnose(SEARCH, **dict(inputs, observations=partial))
    different = dict(reviews['T24']['T26'], L=reviews['T24']['T26']['W'])
    with pytest.raises(ValueError, match='observed prediction'):
        study_evidence.diagnose(SEARCH, **dict(inputs, reviews=dict(reviews, T24={'T26': different})))
    changed = dict(observations['T24']['T26'], details=observations['T28']['T28']['details'])
    with pytest.raises(ValueError, match='receipt'):
        study_evidence.diagnose(SEARCH, **dict(inputs, observations=dict(observations, T24={'T26': changed})))
    unpaired = dict(inputs['native'])
    unpaired.pop('inner/T01/T24/L/0')
    with pytest.raises(ValueError, match='fit receipts'):
        study_evidence.diagnose(SEARCH, **dict(inputs, native=unpaired))
