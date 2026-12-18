"""Only inspect the public input panel and, after publication, its blinded counts."""
import pytest

from interplane import evidence_design, route_denominators as gate
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest


def test_public_gate_sources():
    public = gate._public()
    proof,r = public['proof'],public['release']
    assert proof['barrier']==digest(r['predictions'])==public['replay']['barrier']
    assert set(proof['fields'])==set(MARKED)
    for f,rows in proof['fields'].items():
        assert set(rows)==set(GRIDS)
        for grid,row in rows.items():
            prior = public['archive']['coverage'][MARKED[f]['group']]['evaluation'][f][grid]
            observed = r['evaluations'][f][grid]
            assert observed['geometry']==row['geometry']==public['replay']['fields'][f][grid]['geometry']
            assert observed['inventory']==row['inventory']==prior['receipt']
            assert observed['missed']==prior['counts']


def test_published_blinded_gate():
    trial = 'curved-route-denominators'
    if not (PUBLIC/trial/'results.json').is_file():
        pytest.skip('Awaiting the signed denominator release')
    _,release = evidence_design.parent(trial)
    result = release['counts']
    assert gate.validate(result)==result
    missing = []
    for fold in sorted(GROUPS):
        for grid in GRIDS:
            group = result['groups'][fold][grid]
            rows = [result['fields'][f][grid] for f,m in MARKED.items() if m['group']==fold]
            assert group['fields']==len(rows)
            assert group['represented_fields']==sum(v['unequal']>0 for v in rows)
            assert group['competing']==sum(group[k] for k in gate.CLASSES)
            if not any(v['unequal'] for v in rows):
                missing.append(dict(fold=fold,grid=grid))
    assert result['missing']==missing and result['eligible']==(not missing)
