"""Replay measured development decisions and inspect current protected recipes without fitting."""
from contextlib import closing
import json
import sqlite3

import pytest

from nomad_harness import (finalist, study_build, study_encoder_plan, study_evidence, study_meter,
                           study_native_plan, study_placement_plan, study_queue, study_selection as selection)
from nomad_harness.data import MARKED
from nomad_harness.research import digest
from nomad_harness.study_recipe import BASES
from nomad_harness.study_roles import Split, verify
from test_finalist import draw, read, roster
from test_study_evidence import SEARCH, inputs


def test_sealed_confirmation_replays_original_pair_without_outer_inputs():
    first, second = draw(SEARCH, 'inner'), draw(SEARCH, 'confirmation')
    history = read('confirmation-evidence')
    original, result = history[SEARCH+'.plan.json'], history['results.json'][SEARCH]
    frozen = selection._freeze(SEARCH, first, roster(SEARCH, first))
    verify(frozen)
    assert selection.decide(frozen)['state'] == 'pending'
    evaluation = frozen['finalist']
    assert evaluation['ranking']['method'] == result['challenger'] == original['method']
    target = result['replayed_field']
    method, fold = result['challenger'], MARKED[target]['group']
    proof = dict(search=SEARCH, method=method, field=target, head=original['arms'][method][fold]['head'],
                 receipt_digest=first[f'inner/{SEARCH}/{fold}/{method}/0']['receipt_digest'],
                 status='matched', evidence=digest(result))
    decision = selection._settle(frozen, second, proof=proof)
    comparison = decision['receipt']['comparison']
    assert decision['selected'] == result['selected']
    assert decision['receipt']['lock']['seed_offset'] == 0
    assert comparison['mean_dice_gain'] == result['mean']
    assert {g: v['delta']['dice'] for g, v in comparison['regions'].items()} == result['regions']
    assert selection.replay(json.loads(json.dumps(decision, allow_nan=False))) == decision
    omitted = {k: v for k, v in second.items() if v['fold'] != fold}
    assert selection._settle(frozen, omitted, proof=proof)['state'] == 'pending'
    with pytest.raises(ValueError, match='Modified numeric receipt'):
        selection.replay(dict(decision, selection=dict(decision['selection'], second=omitted)))
    with pytest.raises(ValueError, match='Different decision'):
        selection.replay(dict(decision, selected='W'))
    with pytest.raises(ValueError, match='Foreign'):
        selection._settle(frozen, first, proof=proof)


def test_direct_reference_lock_and_incomplete_confirmation_dispositions():
    first = draw(SEARCH, 'inner', {'L', 'W'})
    limited = selection._freeze(SEARCH, first, roster(SEARCH, first), budget_limited=True)
    assert selection.confirmation(limited) is None
    decision = selection.decide(limited)
    assert decision['selected'] == 'W' and decision['receipt']['lock']['budget_limited_fallback']
    full = draw(SEARCH, 'inner')
    frozen = selection._freeze(SEARCH, full, roster(SEARCH, full))
    methods = frozen['finalist']['request']['methods']
    for method in methods:
        missing = {k: v for k, v in draw(SEARCH, 'confirmation').items() if v['method'] != method}
        pending = selection._settle(frozen, missing)
        assert pending['state'] == 'pending'
        folds = pending['receipt']['missing'][method]
        terminal = selection.decide(frozen, blocked={method: 'Absent from supplied folds '+', '.join(folds)})
        if method == 'W':
            assert terminal['state'] == 'blocked' and terminal['selected'] is None
            with pytest.raises(ValueError, match='No frozen'):
                selection.outer(terminal)
        else:
            assert terminal['selected'] == 'W' and terminal['reason'].startswith('Challenger blocked')


def test_evaluator_products_cover_marked_timing_only_and_retain_the_repeat():
    # A measurement job tests the product parser only. Its times never rank a study method.
    paths = sorted(study_meter.HOME.glob('*/ledger.sqlite'))
    for path in paths:
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)) as db:
            row = db.execute("SELECT manifest,manifest_hash FROM study WHERE state='complete'").fetchone()
            if not row:
                continue
            config = study_queue._record(*row)
            if config.get('scope') != 'timing':
                continue
            auth = study_queue._record(*db.execute(
                "SELECT authorization,identity FROM comparisons WHERE id='measurement' AND state='complete'").fetchone())
            products = {}
            for pair in db.execute("SELECT result,result_hash FROM steps WHERE role='evaluate' AND state='committed'"):
                value = study_queue._record(*pair)
                record = value['record']
                products.setdefault(record['fold'], {})[record['method']] = value
        rows = selection._products(config, auth, products)
        assert len(rows) == len(BASES)
        for record in rows.values():
            assert set(record['predictions']) == set(record['validation_fields']) | set(record['repeats'])
            timing = selection._timings({record['fold']: record})
            assert len(timing['seconds']) == len(record['validation_fields'])
            assert len(timing['seconds']) < len(record['predictions'])
            assert timing == record['timing']
        fold, = products
        exchanged = {fold: dict(products[fold], W=products[fold]['E'])}
        with pytest.raises(ValueError, match='development partition'):
            selection._products(config, auth, exchanged)
        products[fold].pop('E')
        with pytest.raises(ValueError, match='product roster'):
            selection._products(config, auth, products)
        return
    pytest.skip('Requires a completed local measurement ledger')


