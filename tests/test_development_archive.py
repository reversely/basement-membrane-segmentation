"""Independently check the published development decisions without local images."""
import json
from pathlib import Path
from statistics import mean

from nomad_harness.data import GROUPS, MARKED


def archived(name):
    directory = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01'
    return json.loads((directory/(name+'.json')).read_text(encoding='utf-8'))


def test_published_confirmation_pairs():
    first = archived('inner-receipts')
    second = archived('confirmation-receipts')
    evidence = archived('confirmation-evidence')
    assert set(evidence['results.json']) == set(GROUPS)
    checked = set()
    for search, result in evidence['results.json'].items():
        plan = evidence[search+'.plan.json']
        method = result['challenger']
        assert method == plan['method']
        assert plan['means'][method] == max(plan['means'].values())
        effects = {}
        for fold in set(GROUPS)-{search}:
            scores = {}
            draws = set()
            for arm in ('W', method):
                key = f"confirmation/{search}/{fold}/{arm}/{plan['seed_offset']}"
                checked.add(key)
                row = second[key]
                assert row['method']==arm and row['fold']==fold
                assert set(row['train_fields']) == {
                    f for f,v in MARKED.items() if v['group'] not in (search,fold)}
                assert set(row['fields']) == {f for f,v in MARKED.items() if v['group']==fold}
                assert row['coordinate_digest'] != first[f'inner/{search}/{fold}/{arm}/0']['coordinate_digest']
                draws.add(row['coordinate_digest'])
                scores[arm] = mean(v['dice'] for v in row['fields'].values())
            assert len(draws)==1
            effects[fold] = scores[method]-scores['W']
        assert result['regions']==effects
        assert result['mean']==mean(effects.values())
        assert result['selected']==(method if result['mean']>0 else 'W')
    assert checked==set(second)
