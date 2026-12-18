"""One genuine T24-excluded search, replayed without any fit or feature extraction."""
import json
from pathlib import Path
from statistics import mean

import numpy as np
import pytest

from nomad_harness import (controls, encoder, model_state, smoothing, study_evidence, study_placement_plan,
                           study_policy, study_review, study_worklist_plan as planner)
from nomad_harness.data import study_field
from nomad_harness.study_recipe import BASES
from nomad_harness.study_roles import verify
from nomad_harness.trial_control import read
from test_study_evidence import ARCHIVE, LOCAL, _archive


SEARCH = 'T24'


def _score(measured, field, method):
    with np.load(_archive(measured[method]['score_hash']), allow_pickle=False) as maps:
        return maps[field]


@pytest.fixture(scope='module')
def benchmark():
    if not (LOCAL/'config.json').is_file():
        pytest.skip('Requires the real inner01 development objects and frozen features')
    config = read(LOCAL/'config.json')
    source = read(ARCHIVE/'mechanisms-evidence.json')[SEARCH+'.json']['fields']
    native = {k: r for k, r in read(ARCHIVE/'inner-receipts.json').items() if k.startswith('inner/'+SEARCH+'/')}
    evidence, reviews, observations = {}, {}, {}
    for fold, fields in source.items():
        evidence[fold], reviews[fold], observations[fold] = {}, {}, {}
        fits = {m: native[f'inner/{SEARCH}/{fold}/{m}/0'] for m in BASES}
        thresholds = {m: r['threshold'] for m, r in fits.items()}
        joint = model_state.load_fitted(_archive(fits['W+E']['fitted_state_hash']), 'study')
        for f, measured in fields.items():
            image, truth, pitch = study_field(f, Path(config['data_root']))
            scores = {m: _score(measured, f, m) for m in BASES}
            tokens, receipt = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
            assert receipt['sha256'] == fits['W+E']['feature_cache_hashes'][f]
            displaced = controls.displaced_encoder(image, pitch, joint, tokens, scores['W+E'])
            row = evidence[fold][f] = study_evidence.observe(
                SEARCH, fold, f, image=image, truth=truth, pitch=pitch,
                scores=scores, thresholds=thresholds, displaced=displaced)
            work = reviews[fold][f] = {
                m: study_review.observe(SEARCH, fold, f, m, image=image, truth=truth, pitch=pitch,
                                        score=scores[m], threshold=thresholds[m], metrics=row['methods'][m])
                for m in BASES}
            observations[fold][f] = {m: v['observation'] for m, v in work.items()}
    diagnostics = study_evidence.diagnose(SEARCH, observations=evidence, native=native, reviews=observations)
    data = dict(native=native, reviews=reviews, diagnostics=diagnostics)
    result = planner.proposals(SEARCH, **data)
    verify(json.loads(json.dumps(result, allow_nan=False)))
    return config, source, data, result


def _run(benchmark, plan):
    config, source, data, _ = benchmark
    rows = {}
    for fold, fields in source.items():
        rows[fold] = {}
        for f, measured in fields.items():
            image, truth, pitch = study_field(f, Path(config['data_root']))
            m = plan['map_method']
            original = data['reviews'][fold][f][m]
            rows[fold][f] = planner._run(plan, fold, f, original, None, image=image, truth=lambda: truth,
                                         pitch=pitch, score=_score(measured, f, m))
    return rows


def test_worklist_briefs_bind_eligible_targets_and_unchanged_native_parent(benchmark):
    config, _, data, result = benchmark
    assert set(result['decisions']['L']) == {'within_arm'}
    assert 'mean' not in result['decisions']['L']['within_arm']
    assert any(v['reason'] == 'search_loss' for v in result['excluded'])
    assert {b['family'] for b in result['briefs']} == {'T', 'V'}
    for brief in result['briefs']:
        checked = study_policy._validate(SEARCH, brief, config['worker_timeout_seconds'])
        plan = result['plans'][brief['id']]
        assert not plan['ranking_eligible'] and not plan['fits']
        assert plan['controls'] == [plan['map_method']]
        assert sorted({p['region'] for p in plan['traces']}) == checked['affected']
        assert all(r['action'] == plan['family'] for r in plan['traces'])
        assert all(r['generated'] if plan['family'] == 'V' else r['selected'] and not r['generated']
                   for r in plan['traces'])
        tasks, reuse = study_policy._jobs(brief)
        assert len(tasks) == len(reuse) == 4
        assert sum(t['units'] for t in tasks.values()) == sum(map(len, plan['fields'].values()))
        assert all(t['kind'] == 'map' for t in tasks.values())
        with pytest.raises(ValueError, match='Foreign review field'):
            planner.field_request(plan, SEARCH, next(iter(plan['reviews'])), products={}, reviews={})
    reviews = data['reviews']
    mixed = dict(reviews, T40=dict(reviews['T40'], T44=reviews['T40']['T46']))
    with pytest.raises(ValueError, match='Different worklist'):
        planner.proposals(SEARCH, **dict(data, reviews=mixed))


