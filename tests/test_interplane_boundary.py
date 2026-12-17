"""Verify the published flank control before registration and replay only a real release."""
from fractions import Fraction
import hashlib
import json
from math import ceil
from pathlib import Path

import numpy as np
import pytest

from interplane import boundary
from interplane.paths import locations


@pytest.fixture(scope='module')
def evidence():
    root = locations()['microscopy']
    if not (root/'workspace.sqlite').is_file():
        pytest.skip('Requires the original INTERPLANE workspace')
    release = json.loads(boundary.RELEASE.read_bytes())
    missing = [name for name in release['packets']
               if not (root/'arrays'/release['plan']['input_arrays'][name]/'0.npy').is_file()]
    if missing:
        pytest.skip('Missing the original native arrays for '+', '.join(missing))
    return root, release, boundary.inventory(root)


def test_binding_and_strict_flank_reads(evidence):
    root, release, inventory = evidence
    assert json.loads(json.dumps(inventory, allow_nan=False)) == inventory
    assert inventory['study'] == release['study'] and inventory['lock'] == release['lock']
    assert inventory['gradient']['operator_sha256'] == release['plan']['code']['interplane_inputs']
    assert inventory['count'] == release['replayed']
    assert set(inventory['fields']) == set(release['packets'])
    expected = {s['id']:s for s in release['outcomes']['cases']}
    seen = set()
    for name, field in inventory['fields'].items():
        assert field['array'] == release['plan']['input_arrays'][name]
        assert field['locked'] == release['packets'][name]['locked']
        assert field['packet'] == release['packets'][name]['packet']
        with boundary._reader(root, field) as read:
            for key, site in field['sites'].items():
                seen.add(key)
                assert expected[key]['field'] == name
                assert expected[key]['group'] == field['group']
                assert expected[key]['origin'] == site['origin']
                a, b = site['flanks']
                y = site['origin'][1]
                assert a['row'] < y < b['row'] and y in field['withheld']
                for flank in (a, b):
                    assert flank['row'] not in field['withheld']
                    assert flank['offset_nm'] == (flank['row']-y)*field['pitch_nm'][1]
                    assert 50 <= abs(flank['nominal_nm']) <= release['plan']['extent']
                    line = read(site, flank)
                    assert line.dtype == np.uint8 and line.size == 2*site['radius']+1
                    assert hashlib.sha256(line).hexdigest() == flank['sha256']
            # A real line from another window of this field cannot enter this site.
            first, second, *_ = field['sites'].values()
            with pytest.raises(ValueError, match='Unauthorized native row'):
                read(first, second['flanks'][0])
    assert seen == set(expected)


def test_current_edge_matches_recorded_flanks(evidence):
    """Direct numerical equivalence on these lines, including original abstentions."""
    pytest.importorskip('skimage', reason='The direct comparison uses the microscopy environment')
    pytest.importorskip('PIL')
    from microscopy import interplane_inputs

    root, _, inventory = evidence
    source = hashlib.sha256(Path(interplane_inputs.__file__).read_bytes()).hexdigest()
    print('Recorded operator', inventory['gradient']['operator_sha256'], 'current source', source)
    checked = 0
    for field in inventory['fields'].values():
        with boundary._reader(root, field) as read:
            for site in field['sites'].values():
                for flank in site['flanks']:
                    line = read(site, flank)
                    pair = interplane_inputs.edge(line, field['pitch_nm'][0], centre=0, prior=None)
                    assert pair == flank['gradient'], (site['id'], flank['row'])
                    checked += 1
    assert checked == 2*inventory['count']


def _independent_readouts(root, spec, predictions):
    """Check the integer search's affine readout and bracket convention independently."""
    with boundary._reader(root, spec) as read:
        for key, site in spec['sites'].items():
            prediction = predictions['sites'][key]
            x = np.arange(-site['radius'], site['radius']+1)*spec['pitch_nm'][0]
            for flank, data in zip(site['flanks'], prediction['flanks'], strict=True):
                line = read(site, flank)
                for model in data['arms'].values():
                    if not model['available']:
                        continue
                    columns = [np.ones_like(x),x]
                    if model['edges_nm'] is not None:
                        left, right = model['edges_nm']
                        columns.append(-((x >= left) & (x < right)).astype(float))
                    fit, _, rank, _ = np.linalg.lstsq(np.column_stack(columns), line, rcond=None)
                    assert rank == len(columns)
                    np.testing.assert_allclose(fit, [model[k] for k in ('a','b','d')][:rank], atol=1e-10)
            upper, lower = prediction['flanks']
            weight = Fraction(site['origin'][1]-upper['row'], lower['row']-upper['row'])
            for arm in boundary.BANDS:
                model = prediction['arms'][arm]
                if model['available']:
                    pairs = zip(upper['arms'][arm]['half_pixels'], lower['arms'][arm]['half_pixels'], strict=True)
                    assert model['first_at_or_after_px'] == [ceil(((1-weight)*u+weight*v)/2) for u,v in pairs]


def test_sealed_boundary_replay(evidence):
    path = boundary.RELEASE.parent/'experiments'/'native-flank-boundaries'/'results.json'
    if not path.is_file():
        pytest.skip('Numerical comparison requires the released native boundary experiment')
    root, _, inventory = evidence
    result = json.loads(path.read_bytes())['results']
    predictions = {f:boundary.predict(root, inventory, f) for f in inventory['fields']}
    assert predictions == result['predictions']
    for field, spec in inventory['fields'].items():
        _independent_readouts(root, spec, predictions[field])
    outcomes = {f:boundary.evaluate(root, inventory, f, predictions[f]) for f in inventory['fields']}
    assert outcomes == result['outcomes']
    summary = boundary.summarize(inventory, predictions, outcomes)
    assert summary == {k:result[k] for k in summary}
    assert summary['total'] == inventory['count']
    assert len(summary['asymmetry']) == inventory['count']
    assert summary['common'] == sum(r['common'] for r in summary['fields'].values())
    for arm in boundary.BANDS:
        coverage = summary['coverage'][arm]
        assert coverage['available']+coverage['abstained'] == inventory['count']
        assert sum(coverage['reasons'].values()) == coverage['abstained']
    # Genuine proofs from two different fields cannot be interchanged.
    first, second, *_ = predictions
    with pytest.raises(ValueError, match='mismatched'):
        boundary.evaluate(root, inventory, first, predictions[second])
    assert (summary['prediction_met'] is None) == bool(summary['unresolved'])
    if not summary['unresolved']:
        assert summary['prediction_met'] == (not summary['failures'])
