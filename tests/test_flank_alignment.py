"""Only the previously released TEM geometry and original final order are inspected."""
import json

import pytest

from interplane import flank_alignment as alignment
from nomad_harness.data import MANIFEST
from nomad_harness.trial_control import PUBLIC, digest, read


@pytest.fixture(scope='module')
def source():
    folder = PUBLIC/'censored-tem-ranking'
    if not (folder/'results.json').is_file():
        pytest.skip('Requires the released ranking witnesses')
    reg, release = read(folder/'registration.json'), read(folder/'results.json')
    result = release['results']
    assert release['registration'] == digest(reg)
    assert release['result_digest'] == digest(result)
    assert result['seal'] == digest(result['predictions'])
    return reg['inputs'], result


def test_all_registered_strips_exclude_hidden_rows_and_span_the_native_target(source):
    inputs, result = source
    assert inputs.keys() == result['predictions'].keys() == MANIFEST['fields'].keys()
    for field, record in inputs.items():
        packet = result['predictions'][field]
        geo = alignment.geometry(record, packet)
        assert json.loads(json.dumps(geo, allow_nan=False)) == geo
        assert len(geo['sites']) == record['footprint']['eligible']
        hidden = set(record['footprint']['withheld'])
        for key,s in geo['sites'].items():
            support = s['upper'] + s['lower']
            assert len(set(support)) == 2*geo['rows_per_flank']
            assert not hidden.intersection(support)
            assert set(s['rows']) <= hidden
            assert s['columns'][1]-s['columns'][0]+1 == geo['length'] > 1
            if field in result['samples']:
                obs = result['samples'][field][key]
                for k in ('rows','origin','columns'):
                    assert s[k] == obs[k]


def test_released_final_ranking_keeps_coordinate_ties_and_review_budget(source):
    inputs, result = source
    for f,p in result['predictions'].items():
        final = p['rankings']['final']
        order = alignment._order(p['sites'], final['scores'], inputs[f]['footprint']['selected'])
        assert order == final
        assert order['selected'] == order['order'][:4]
        for tie in order['ties']:
            points = [tuple(map(int,k.split('-'))) for k in tie]
            assert points == sorted(points)


def test_reject_pairing_a_released_packet_with_another_field(source):
    inputs, result = source
    f, other, *_ = inputs
    with pytest.raises(ValueError, match='Changed candidate'):
        alignment.geometry(inputs[f],result['predictions'][other])

def test_failed_export_and_independent_readmission_share_the_same_scientific_inputs():
    from interplane import pre_reveal
    from nomad_harness.cycle_records import PROGRAMS
    from nomad_harness.trial_control import PRIVATE,source

    folder = PROGRAMS/'flank-alignment'/'alignment'
    stop = pre_reveal.replacement(folder)
    failure = stop['incident']
    assert failure['attempts']==1 and failure['reason']=="name 'pair' is not defined"
    assert not (PUBLIC/failure['trial']/'results.json').is_file()
    if (PRIVATE/failure['trial']/'ledger.sqlite').is_file():
        assert pre_reveal.incident(failure['trial'])==failure
    plan = read(PROGRAMS/stop['cycle']/'plan.json')
    corrected = read(PUBLIC/stop['trial']/'registration.json')
    original = read(PUBLIC/failure['trial']/'registration.json')
    pre_reveal.require_repair(plan,corrected)
    assert original['design']['assignment']!=corrected['design']['assignment']
    assert corrected['sources'][stop['source']]==source(alignment.__file__)
    assert corrected['inputs']==original['inputs']
    assert plan['limits']['dispatch_attempts']+failure['attempts']==read(folder.parent/'plan.json')['limits']['dispatch_attempts']


def test_completed_alignment_replays_every_profile_on_its_own_columns():
    from nomad_harness.cycle_records import PROGRAMS
    from nomad_harness.trial_control import PRIVATE
    from nomad_harness.matrix_trial import committed
    from interplane import alignment_trial
    from scipy.special import expit
    import numpy as np

    name = read(PROGRAMS/'flank-alignment'/'alignment'/'pre-reveal-stop.json')['trial']
    if not (PUBLIC/name/'results.json').is_file():
        pytest.skip('Requires the fully released positional comparison')
    reg,panel,prior = alignment_trial.setup(name)
    release = read(PUBLIC/name/'results.json')
    assert release['registration']==digest(reg)
    r = release['results']
    alignment_trial.validate(reg,r,panel,prior)
    for f,p in r['predictions'].items():
        assert set(p['profiles'])==set(p['geometry']['sites'])
        for profile in p['profiles'].values():
            assert set(profile)=={'upper','lower'}
            assert all(len(v)==p['geometry']['length'] for v in profile.values())
    source = reg['design']['source_trial']
    if not (PRIVATE/source/'ledger.sqlite').is_file():
        pytest.skip('Original acquired projections are local')
    bank = committed(source,{'predict'})
    for f,p in r['predictions'].items():
        job = bank['predict',p['fold'],f]
        assert alignment_trial.predict(reg['inputs'][f],panel['inputs'][f],job)==p
        logits = np.load(job[0]/'final.npy',mmap_mode='r',allow_pickle=False)
        for key,strip in p['geometry']['sites'].items():
            a,b = strip['columns']
            for side in ('upper','lower'):
                raw = logits[strip[side],a:b+1].astype(np.float64)
                np.testing.assert_array_equal(expit(raw).mean(axis=0),p['profiles'][key][side])