def test_tensor_replay_and_closed_combination_on_tied_primary_retrieval(benchmark):
    _, _, data, result = benchmark
    plan, = [p for p in result['plans'].values() if p['arm'] == 'E+T']
    assert any(r['field'] == 'T44' and r['stage'] == 'tracing' for r in plan['traces'])
    rows = _run(benchmark, plan)
    release = planner.assessment(plan, rows)
    verify(release)
    reference = read(ARCHIVE/'tangents-evidence.json')[SEARCH+'/E']
    assert release['effect']['verdict'] == 'ineffective' and not release['ranking_eligible']
    assert release['effect']['mean'] == {k: r['mean'] for k, r in reference['effects'].items()}
    for fold, fields in rows.items():
        for f, row in fields.items():
            prior = reference['fields'][fold][f]
            assert row['changed']['work']['pool_hash'] == prior['proposals']
            assert row['original']['source']['mask'] == row['changed']['source']['mask']
            assert row['changed']['observation']['pool']['added'] == prior['additional_ids']
    remaining = planner.proposals(SEARCH, **data, completed={plan['id']: release})
    assert plan['id'] not in remaining['plans']
    assert any(v['reason'] == 'tracing_did_not_improve_Q10' for v in remaining['excluded'])
    assert all(not v['singles'] for v in remaining['plans'].values())
    with pytest.raises(ValueError, match='partition'):
        planner.assessment(plan, {k: v for k, v in rows.items() if k != 'T40'})


def test_chain_diversity_preserves_proposals_and_counts_changed_intervals(benchmark):
    _, _, _, result = benchmark
    plan = next(p for p in result['plans'].values() if p['family'] == 'V')
    rows = _run(benchmark, plan)
    release = planner.assessment(plan, rows)
    previous = read(ARCHIVE/'review-evidence.json')
    assert not release['ranking_eligible'] and not release['fits']
    for q in planner.BUDGETS:
        regions = {}
        net = 0
        for g, fields in rows.items():
            differences = []
            for f in fields:
                record = previous[f"{SEARCH}/{g}/{plan['map_method']}/{f}.json"]['results']
                old, new = (record[k]['summary'][q] for k in ('contrast', 'diverse'))
                net += new['hits'] - old['hits']
                differences.append(new['value'] - old['value'])
                after = release['arms'][plan['arm']]['fields'][f][q]
                assert after['hits'] == new['hits'] and after['chains'] <= after['returned']
                effect = release['effect']['fields'][f]
                assert effect['original_pool'] == effect['new_pool']
            regions[g] = mean(differences)
        assert release['effect']['mean'][q] == mean(regions.values())
        assert release['changes']['total'][q]['net'] == net


def test_smoothed_review_decisions_keep_the_registered_cutoffs_and_strong_targets(benchmark):
    config, source, data, _ = benchmark
    archive = read(ARCHIVE/'smoothing-evidence.json')
    reports = {m: archive[f'{SEARCH}/{m}/comparison.json'] for m in study_placement_plan.PARENTS}
    rows, reviews = {}, {}
    for g, fields in source.items():
        rows[g], reviews[g] = {}, {}
        for f, measured in fields.items():
            image, truth, pitch = study_field(f, Path(config['data_root']))
            maps = {m: _score(measured, f, m) for m in reports}
            thresholds = {m: r['fields'][g][f]['raw']['threshold'] for m, r in reports.items()}
            for arm, recipe in study_placement_plan.ARMS.items():
                maps[arm] = smoothing.smooth(maps[recipe.method], pitch, recipe.smooth_nm)
                thresholds[arm] = reports[recipe.method]['fields'][g][f][str(recipe.smooth_nm)]['threshold']
            rows[g][f] = study_placement_plan._measure(SEARCH, g, f, image=image, truth=truth, pitch=pitch,
                                                       scores=maps, thresholds=thresholds, reviews=data['reviews'][g][f])
            reviews[g][f] = {m: rows[g][f]['reviews'][m] for m in study_placement_plan.ARMS}
    decisions = study_placement_plan._decisions(SEARCH, rows, data['native'], {m: r['sources'] for m, r in reports.items()})
    for method, decision in decisions.items():
        arm = planner._smooth_arm(SEARCH, method, data['native'], decision, reviews)
        parent = decision['parent']
        originals = {f: work[parent] for fields in data['reviews'].values() for f, work in fields.items()}
        measured, proofs = planner._findings(SEARCH, arm, {parent: originals}, smoothing=True,
                                             registered=decision['review'])
        assert measured[parent] == decision['review']
        for owner, values in proofs.items():
            assert sorted({r['region'] for r in values}) == decision['review']['actions'][owner]
    with pytest.raises(ValueError, match='Foreign smoothing'):
        planner._smooth_arm(SEARCH, 'W@50', data['native'], decisions['W@100'], reviews)
