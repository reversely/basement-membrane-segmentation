"""Recover real development controls and reviewer decisions without launching a study."""
from pathlib import Path
from statistics import mean

import numpy as np
import pytest

from nomad_harness import map_evidence, review, review_triggers as policy
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.encoder import sha256
from nomad_harness.ledger import digest_bytes
from nomad_harness.trial_control import read


ARCHIVE = ROOT / 'artifacts/reports/inner01'
LOCAL = ROOT / '.nomad/inner01'


@pytest.fixture(scope='module')
def records():
    return {k:read(ARCHIVE/(k+'-evidence.json')) for k in ('mechanisms', 'review', 'retrieval')}


def observed(records, search, method):
    observations = {}
    for fold,rows in records['mechanisms'][search+'.json']['fields'].items():
        for field,data in rows.items():
            key = f'{search}/{fold}/{method}/{field}.json'
            work = dict(records['review'][key], targets=records['retrieval'][key]['targets'])
            metrics = dict(data[method], **data[method]['0.02'])
            observations[field] = policy.observe(search, fold, field, method, metrics, work)
    return observations


def test_plateau_and_paired_loss_have_distinct_authority(records):
    native = observed(records, 'T01', 'W')
    local = observed(records, 'T01', 'L')
    joint = observed(records, 'T01', 'W+E')
    plateau = policy.diagnose('T01', native, local)['regions']['T24']
    assert plateau['faint_gain_without_retrieval'] and plateau['delta']['Q10'] == 0
    assert plateau['stages']['Q10']['first'] is None and not plateau['authorization']
    assert plateau['fields']['T26']['matched_strong'] is None
    assert plateau['missing_strong_ids'] == ['T26'] and plateau['unavailable_targets'] == []
    assert plateau['fields']['T26']['low_targets'] == 4
    decision = policy.diagnose('T01', joint, native)
    loss = decision['regions']['T40']
    assert loss['delta']['F'] > 0 and loss['delta']['Q10'] < 0
    assert loss['stages']['Q10']['first'] == 'suppression'
    assert loss['stages']['Q10']['counts']['search']['gained'] == 1
    assert 'T40' in decision['actions']['V'] and 'T40' not in decision['actions']['T']
    assert loss['authorization'][0]['field'] == 'T46'
    assert loss['authorization'][0]['generated'] and not loss['authorization'][0]['first_nearby']
    assert policy.diagnose('T01', dict(reversed(list(joint.items()))), native) == decision
    with pytest.raises(ValueError, match='Incomplete'):
        policy.diagnose('T01', {k:v for k,v in joint.items() if k != 'T46'}, native)
    mixed = dict(native, T46=observed(records, 'T24', 'W')['T46'])
    with pytest.raises(ValueError, match='Unbound'):
        policy.diagnose('T01', mixed, local)
    with pytest.raises(ValueError, match='identical'):
        policy.effect('T01', joint, joint, 'V')