def test_registered_smoothing_reuses_the_exact_parent_once_per_draw():
    native = draw(SEARCH, 'inner')
    _, plan = study_placement_plan._schedule(SEARCH, native, {})
    assert selection._role(plan) == 'segmentation'
    build = study_build.identity(study_build.package())
    recipes = {v['method']: v for v in study_meter.jobs(Split(SEARCH, plan['folds'][0]), {'numeric_build': build})}
    recipes.update({v['method']: v for v in study_placement_plan.jobs(plan)})
    for arm in plan['arms']:
        parent = plan['procedures'][arm]['method']
        confirmation = [job for g in plan['folds']
                        for job in selection._jobs(Split(SEARCH, g, 'confirmation', finalist.SECOND), arm, recipes)]
        assert sum(v['reuse'] is None for v in confirmation) == len(plan['folds']) * len({'W', parent})
        for job in confirmation:
            split = Split(**job['split'])
            assert split.offset == finalist.SECOND and split.search == SEARCH
            if job['method'] == arm:
                assert job['reuse'] == study_queue.identity(split, parent)
                assert job['procedure'] == plan['procedures'][arm]
        outer = Split(SEARCH, SEARCH, 'outer')
        jobs = selection._jobs(outer, arm, recipes)
        assert [v['method'] for v in jobs if v['reuse'] is None] == list(BASES)
        assert jobs[-1]['reuse'] == study_queue.identity(outer, parent)
        with pytest.raises(ValueError, match='protected fit'):
            selection._jobs(outer, arm, {**recipes, parent: recipes['E']})
    for method in BASES:
        jobs = selection._jobs(Split(SEARCH, SEARCH, 'outer'), method, recipes)
        assert len(jobs) == len(BASES) and all(not job['reuse'] for job in jobs)


def test_native_guardrails_and_qualified_training_retain_actual_grants(inputs):
    diagnostics = study_evidence.diagnose(SEARCH, **inputs)
    native = inputs['native']
    candidates = roster(SEARCH, native)
    for g, fields in inputs['reviews'].items():
        for f, methods in fields.items():
            with pytest.raises(ValueError, match='native retrieval'):
                selection._baseline(diagnostics, methods['W'], g, f, 'E')
            for m, observation in methods.items():
                values, common = selection._baseline(diagnostics, observation, g, f, m)
                assert values['Q10'] == observation['results']['contrast']['summary']['Q10']['value']
                source = native[f'inner/{SEARCH}/{g}/{m}/0']
                candidates[m].setdefault('local', {})[f] = dict(receipt_digest=source['receipt_digest'],
                    shared_with_W=common, **{k: values[k] for k in finalist.LOCAL})
    selection._guardrails(candidates)
    frozen = selection._freeze(SEARCH, native, candidates)
    assert frozen['finalist']['ranking']['method'] == read('confirmation-evidence')[SEARCH+'.plan.json']['method']
    for g, fields in diagnostics['shared'].items():
        for f, paired in fields.items():
            common = paired['E vs W']
            evidence = candidates['E']['evidence']['local_vs_W'][f]
            assert evidence['Err'] == common['Err'] and evidence['shared'] == common['shared']
            assert evidence['eligible'] == common['eligible']
    grid = study_encoder_plan.proposals(SEARCH, diagnostics, native=native)
    assert any(selection._role(plan) == 'diagnostic' for plan in grid['plans'].values())
    brightness = study_native_plan.proposals(SEARCH, diagnostics, native=native)
    plan, = brightness['plans'].values()
    assert selection._role(plan) == 'segmentation'
    build = study_build.identity(study_build.package())
    recipes = {v['method']: v for v in study_meter.jobs(Split(SEARCH, plan['folds'][0]), {'numeric_build': build})}
    recipes.update({v['method']: v for v in study_native_plan.jobs(plan)})
    for arm in plan['arms']:
        jobs = selection._jobs(Split(SEARCH, SEARCH, 'outer'), arm, recipes)
        assert len(jobs) == len(BASES)+1 and all(j['reuse'] is None for j in jobs)
        assert selection._source(jobs[-1]) == plan['operations'][arm]
