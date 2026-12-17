"""Replay real development evidence without running a fit or reading any outer outcome."""
import json
from statistics import mean, median

import pytest

from nomad_harness import finalist
from nomad_harness.data import GROUPS, MARKED, ROOT
from nomad_harness.research import digest


def read(name):
    return json.loads((ROOT / 'artifacts/reports/inner01' / (name + '.json')).read_text())


def draw(search, phase, methods=None):
    return {k: v for k, v in read(phase + '-receipts').items()
            if k.split('/')[1] == search and (methods is None or v['method'] in methods)}


def roster(search, rows):
    archive = read('confirmation-evidence')[search + '.plan.json']
    mechanisms = read('mechanisms-evidence')[search + '.json']
    # The archived runtime digest covers the source manifest and pinned environment.
    return {v['method']: dict(role='segmentation', source_digest=v['runtime_digest'],
                              training_recipe=dict(protocol='NOMAD Phase 4', method=v['method']),
                              ranking_mode='contrast', measurement_version=mechanisms['implementation'],
                              evidence=archive['evidence'],
                              concerns=[digest(details['findings']) for pair, details in mechanisms['evidence'].items()
                                        if v['method'] in pair.split(' vs ')])
            for v in rows.values()}


@pytest.mark.parametrize('search', GROUPS)
def test_four_fold_ranking_and_second_draw_replay(search):
    first, second = draw(search, 'inner'), draw(search, 'confirmation')
    archived = read('confirmation-evidence')
    original = archived[search + '.plan.json']
    result = archived['results.json'][search]
    candidates = roster(search, first)
    mechanisms = read('mechanisms-evidence')[search + '.json']
    for row in first.values():
        method, fold = row['method'], row['fold']
        for f, mask in row['fields'].items():
            observed = mechanisms['fields'][fold][f][method]
            assert observed['score_hash'] == original['arms'][method][fold]['parent']
            assert all(mask[k] == observed[k] for k in mask)
            candidates[method].setdefault('local', {})[f] = dict(
                receipt_digest=row['receipt_digest'], P=observed['P'],
                R=observed['0.02']['R'], F=observed['0.02']['F'])
    frozen = finalist.plan(search, first, candidates)
    assert frozen['ranking'] == dict(method=original['method'], leaders=[original['method']], path=['mean_dice'])
    assert frozen['request']['fits'] == len(second)
    assert all(t is None for t in frozen['timings'].values())
    for method, comparison in frozen['comparisons'].items():
        assert comparison['candidate']['dice'] == original['means'][method]
        assert comparison['candidate']['dice'] == mean(mean(v['dice'] for v in r['fields'].values())
                                                         for r in first.values() if r['method'] == method)
        assert comparison['fields_per_region'] == {
            g: sum(x['group'] == g for x in MARKED.values()) for g in GROUPS if g != search}
        assert comparison['fields'] == len(comparison['field_deltas']) == sum(comparison['fields_per_region'].values())
        for f, delta in comparison['field_deltas'].items():
            assert delta['Err'] is None and delta['Q10'] is None
            assert delta['F'] == candidates[method]['local'][f]['F'] - candidates['W']['local'][f]['F']
            if comparison['delta']['dice'] > 0 and delta['F'] < 0:
                assert 'F' in comparison['tradeoffs'][f]
    method = result['challenger']
    target = result['replayed_field']
    fold = MARKED[target]['group']
    proof = dict(search=search, method=method, field=target, head=original['arms'][method][fold]['head'],
                 receipt_digest=first[f'inner/{search}/{fold}/{method}/0']['receipt_digest'],
                 status='matched', evidence=digest(result))
    decision = finalist.decide(frozen, second, replay=proof)
    assert decision['selected'] == result['selected']
    assert decision['reason'] == result['reason']
    comparison = decision['receipt']['comparison']
    assert comparison['mean_dice_gain'] == result['mean']
    assert {g: v['delta']['dice'] for g, v in comparison['regions'].items()} == result['regions']
    lock = decision['receipt']['lock']
    assert lock['seed_offset'] == 0
    assert lock['training_seeds'] == {f: int(f[1:]) for f in comparison['field_deltas']}
    assert frozen['request']['training_seeds'] == {
        f: seed + original['seed_offset'] for f, seed in lock['training_seeds'].items()}
    assert finalist.replay(decision, dict(reversed(first.items())), dict(reversed(second.items()))) == decision
    with pytest.raises(ValueError, match='replay mismatch'):
        finalist.replay(decision, first)
    with pytest.raises(ValueError, match='saved-build replay'):
        finalist.decide(frozen, second, replay=dict(proof, head=original['arms']['W'][fold]['head']))


