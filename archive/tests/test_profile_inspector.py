"""Check the displayed native profiles against the acquired pixels and published scores."""
import json

import numpy as np
import pytest

from interplane.paths import locations
from interplane.profile_inspector import profile
from nomad_harness.data import ROOT
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


NAME = 'native-flank-boundaries'
LOCAL = (PRIVATE/NAME/'ledger.sqlite').is_file() and (locations()['microscopy']/'workspace.sqlite').is_file()


def test_public_profile_requires_local_measurements():
    if LOCAL:
        pytest.skip('Released acquisition receipts available locally')
    rows = read(PUBLIC/NAME/'results.json')['results']['outcomes']
    field = next(iter(rows))
    with pytest.raises(PermissionError):
        profile(ROOT, NAME, field, next(iter(rows[field]['sites'])))


@pytest.mark.skipif(not LOCAL, reason='Requires the original released acquisition receipts')
def test_profile_displays_only_estimates_supported_at_that_station():
    results = read(PUBLIC/NAME/'results.json')['results']
    outcomes = results['outcomes']
    first, second, *_ = outcomes
    with pytest.raises(ValueError, match='Unknown acquisition'):
        profile(ROOT, NAME, first, next(iter(outcomes[second]['sites'])))
    seen = set()
    for field, row in outcomes.items():
        for site, observed in row['sites'].items():
            record = profile(ROOT, NAME, field, site)
            assert json.loads(json.dumps(record,allow_nan=False)) == record
            assert record['observation'] == observed
            assert record['prediction'] == results['predictions'][field]['sites'][site]
            assert record['seal'] == results['seal']
            left, top = record['crop_origin']
            x,y = record['origin']
            assert record['pixels'][y-top] == record['levels']
            assert record['x_nm'][x-left] == 0
            assert np.allclose(np.diff(record['x_nm']),record['pitch_nm'][0])
            assert len(record['flanks']) == 2
            for flank in record['flanks']:
                assert flank['row'] != y
                assert flank['levels'] == record['pixels'][flank['row']-top]
            region = np.abs(record['x_nm'])<=200
            for arm, values in observed['arms'].items():
                seen.add(values['available'])
                if not values['available']:
                    assert values['reason'] and arm not in record['curves']
                    continue
                error = np.abs(np.subtract(record['levels'],record['curves'][arm]))
                assert np.mean(error[region]) == values['mae']
                for change in values.get('transitions') or []:
                    a,b = (record['levels'][col-left] for col in change['columns'])
                    assert change['levels'] == [a,b]
                    assert change['delta'] == b-a
    assert seen == {False,True}
