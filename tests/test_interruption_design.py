"""The deferred request can advance only under its own signed, measured resolution."""
import pytest

from interplane import evidence_cycle, interruption_design as design, interruption_trial
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, source


ROOT = PUBLIC.parent/'cycles'/'late-correction'


def test_original_deferral_reproduces_and_only_the_signed_resolution_admits_the_trial():
    plan,branch,spec = design.specification(ROOT)
    assert evidence_cycle.definition(plan) is design
    q = design.question(ROOT)
    inventory = checked_result(q['inventory'],q['registration'])
    r = inventory['results']
    assert r['confirmed'] and not r['missing']
    assert q['assessment']==spec['resolution']['assessment']
    assert q['prior']['action']=='investigate' and q['prior']['source']=='verified'
    assert q['assignment']==r['routing']['assignment']
    assert q['protocol']==source(ROOT/'protocol.md')
    assert q['eligible'] and set(q['counts'])==set(GROUPS)
    for g,fold in q['counts'].items():
        for role in ('training','evaluation'):
            expected = {f for f,v in MARKED.items() if (v['group']==g)==(role=='evaluation')}
            fields = r['coverage'][g][role]
            assert set(fields)==expected
            for k in GRIDS:
                assert fold[role][k]==sum(fields[f][k]['distinct_bounded_spans'] for f in fields)>0
    if not (ROOT/branch/'assignment.json').is_file():
        with pytest.raises(FileNotFoundError):
            design.authorized(ROOT)
        return
    if read(ROOT/branch/'assignment.json')['review']['action']!='compare':
        with pytest.raises(PermissionError):
            design.authorized(ROOT)
        return
    d = design.authorized(ROOT)
    assert d['fits']==d['limits']['max_fits']==plan['limits']['additional_fits']==len(GROUPS)
    assert set(d['arms'])=={'late','directional','intensity'}
    assert d['registration']==q['registration'] and d['result']==inventory['result_digest']
    if (ROOT/branch/'registration.json').exists():
        signed = read(PUBLIC/d['proposal']/'registration.json')
        assert d==signed['design'] and digest(signed)==read(ROOT/branch/'registration.json')['registration']


def test_incomplete_original_panel_cannot_pass_the_directional_prediction_lock():
    registration = read(PUBLIC/'five-split-depth'/'registration.json')
    original = checked_result('five-split-depth',digest(registration))['results']
    for g in GROUPS:
        remaining = {f:r for f,r in original['fields'].items() if MARKED[f]['group']!=g}
        with pytest.raises(ValueError,match='Incomplete prediction barrier'):
            interruption_trial.require_seal(original['calibration'],remaining)


def test_training_barrier_contains_only_verified_original_products():
    plan,_,spec = design.specification(ROOT)
    previous,inventory,approval,_ = design.resolve(plan,spec)
    name = previous['design']['proposal']
    if not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires archived training profiles')
    from nomad_harness import matrix_trial
    archive = matrix_trial.committed(name,{'training'})
    assert approval['result']==inventory['result_digest']
    assert digest({g:r for (_,g,_),(_,r) in archive.items()})==inventory['results']['training_barrier']
    for (_,g,arm),(_,row) in archive.items():
        assert arm=='late'
        assert row['fields']==inventory['results']['coverage'][g]['training']
        assert set(row['fields'])==set(previous['inputs'][g]['train'])