@pytest.fixture(scope='module')
def replay(records):
    """Use real mask identities, verified worklists and evaluator-only interval ranks."""
    if not (LOCAL/'config.json').exists():
        pytest.skip('Requires local committed score maps, proposal pools and measured images')
    config = read(LOCAL/'config.json')
    fits = {**read(ARCHIVE/'inner-receipts.json'), **read(ARCHIVE/'adaptive-receipts.json')}
    adaptive = read(ARCHIVE/'assessment-evidence.json')['T24/B-local/results.json']
    tracing = read(ARCHIVE/'tangents-evidence.json')['T24/E']
    fields = records['mechanisms']['T24.json']['fields']
    arms = {m:{} for m in ('E','E+T','W','B-local')}
    for g,rows in fields.items():
        for f,data in rows.items():
            image,mask,pitch = study_field(f, Path(config['data_root']))
            reference = review.targets(image, mask, pitch)
            strong = policy.strong_intervals(reference[0])
            for m in ('E','W','B-local'):
                key = f'T24/{g}/{m}/{f}.json'
                v = records['review'][key]
                path = LOCAL/'objects'/(v['score_hash']+'.npz')
                assert sha256(path) == v['score_hash']
                with np.load(path,allow_pickle=False) as maps:
                    logits = maps[f]
                threshold = fits[v['job']]['threshold']
                mask_hash = digest_bytes((logits >= threshold).tobytes())
                p = (LOCAL/'review'/key).with_suffix('.proposals.json')
                assert sha256(p) == v['pool_hash']
                metrics = (adaptive['fields'][g][f]['assessment']['methods'][m] if m == 'B-local'
                           else dict(data[m], **data[m]['0.02']))
                parent = dict(v, targets=records['retrieval'][key]['targets'])
                arms[m][f] = policy.observe('T24', g, f, m, metrics, parent, strong_ids=strong,
                                           mask_hash=mask_hash, pool=read(p))
                if m == 'E':
                    trial = tracing['fields'][g][f]
                    child = (LOCAL/'tangents'/key).with_suffix('.proposals.json')
                    assert trial['parent'] == records['retrieval'][key]['receipt_hash']
                    assert sha256(child) == trial['proposals']
                    pool = read(child)
                    work = map_evidence.review_results(logits, pitch, reference, pool)
                    assert work['results']['contrast'] == trial['changed']
                    arms['E+T'][f] = policy.observe('T24', g, f, 'E+T', metrics, work, strong_ids=strong,
                                                  mask_hash=mask_hash, pool=pool)
    return arms,tracing


def test_original_strong_hit_and_first_missing_stage(replay):
    arms,archive = replay
    question = policy.diagnose('T24', arms['E'], arms['W'])
    for key in archive['triggers']:
        _,fold,_,name = key.split('/')
        field = Path(name).stem
        region = question['regions'][fold]
        assert region['fields'][field]['matched_strong']
        assert any(x['field'] == field and x['action'] == 'T' and 'strong_retrieved_faint_missed' in x['reasons']
                   for x in region['authorization'])
        assert any(x['field'] == field and x['action'] == 'search' for x in region['authorization'])
        assert region['missing_strong_ids'] == [] and region['unavailable_targets'] == []
    for row in question['regions'].values():
        for case in row['authorization']:
            trace = arms['E'][case['field']]['targets'][case['target']]
            if not trace['selected'] and not trace['generated']:
                assert case['action'] == 'search'
            elif case['action'] == 'T':
                assert trace['selected'] and not trace['generated']
            elif case['action'] == 'V':
                assert trace['generated']
    result = policy.effect('T24', arms['E'], arms['E+T'], 'T')
    assert result['mean'] == {k:v['mean'] for k,v in archive['effects'].items()}
    assert result['mean']['Q10'] == 0 and result['mean']['Q20'] > 0
    assert result['verdict'] == 'ineffective'
    for f,v in result['fields'].items():
        assert v['additions'] == archive['fields'][MARKED[f]['group']][f]['additional_ids']
    with pytest.raises(ValueError, match='pool'):
        policy.effect('T24', arms['E'], arms['E+T'], 'V')


def test_ranking_uses_original_masks_and_both_single_change_controls(replay):
    arms,_ = replay
    ranked = policy.effect('T24', arms['E'], arms['E'], 'V')
    assert ranked['mean']['Q10'] < 0 and ranked['signs']['Q10']['contradiction'] == ['T01']
    assert ranked['verdict'] == 'ineffective'
    local,base = arms['B-local'],arms['W']
    result = policy.effect('T24', local, local, 'V', combined=True, single_before=base, single_after=base)
    assert not result['ranking_eligible']
    for field,changes in result['interaction']['fields'].items():
        for budget in policy.BUDGETS:
            def contrast(arm):
                mode = arm[field]['results']
                return mode['diverse']['summary'][budget]['value'] - mode['contrast']['summary'][budget]['value']
            assert changes[budget] == contrast(local) - contrast(base)
    for k in policy.BUDGETS:
        assert result['interaction']['mean'][k] == mean(v[k] for v in result['interaction']['regions'].values())
    with pytest.raises(ValueError, match='single-change'):
        policy.effect('T24', local, local, 'V', combined=True)
    with pytest.raises(ValueError, match='identical'):
        policy.effect('T24', base, local, 'V')
