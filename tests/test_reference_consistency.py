"""Feasibility from two signed releases and, when present, the exact sealed match records."""
from fractions import Fraction
from math import ceil, floor

import pytest

from interplane import reference_consistency
from nomad_harness import objective_design
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PRIVATE, digest


@pytest.fixture(scope='module')
def public():
    return reference_consistency.audit()


def test_signed_band_exceeds_capacity_even_with_favorable_rounding(public):
    result = public
    assert result['receipt'] == digest({k:v for k,v in result.items() if k != 'receipt'})
    assert result['decision'] == 'infeasible' and not result['executable']
    assert result['controls']['permutations'] == 100 and result['controls']['executed'] == 0
    assert result['missing_decisions'] and not result['missing_inputs']
    assert result['local_traces'] is None
    area = result['area']
    reg,late = objective_design.released('five-split-depth')
    assert area['impossible'] and area['all_routes_evaluable']
    assert area['region_order'] == list(GROUPS)
    assert area['field_order'] == [f for g in GROUPS for f in reg['inputs'][g]['test']]
    for group in GROUPS:
        members = reg['inputs'][group]['test']
        assert area['regions'][group]['fields'] == members
        for fields,row in [(members,area['regions'][group]), *[([f],area['fields'][f]) for f in members]]:
            metrics = [late['fields'][f]['metrics']['overlap-late']['whole'] for f in fields]
            n = sum(r['pixels'] for r in metrics)
            deployed = sum(r['predicted'] for r in metrics)
            assert n == row['pixels'] and row['routes'] == sum(r['routes'] for r in metrics)
            assert row['band']['floor'] == n//20 and row['band']['ceil'] == -(-n//20)
            for arm,exact in (('deployed',Fraction(deployed)),('fixed',Fraction(n,50))):
                v = row[arm]
                for key,value in (('selected',exact),('unselected',n-exact)):
                    b = v[key]
                    assert Fraction(b['numerator'],b['denominator']) == value
                    assert (b['floor'],b['ceil']) == (floor(value),ceil(value))
                assert not v['feasible']
                assert v['minimum_shortfall'] == n//20-ceil(exact) > 0
                assert n-exact > Fraction(n,20)
    for row in area['regions'].values():
        assert all(row[k]['sum_field_shortfalls'] > 0 for k in ('deployed','fixed'))


def test_exclusions_geometry_and_distinct_control(public):
    reg,r = objective_design.released('five-local-references')
    assert public['source']['outcome'] == digest(r)
    geometry = public['geometry']
    assert geometry['source_core_px'] == 2*geometry['view_stride_px'] == 16*geometry['token_step_px']
    assert geometry['aligned_view_origins'] and geometry['token_side'] == 18
    for f,row in public['queries'].items():
        sources = reg['inputs'][MARKED[f]['group']]['train']
        assert len(sources) == row['source_fields']
        assert row['source_regions'] == len(GROUPS)-1
        assert row['minimum_terms_per_pixel'] == 8*len(sources)
        assert row['support_samples'] > row['prototypes']
        assert row['same_pitch_sources'] == len(r['queries'][f]['matched_pitch'])
    assert {f for f,q in public['queries'].items() if not q['same_pitch_sources']} == {'T05'}
    with pytest.raises(ValueError,match='reference comparison'):
        reference_consistency.audit('five-split-depth')


def test_all_archived_winner_slots_and_area_bounds(public):
    if not all((PRIVATE/name/'ledger.sqlite').is_file() for name in
               ('five-local-references','five-split-depth')):
        pytest.skip('Requires the two complete local prediction ledgers')
    measured = reference_consistency.audit(local=True)
    assert measured['decision'] == public['decision'] and measured['area'] == public['area']
    assert measured['available']['local_verified'] and not measured['missing_inputs']
    geom = measured['geometry']
    for f in MARKED:
        q, trace = measured['queries'][f], measured['local_traces'][f]
        assert trace['views'] == geom['views']
        assert trace['similarity_slots'] == trace['views']*geom['token_side']**2*2*q['source_fields']
        assert trace['winner_entries'] >= trace['similarity_slots']+trace['tied_slots']
        assert trace['entries_with_multiple_support_pixels'] > 0
        assert trace['fixed_strictly_above'] < measured['area']['fields'][f]['band']['floor']
