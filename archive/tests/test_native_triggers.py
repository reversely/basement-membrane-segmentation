"""Private replay of recorded inner observations, without fitting or changing any study."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import encoder_triggers, evidence, native_triggers
from nomad_harness.data import GROUPS, MARKED, ROOT, study_field
from nomad_harness.encoder import sha256
from nomad_harness.research import digest


LOCAL = ROOT / '.nomad' / 'inner01'


def read(name):
    return json.loads((ROOT / 'artifacts/reports/inner01' / (name + '-evidence.json')).read_text())


def inputs(search):
    return (read('mechanisms')[search + '.json'], read('losses')[search + '/results.json'],
            read('controls')[search + '.json'])


def fits(search, phase='inner'):
    records = json.loads((ROOT / 'artifacts/reports/inner01' / (phase + '-receipts.json')).read_text())
    return {key: row for key, row in records.items() if key.split('/')[1] == search}


def benchmark(search, *reports, **kwargs):
    return native_triggers.diagnose(search, *reports, native=fits(search), **kwargs)


def site_bytes(search):
    directory = LOCAL / 'losses' / search
    if not directory.is_dir():
        pytest.skip('Requires the original development site archives')
    return {f: (directory / (f + '.npz')).read_bytes() for f, v in MARKED.items() if v['group'] != search}


@pytest.mark.parametrize('search', GROUPS)
def test_benchmark_recurrence_rebuilt_from_fields(search):
    measures, losses, controls = inputs(search)
    result = benchmark(search, measures, losses, controls)
    assert result['folds'] == sorted(set(GROUPS) - {search})
    expected = {}
    for brief in read('trials').values():
        plan = next(v for v in brief if v['search'] == search)
        if plan['methods']:
            expected[plan['parent']] = plan
    assert {j['parent'] for j in result['training']} == expected.keys()
    for job in result['training']:
        original = expected[job['parent']]
        assert job['arms'] == original['methods']
        assert job['fits'] == 2 * len(job['folds']) == 8
        assert job['support'][0]['regions'] == original['trigger']
        assert job['support'][0]['cause'] == 'recall_rank'
        assert len(set(job['support'][0]['regions'])) >= 2
    for pair, v in result['comparisons'].items():
        assert v['mask']['fields'] == len(result['fields'])
        assert v['mask']['delta']['dice'] == pytest.approx(v['mean']['dice'])
        for g, r in v['regions'].items():
            actual = r['delta']
            measured = measures['evidence'][pair]['regions'][g]
            assert all(actual[k] == x for k, x in measured.items())
            fraction = losses['evidence'][pair]['regions'][g]['rank_fraction']
            if fraction is None:
                assert r['recall']['rank_fraction'] is None
            else:
                assert r['recall']['rank_fraction'] == pytest.approx(fraction)
    for report in (measures, losses, controls):
        report['fields'] = dict(reversed(report['fields'].items()))
    assert benchmark(search, measures, losses, controls) == result
    assert result['digest'] == digest({k: v for k, v in result.items() if k != 'digest'})


def test_recall_rank_and_equal_area_rank_are_distinct_questions():
    search = 'T24'
    result = benchmark(search, *inputs(search), sites=site_bytes(search))
    probes = [p for p in result['probes'] if p['comparison'] == 'W+E vs E' and p['family'] == 'B']
    assert {p['cause']: p['regions'] for p in probes} == {'faint_rank': ['T01'], 'recall_rank': ['T28']}
    assert all(p['fits'] == 0 for p in probes)
    assert all(job['parent'] != 'W+E' for job in result['training'])
    for row in result['fields'].values():
        for pair, areas in row['areas'].items():
            for area, changes in areas.items():
                ids = [site for values in changes.values() for site in values]
                assert len(ids) == len(set(ids)) == row['low_sites']
                if area == '0.02':
                    assert changes['lost'] == [s['id'] for s in row['losses'][pair]['sites']]


def test_zero_reach_and_route_checks_use_original_images():
    search = 'T01'
    sites = site_bytes(search)
    measures, losses, controls = inputs(search)
    initial = benchmark(search, measures, losses, controls)
    assert initial['zero_faint']['T28']['status'] == 'missing_checks'
    assert initial['comparisons']['W vs L']['regions']['T28']['faint']['finding'] == 'Area trade-off'
    assert any(p['required'] == 'route_recovery' for p in initial['pending'])
    root = Path(json.loads((LOCAL / 'config.json').read_text())['data_root'])

    def source(f, m):
        identity = measures['fields'][MARKED[f]['group']][f][m]['score_hash']
        path = LOCAL / 'objects' / (identity + '.npz')
        assert sha256(path) == identity
        return path

    archives = {m: source('T28', m).read_bytes() for m in ('L', 'W')}
    image = study_field('T28', root)[0]
    audit = {'T28': native_triggers.audit_native('T28', image, archives)}
    routes = {}
    for f in measures['fields']['T32']:
        original, truth, pitch = study_field(f, root)
        ref = evidence.reference(original, truth, pitch)
        scores = {}
        for method in ('L', 'W'):
            with np.load(source(f, method), allow_pickle=False) as z:
                scores[method] = z[f]
        routes[f] = encoder_triggers.observe_routes(
            search, 'T32', f, truth=truth, ref=ref, scores=scores, methods=('L', 'W'),
            measurements=measures['fields']['T32'][f])
    result = benchmark(search, measures, losses, controls, sites=sites, routes=routes, audit=audit)
    assert result['zero_faint']['T28']['status'] == 'confirmed'
    assert {p['cause']: p['regions'] for p in result['probes'] if p['parent'] == 'W'} == {
        'zero_faint': ['T28'], 'route_loss': ['T32']}
    assert all(j['family'] != 'D' for j in result['training'])
    route = result['comparisons']['W vs L']['regions']['T32']
    assert all(route['delta'][k] is not None for k in ('middle_recovery', 'chord_recovery', 'chord_P'))
    wrong = {'T28': native_triggers.audit_native('T28', study_field('T26', root)[0], archives)}
    invalid = benchmark(search, measures, losses, controls, sites=sites, audit=wrong)
    assert invalid['repair'] and not invalid['training']


@pytest.mark.parametrize('search,candidate', [('T01', 'B-local'), ('T40', 'B-local+E')])
def test_assessment_replays_and_cannot_stand_in_for_removal(search, candidate):
    report = read('assessment')[f'{search}/{candidate}/results.json']
    roster = {r['job'] for region in report['fields'].values() for row in region.values()
              for r in row['inputs'].values()}
    native = {k: v for k, v in (fits(search) | fits(search, 'adaptive')).items() if k in roster}
    result = native_triggers.assess(search, report, native=native)
    for other, expected in report['summary'].items():
        actual = result['comparisons'][report['plan']['candidate'] + ' vs ' + other]
        assert all(expected['mean'][k] == v for k, v in actual['mean'].items())
    baseline = benchmark(search, *inputs(search))
    with pytest.raises(ValueError, match='direction authorization'):
        native_triggers.removal(baseline, report, native=native)
    root = LOCAL / 'assessment' / search / report['plan']['candidate']
    if root.is_dir():
        sites = {f: (root / (f + '.json.gz')).read_bytes() for f in result['fields']}
        replay = native_triggers.assess(search, report, native=native, sites=sites)
        assert all(v['areas'] for v in replay['fields'].values())
        assert not any(candidate in j['arms'] for j in replay['training'])


def test_foreign_and_incomplete_records_cannot_authorize_training():
    search = 'T01'
    measures, losses, controls = inputs(search)
    with pytest.raises(ValueError, match='Foreign'):
        benchmark(search, measures, inputs('T24')[1], controls)
    with pytest.raises(ValueError, match='Foreign'):
        benchmark(search, measures, losses, controls, routes=inputs('T24')[0]['fields']['T01'])
    with pytest.raises(ValueError, match='foreign inner fit'):
        native_triggers.diagnose(search, measures, losses, controls, native=fits('T24'))
    losses['fields'].pop('T24')
    with pytest.raises(ValueError, match='incomplete'):
        benchmark(search, measures, losses, controls)
