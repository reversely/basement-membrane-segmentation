"""Published evidence only, with no trial registration or training."""
import pytest

from interplane import route_design as design, route_trial as trial
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read


def test_verified_trigger_and_native_map_bindings():
    follow = PROGRAMS/'late-correction'/'interruptions'/'followup'
    trigger = design.trigger(digest(read(follow/'review.json')))
    assert trigger['eligible']
    assert trigger['inputs']==digest(read(follow/'inputs.json'))
    assert all(v==0 for rows in trigger['omission_delta_nm'].values() for v in rows.values())
    inputs,prior = trial.bindings(trigger)
    assert set(inputs)==set(MARKED)
    for f,rows in inputs.items():
        assert set(rows)==set(GRIDS)
        for grid,row in rows.items():
            assert row['fold']==MARKED[f]['group']
            assert row['threshold']==prior['fields'][f]['thresholds'][grid+'-late']
    with pytest.raises(ValueError):
        design.trigger(trigger['inputs'])


def test_released_opportunity_recomputes():
    path = PUBLIC/'curved-route-opportunity'/'results.json'
    if not path.is_file():
        pytest.skip('Census has no released measurements yet')
    reg = read(path.parent/'registration.json')
    release = read(path)
    r = release['results']
    assert release['registration']==digest(reg) and release['result_digest']==digest(r)
    assert trial.validate(r)==r['summary']
    assert trial.evidence(r)['eligible']==r['prediction_met']