def test_reference_fallback_and_missing_denominators():
    search = GROUPS[0]
    rows = draw(search, 'inner', {'W', 'L'})
    candidates = roster(search, rows)
    controls = read('controls-evidence')[search + '.json']
    candidates['constant'] = dict(role='negative_control', evidence=digest(controls))
    candidates['roll_W'] = dict(role='artificial_mismatch', evidence=digest(controls))
    frozen = finalist.plan(search, rows, candidates, budget_limited=True)
    assert frozen['excluded'] == {'constant': 'negative_control', 'roll_W': 'artificial_mismatch'}
    assert frozen['request'] is None
    assert frozen['comparisons']['L']['mean_dice_gain'] < 0
    decision = finalist.decide(frozen)
    assert decision['selected'] == 'W' and decision['receipt']['lock']['budget_limited_fallback']
    assert decision['receipt']['comparison'] is None
    assert finalist.replay(decision, rows) == decision
    rows.pop(next(k for k, r in rows.items() if r['method'] == 'W'))
    incomplete = finalist.decide(finalist.plan(search, rows, candidates))
    assert incomplete['state'] == 'blocked' and incomplete['selected'] is None


def test_adaptive_pair_uses_only_recorded_inference_timings_and_both_arms():
    brief = next(b for b in read('trials-evidence')['W+E-brightness.json'] if b['methods'])
    search = brief['search']
    first = draw(search, 'inner')
    adaptive = draw(search, 'adaptive', brief['methods'])
    candidates = roster(search, first | adaptive)
    for m in brief['methods']:
        times = [r['inference_seconds'] for r in adaptive.values() if r['method'] == m]
        candidates[m].update(parent=brief['parent'], changes=[m], source_digest=brief['revision']['operator'],
                             controls=[other for other in brief['methods'] if other != m], evidence=digest(brief),
                             timing=dict(protocol=brief['revision']['runner'], seconds=times))
    frozen = finalist.plan(search, first | adaptive, candidates)
    for m in brief['methods']:
        actual = frozen['timings'][m]
        assert actual['n'] == len(brief['folds'])
        assert actual['median_seconds'] == median(r['inference_seconds'] for r in adaptive.values() if r['method'] == m)
    leader = frozen['ranking']['method']
    assert leader in brief['methods']
    assert finalist.decide(frozen)['state'] == 'pending'
    with pytest.raises(ValueError, match='Foreign'):
        finalist.decide(frozen, draw(search, 'confirmation'))
    failure = {leader: 'No second draw for this method in the archived confirmation receipts'}
    outcome = finalist.decide(frozen, blocked=failure)
    assert outcome['selected'] == 'W' and outcome['receipt']['comparison'] is None
    assert finalist.replay(outcome, first | adaptive) == outcome
    adaptive.pop(next(k for k, v in adaptive.items() if v['method'] != leader))
    incomplete = finalist.plan(search, first | adaptive, candidates)
    assert set(incomplete['excluded']) == set(brief['methods'])
    assert leader not in incomplete['comparisons']


def test_foreign_scopes_incomplete_pairs_and_mismatched_coordinates():
    search = GROUPS[0]
    first, second = draw(search, 'inner'), draw(search, 'confirmation')
    candidates = roster(search, first)
    with pytest.raises(ValueError, match='Foreign'):
        finalist.plan(search, first | draw(GROUPS[1], 'inner'), candidates)
    first_key = next(iter(first))
    row = first[first_key]
    data = dict(row, calibration_fields=row['validation_fields'])
    with pytest.raises(ValueError, match='Calibration'):
        finalist.plan(search, dict(first, **{first_key: data}), candidates)
    frozen = finalist.plan(search, first, candidates)
    assert finalist.decide(frozen, second)['state'] == 'pending'
    key = next(k for k, v in second.items() if v['method'] == 'W')
    original = second.pop(key)
    pending = finalist.decide(frozen, second)
    assert pending['state'] == 'pending' and pending['receipt']['comparison'] is None
    assert pending['receipt']['missing']['W'] == [original['fold']]
    blocked = finalist.decide(frozen, second, blocked={'W': 'W confirmation receipt missing from input'})
    assert blocked['state'] == 'blocked' and blocked['selected'] is None
    old = next(v for v in first.values() if v['fold'] == original['fold'] and v['method'] == 'W')
    second[key] = dict(original, coordinate_digest=old['coordinate_digest'])
    with pytest.raises(ValueError, match='Unpaired'):
        finalist.decide(frozen, second)
    frozen['ranking']['method'] = 'W'
    with pytest.raises(ValueError, match='Changed'):
        finalist.decide(frozen)
