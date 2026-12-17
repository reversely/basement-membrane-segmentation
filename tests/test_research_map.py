"""End-user claims must trace to the actual stored comparisons and the screened IDs."""
import json

import pytest

from nomad_harness.comparisons import compare, paired, read_training
from nomad_harness.data import GROUPS
from nomad_harness.factor_design import existing_interactions
from nomad_harness.fixed_board import paired as field_counts
from nomad_harness.research_map import DOCS, REPORTS, read, research


def test_concurrent_consumers_share_one_verified_publication():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from nomad_harness.research_map import _research, publication_version

    consumers = Barrier(3)
    def request():
        consumers.wait()
        return research()
    before = publication_version()
    _research.cache_clear()
    with ThreadPoolExecutor(max_workers=consumers.parties) as pool:
        records = [pool.submit(request) for _ in range(consumers.parties)]
    result = [f.result() for f in records]
    if before!=publication_version():
        pytest.skip('A new result was published during the simultaneous requests')
    assert all(r is result[0] for r in result)
    assert _research.cache_info().misses==1


def test_visible_totals_match_ordinary_and_isolated_work_receipts():
    from nomad_harness.desk import trial_status
    ledgers = trial_status()
    if not ledgers:
        pytest.skip('Private trial ledgers are unavailable')
    for row in ledgers:
        if row['status']!='complete':
            continue
        path = DOCS/'experiments'/row['id']/'results.json'
        cost = read(path)['cost']
        assert row['cpu_seconds']==pytest.approx(cost['cpu_seconds'])
        assert row['elapsed_seconds']==pytest.approx(cost['elapsed_seconds'])


def test_fixed_claim_uses_same_five_groups_and_pixel_counts():
    result = research()['comparison']
    recorded = read(REPORTS/result['run']/'comparison.json')['results']
    for stat in ('dice','precision','recall'):
        assert result['estimate']['delta'][stat] == pytest.approx(recorded['means']['delta'][stat])
    before, after = {}, {}
    for field, row in result['fields'].items():
        before[field], after[field] = row['parent'], row['changed']
        assert before[field]['painted'] == after[field]['painted']
        assert after[field]['intersection']-before[field]['intersection'] == row['recovered']-row['lost']
        assert after[field]['predicted']-before[field]['predicted'] == (
            row['recovered']-row['lost']+row['new_unmarked']-row['removed_unmarked'])
    assert compare(before,after,GROUPS) == result['estimate']
    after.pop(next(iter(after)))
    with pytest.raises(ValueError,match='Incomplete'):
        compare(before,after,GROUPS)


def test_common_ranking_retains_every_control_and_ignores_secondary_grids():
    data = research()
    rows = data['fixed_results']
    assert rows and data['best_fixed']==next(r for r in rows if r['supported'])
    assert rows==sorted(rows,key=lambda r:(-r['candidate']['dice'],r['trial'],r['arm']))
    for r in rows:
        result = read(DOCS/'experiments'/r['trial']/'results.json')['results']
        design = read(DOCS/'experiments'/r['trial']/'design.json')
        native = design['operator']=='prompt-transfer'
        if native:
            assert r['arm']==design['primary']=='protected'
            assert set(r['controls'])=={'overlap-archive',design['motivation']['arm'],'coarse','source','unpruned'}
        elif design['operator']=='reference-recognition':
            assert r['arm']=='overlap-'+design['primary']
            assert set(r['controls'])=={'overlap-'+k for k in design['controls']}
            assert set(design['controls'])=={
                design['baseline'],design['alternate'],'archive','late',
                *(set(design['arms'])-{design['primary']})}
            assert set(r['controls'])==set(result['comparisons'])
        elif design['operator'] in ('axis-exchange','spatial-head','field-centering'):
            assert r['arm']==result['candidate']=='overlap-'+design['primary']
            assert result['reference']=='overlap-archive'
            assert set(design['arms'])=={design['primary'],*design['controls']}
            assert set(r['controls'])==set(result['comparisons'])=={
                result['reference'],*('overlap-'+k for k in design['controls'])}
            assert result['control'] in r['controls']
            assert result['comparisons']==result['grids']['overlap']['comparisons']
        else:
            assert r['arm'].startswith('overlap-')
            assert {'overlap-archive','overlap-linear'} < set(r['controls'])
            assert all(k.startswith('overlap-') for k in r['controls'])
        assert r['reference']==data['comparison']['estimate']['candidate']
        for k,gain in r['controls'].items():
            pair = field_counts(result['fields'],r['arm'],k)
            assert pair['candidate']==r['candidate']
            assert pair['delta']['dice']==gain
        supported = min(r['controls'].values())>0
        if design['operator'] in ('axis-exchange','spatial-head','field-centering'):
            checks = result['checks']
            assert checks and set(result['failed'])=={k for k,v in checks.items() if not v}
            for arm in design['controls']:
                assert checks['better_'+arm]==(r['controls']['overlap-'+arm]>0)
            assert result['prediction_met']==all(checks.values())
            supported = result['prediction_met']
        if design['operator']=='reference-recognition':
            verdict = result['decision']
            recovered = [g for g in design['targets'] if verdict['regions'][g]['recall']>0
                         and verdict['regions'][g]['route']>0]
            assert recovered==verdict['recovered']
            supported &= len(recovered)>=design['required']
        assert r['supported']==supported


