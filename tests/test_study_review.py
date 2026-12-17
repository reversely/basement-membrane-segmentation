"""Rebuild the released T24-excluded review from audited native maps, never from stored pools."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import encoder_triggers, study_review
from nomad_harness.data import ROOT, study_field
from nomad_harness.ledger import digest_bytes
from nomad_harness.trial_control import digest, read, sha256


ARCHIVE = ROOT/'artifacts'/'reports'/'inner01'
LOCAL = ROOT/'.nomad'/'inner01'
SEARCH = 'T24'


@pytest.fixture(scope='module')
def replay():
    if not (LOCAL/'config.json').exists():
        pytest.skip('The real inner01 development maps and audited fields are required')
    root = Path(read(LOCAL/'config.json')['data_root'])
    native = read(ARCHIVE/'inner-receipts.json')
    measures = read(ARCHIVE/'mechanisms-evidence.json')[SEARCH+'.json']['fields']
    original = read(ARCHIVE/'review-evidence.json')
    traces = read(ARCHIVE/'retrieval-evidence.json')
    tracing = read(ARCHIVE/'tangents-evidence.json')[SEARCH+'/E']
    arms = {m:{} for m in ('W','E','E+T')}
    for g,rows in measures.items():
        for f,methods in rows.items():
            image,truth,pitch = study_field(f, root)
            for m in ('W','E'):
                key = f'{SEARCH}/{g}/{m}/{f}.json'
                previous = original[key]
                path = LOCAL/'objects'/(previous['score_hash']+'.npz')
                assert sha256(path) == methods[m]['score_hash'] == previous['score_hash']
                with np.load(path, allow_pickle=False) as maps:
                    score = maps[f]
                identity = digest_bytes(score.tobytes())
                metrics = dict(methods[m], score_hash=identity)
                threshold = native[previous['job']]['threshold']
                inputs = dict(image=image, truth=lambda:truth, pitch=pitch, score=score,
                              threshold=threshold, metrics=metrics)
                row = arms[m][f] = study_review.observe(SEARCH, g, f, m, **inputs)
                assert json.loads(json.dumps(row, allow_nan=False)) == row
                assert digest(row['pool']) == previous['pool_hash']
                assert row['retrieval']['targets'] == traces[key]['targets']
                for mode,work in previous['results'].items():
                    assert row['summary'][mode] == work['summary']
                    assert row['work']['results'][mode]['matches'] == work['matches']
                    assert row['pool']['worklists'][mode] == work['proposals']
                observation = row['observation']
                assert observation['mask'] == digest_bytes((score >= threshold).tobytes())
                assert observation['score'] == identity and row['source']['placement'] == identity
                verified,q = encoder_triggers._review(SEARCH, g, f, m, metrics, observation)
                assert verified == observation and q == previous['results']['contrast']['summary']['Q10']
                if m == 'E':
                    child = arms['E+T'][f] = study_review.observe(
                        SEARCH, g, f, 'E+T', **inputs, recover_tangents=True, strong_ids=observation['strong'])
                    known = tracing['fields'][g][f]
                    assert child['work']['pool_hash'] == known['proposals']
                    assert child['details']['results']['contrast'] == known['changed']
                    assert child['observation']['pool']['added'] == known['additional_ids']
                assert digest_bytes(score.tobytes()) == identity
    return arms,tracing


def test_review_routes_real_strong_and_faint_targets_and_keeps_rank_controls(replay):
    arms,tracing = replay
    decision = study_review.diagnose(SEARCH, arms['E'], arms['W'])
    region = decision['regions']['T40']
    assert 'T40' in decision['actions']['T'] and 'T40' in decision['actions']['search']
    assert region['fields']['T44']['matched_strong']
    assert {v['action'] for v in region['authorization'] if v['field']=='T44'} >= {'T','search'}
    assert set(region['stages']) == {'Q5','Q10','Q20'}
    trace = study_review.assess(SEARCH, arms['E'], arms['E+T'], 'T')
    assert not trace['ranking_eligible'] and trace['verdict'] == 'ineffective'
    for k,expected in tracing['effects'].items():
        assert trace['mean'][k] == expected['mean']
        assert {g:r[k] for g,r in trace['regions'].items()} == expected['regions']
    rank = study_review.assess(SEARCH, arms['E'], arms['E'], 'V', combined=True,
                               single_before=arms['W'], single_after=arms['W'])
    assert not rank['ranking_eligible'] and rank['mean']['Q10'] < 0
    for f,row in rank['fields'].items():
        assert row['original_pool'] == row['new_pool']
        control = rank['single']['fields'][f]
        assert rank['interaction']['fields'][f]['Q10'] == row['delta']['Q10']-control['delta']['Q10']


def test_rejects_invalid_tracing_controls_changed_scores_and_crossed_inputs(replay):
    arms,_ = replay
    with pytest.raises(ValueError, match='tensor-recovery'):
        study_review.assess(SEARCH, arms['E'], arms['E'], 'T')
    with pytest.raises(ValueError, match='proposal pool'):
        study_review.assess(SEARCH, arms['E'], arms['E+T'], 'V')
    with pytest.raises(ValueError, match='calibrated maps'):
        study_review.assess(SEARCH, arms['E'], arms['W'], 'V')
    with pytest.raises(ValueError, match='Incomplete'):
        study_review.diagnose(SEARCH, {k:v for k,v in arms['E'].items() if k!='T44'}, arms['W'])
    crossed = dict(arms['E'])
    crossed['T44'] = dict(crossed['T44'], pool=arms['E+T']['T44']['pool'])
    with pytest.raises(ValueError, match='Changed prospective'):
        study_review.diagnose(SEARCH, crossed, arms['W'])
