"""Public denominator checks. Component evidence is only available after release."""
import json
from math import isclose

import pytest

from interplane import evidence_design, route_dependence as audit
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest


def test_signed_panel_includes_empty_fields():
    source,counts = audit._public()
    reg,r = evidence_design.parent(audit.SOURCE)
    assert source['registration']==digest(reg)
    assert source['result']==digest(r)
    assert source['counts']==counts['receipt']==r['counts']['receipt']
    assert source['barrier']==reg['design']['barrier']
    assert set(counts['fields'])==set(MARKED)
    assert counts['fields']['T38']['original']['unequal']==0
    for fold in GROUPS:
        for grid in GRIDS:
            rows = [counts['fields'][f][grid] for f,m in MARKED.items() if m['group']==fold]
            assert sum(v['unequal'] for v in rows)==counts['groups'][fold][grid]['unequal']>0


def _check_weights(row):
    n = row['unequal']
    assert sum(row['sizes'])==n
    assert row['sizes']==sorted(row['sizes'],reverse=True)
    assert row['components']==len(row['sizes'])
    assert row['largest']==max(row['sizes'],default=0)
    if not n:
        assert row['effective'] is row['concentration'] is row['largest_share'] is None
        assert row['residual']==row['residual_components']==row['endpoints']==row['endpoint_pairs']==0
        return
    concentration = sum((v/n)**2 for v in row['sizes'])
    assert isclose(row['concentration'],concentration)
    assert isclose(row['effective'],1/concentration)
    assert row['largest_share']==row['largest']/n
    assert row['components']<=row['endpoint_pairs']<=n


def test_released_field_deletions_and_regional_support():
    trial = 'curved-route-dependence'
    if not (PUBLIC/trial/'results.json').is_file():
        pytest.skip('Awaiting published blinded dependence results')
    _,release = evidence_design.parent(trial)
    result = release['dependence']
    assert audit.validate(result)==result
    missing = []
    for fold in sorted(GROUPS):
        for grid in GRIDS:
            group = result['groups'][fold][grid]
            fields = [result['fields'][f][grid] for f,m in MARKED.items() if m['group']==fold]
            _check_weights(group)
            for row in fields:
                _check_weights(row)
                assert row['residual']==row['unequal']-row['largest']
            assert group['sizes']==sorted((n for v in fields for n in v['sizes']),reverse=True)
            assert group['residual']==sum(sum(v['sizes'][1:]) for v in fields)
            assert group['residual_fields']==sum(v['components']>1 for v in fields)
            assert group['residual_components']==sum(max(0,v['components']-1) for v in fields)
            if not group['residual']:
                missing.append(dict(fold=fold,grid=grid))
    assert result['missing']==missing
    assert result['eligible']==(not missing)
    public = audit.evidence(result)
    assert set(public)=={'fields','groups','eligible','missing'}
    assert public['missing']==missing and public['eligible']==result['eligible']
    json.dumps(public,allow_nan=False)