def test_frozen_path_reassessment_preserves_deferral_and_publishes_a_separate_proposal():
    from interplane import route_review
    folder = DOCS/'cycles'/route_review.KIND
    item = read(folder/'assessment.json')
    parent = route_review.audit.TRIAL
    area = next(a for a in research()['areas'] if a['id']==read(folder/'plan.json')['policy']['area'])
    topics = {t['id']:t for t in area['threads']}
    assert topics[parent]['source_check']['status']=='defer'
    revised = topics[parent]['prerequisite']
    assert revised['trial']==folder.name and revised['assessment']['action']==item['decision']
    assert revised['assessment']['finding']==item['classification']['reason']
    assert len(topics[folder.name]['observations']['rows'])==read(folder/'check.json')['replay']['packets']
    idea = next(p for p in area['literature']['proposals'] if p['id']=='after-'+parent)
    assert idea['stage']=='future-protocol' and revised['assessment']['finding'] in idea['reason']


def test_every_screened_id_and_journal_thread_is_reachable():
    data = research()
    json.dumps(data,allow_nan=False)
    topics = {t['id']:t for a in data['areas'] for t in a['threads']}
    for study in data['waiting_studies']:
        plan = read(DOCS/'cycles'/study['cycle']/'plan.json')
        missing = [k for k in plan['seeds'] if not (DOCS/'experiments'/k/'results.json').exists()]
        assert missing and [v['trial'] for v in study['needs']]==missing
        assert study['id'] not in topics
        for v in study['needs']:
            if v['thread']:
                assert topics[v['thread']]['area']==v['area']
            else:
                supplier = read(DOCS/'cycles'/v['cycle']/'plan.json')
                assert v['trial'] in [s['trial'] for s in supplier['policy']['experiments'].values()]
    assert all(e['threads'] for e in data['entries'])
    for e in data['entries']:
        assert all(e['slug'] in topics[k]['entries'] for k in e['threads'])
    for area in data['areas']:
        lit = area['literature']
        if not lit:
            continue
        assert lit['hits'] == sum(len(r['ids']) for r in lit['searches'])
        assert lit['records'] == len({i for r in lit['searches'] for i in r['ids']})
        for paper in lit['papers']:
            if paper['status']=='included':
                assert paper['evidence'] and paper['limits'] and paper['url'].startswith('https://')
        reviewed = {p['id'] for p in lit['papers'] if p['status']=='included'}
        assert all(set(t['sources']) <= reviewed and t['control'] and t['reject'] for t in lit['proposals'])
        dates = [p['first_available']['value'] for p in lit['papers'] if p.get('first_available')]
        assert dates == sorted(dates)
        for idea in lit['completed']+lit['registered']+lit['proposals']:
            assert all(idea['id'] in topics[t]['proposals'] for t in idea['threads'])
            order = data['review']['proposal_order']
            assert all(order.index(k) < order.index(idea['id']) for k in idea['depends_on'])
    retained = [(a['id'],p) for a in data['areas'] if a['literature']
                for p in a['literature']['papers'] if p['status']=='included']
    assert len(retained) == data['review']['readings']
    assert len({(p['source'],p['id']) for _,p in retained}) == data['review']['included']
    for area,p in retained:
        assert set(p['also_included']) == {a for a,q in retained if
            (p['source'],p['id']) == (q['source'],q['id']) and area!=a}


def test_interaction_only_uses_complete_matched_draws():
    data = read_training(REPORTS/'inner01')
    observed = existing_interactions(data)
    assert set(observed) == {('T40', 0)}
    local, control = observed['T40', 0]['interactions']
    for contrast in (local, control):
        added = contrast['first']
        joint = paired(data, 'T40', 'W+E', added+'+E')
        native = paired(data, 'T40', 'W', added)
        assert contrast['interaction'] == pytest.approx(joint['delta']['dice']-native['delta']['dice'])
    assert local['interaction'] < 0 < control['interaction']
    second = next(key for key in data if key[:2] == ('T40','W') and key[2] > 0)
    data['T40', 'B-local', 0]['samples'] = data[second]['samples']
    with pytest.raises(ValueError, match='different samples'):
        existing_interactions(data)


def test_current_changes_report_the_correct_units_per_comparator():
    data = research()
    for area in data['areas']:
        for t in area['threads']:
            for r in t['effects']:
                a,b = r['parent']['dice'], r['candidate']['dice']
                source = DOCS/'experiments' if r.get('trial') else REPORTS
                assert (source/r['run']/r['evidence']).is_file()
                assert r['delta']['dice'] == pytest.approx(b-a)
                if a:
                    assert r['relative'] == pytest.approx((b-a)/a)
                else:
                    assert r['relative'] is None
