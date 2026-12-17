"""End-user claims must trace to the actual stored comparisons and the screened IDs."""
import json

import pytest

from nomad_harness.comparisons import compare
from nomad_harness.data import GROUPS
from nomad_harness.research_map import REPORTS, read, research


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


def test_every_screened_id_and_journal_thread_is_reachable():
    data = research()
    json.dumps(data,allow_nan=False)
    topics = {t['id']:t for a in data['areas'] for t in a['threads']}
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


def test_current_changes_report_the_correct_units_per_comparator():
    data = research()
    for area in data['areas']:
        for t in area['threads']:
            for r in t['effects']:
                a,b = r['parent']['dice'], r['candidate']['dice']
                assert (REPORTS/r['run']/r['evidence']).is_file()
                assert r['delta']['dice'] == pytest.approx(b-a)
                if a:
                    assert r['relative'] == pytest.approx((b-a)/a)
                else:
                    assert r['relative'] is None
