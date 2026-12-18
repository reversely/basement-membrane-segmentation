"""One genuine private search, original development heads and recorded S transformations."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import (metrics, model_state, pitch_control, study_evidence, study_policy,
                           study_products, study_sampling_plan as planner)
from nomad_harness.data import study_field
from nomad_harness.study_roles import verify
from nomad_harness.trial_control import read
from test_study_evidence import ARCHIVE, LOCAL, SEARCH, inputs
from test_study_policy import archive


def test_private_frozen_control_requests_and_charged_fields(inputs, archive):
    native = inputs['native']
    diagnostics = study_evidence.diagnose(SEARCH, **inputs)
    result = planner.proposals(SEARCH, diagnostics, native=native)
    verify(json.loads(json.dumps(result, allow_nan=False)))
    brief, = result['briefs']
    plan = result['plans'][brief['id']]
    assert brief['mandatory'] and brief['family'] == 'S' and plan['fits'] == 0
    assert plan['questions'] == {'W+E vs E': ['W+E', 'E']}
    screen = result['screen']['W+E vs E']
    assert screen['signs']['result'] == 'mixed'
    assert screen['by_pitch']['3.377']['signs']['support'] == ['T24', 'T40']
    assert screen['by_pitch']['5.51']['signs']['contradiction'] == ['T32']
    assert plan['fields'] == {'T24': ['T26'], 'T28': [], 'T32': [], 'T40': ['T44', 'T46']}
    requests = planner.requests(plan)
    assert {g: sorted(v) for g, v in requests.items()} == plan['fields']
    pending, existing = study_policy._jobs(brief)
    assert len(existing) == 8
    assert len(pending) == 12 and sum(v['units'] for v in pending.values()) == 18
    for task in pending.values():
        arm, g = task['arm'], task['fold']
        method, mode = arm.split('@')
        assert task['fields'] == plan['fields'][g]
        for f in task['fields']:
            request = requests[g][f][method][mode]
            verify(request)
            record = native[request['job']]
            assert request['operation'] == task['operation']
            assert request['field'] == f and request['probe'] == mode
            assert request['threshold'] == record['threshold']
            assert request['head'] == record['fitted_state_hash']
            assert request['control_receipt'] == existing[method + '/' + g] == record['receipt_digest']
    with pytest.raises(ValueError, match='qualifying'):
        planner.jobs(plan)
    with pytest.raises(ValueError, match='signed inner fit'):
        planner.inference(plan, 'W+E@identity', 'T24', 'T26', None)
    with pytest.raises(ValueError, match='Unregistered'):
        planner.inference(plan, 'E@coarse', 'T28', 'T28', None)
    with pytest.raises(ValueError, match='partition'):
        planner.assess(None, None, plan, products={}, predictions={})
    scheduled = study_policy.schedule(SEARCH, archive['allocation'], result['briefs'])
    assert scheduled['actions'][plan['id']]['state'] == 'missing_probe_bound'
    bounds = {op: archive['protected']['inner'] for op in plan['operations'].values()}
    bounded = planner.proposals(SEARCH, diagnostics, native=native, probes=bounds)
    reservation = study_policy.schedule(SEARCH, archive['allocation'], bounded['briefs'])['reservation']
    assert reservation['kind'] == 'timing' and reservation['cost']['fits'] == 0
    task, = reservation['tasks'].values()
    assert task['field'] in plan['fields'][task['fold']] and task['units'] == 1
    assert result == planner.proposals(SEARCH, diagnostics, native=dict(reversed(native.items())))


def test_real_frozen_heads_and_original_token_volumes_reproduce_the_sampling_decision():
    if not (LOCAL/'sampling/cache').exists():
        pytest.skip('Requires the original inner01 frozen token volumes and development heads')
    config = read(LOCAL/'config.json')
    native = {k: v for k, v in read(ARCHIVE/'inner-receipts.json').items() if k.startswith('inner/'+SEARCH+'/')}
    probe = read(ARCHIVE/'sampling-evidence.json')[SEARCH+'.json']
    mechanism = read(ARCHIVE/'mechanisms-evidence.json')[SEARCH+'.json']
    conditions = planner._conditions(probe, mechanism, native)
    pair, = probe['questions']
    outcome = conditions[pair]
    assert not outcome['eligible_for_refit'] and not outcome['triggered']
    assert outcome['counts'] == {'T24': 1, 'T28': 0, 'T32': 0, 'T40': 2}
    assert outcome['changes']['coarse_change']['signs']['support'] == ['T24', 'T40']
    assert outcome['changes']['round_trip_change']['signs']['result'] == 'mixed'
    assert outcome['grid_loss']['signs']['contradiction'] == ['T24', 'T40']
    assert outcome['grid_loss']['signs']['unavailable'] == ['T28', 'T32']
    for g, fields in probe['fields'].items():
        for field, observations in fields.items():
            image, truth, pitch = study_field(field, Path(config['data_root']))
            grids = planner._grids(image, pitch)
            for mode, grid in grids.items():
                # The audit originally stored resampled features in its own content-addressed cache.
                cache = config['encoder_cache'] if mode == 'identity' else LOCAL/'sampling/cache'
                source = planner._source(dict(config, encoder_cache=cache), pitch, grid, True)
                assert source['grids'][0]['tokens'] == observations[mode]['tokens']
                if mode == 'coarse':
                    assert source['working_shape'] == observations['coarse_shape']
                    assert source['working_pitch_nm'] == observations['realized_pitch_nm']
                for method in probe['questions'][pair]:
                    key = f'inner/{SEARCH}/{g}/{method}/0'
                    head = study_products.verify_archive(LOCAL, probe['heads'][key])
                    fitted = model_state.load_fitted(head, 'study')
                    view = pitch_control.grid(grid[0], pitch, method, 'fixed' if mode == 'coarse' else 'native',
                                              cache=cache, identity=config['encoder_identity'])
                    score = pitch_control.scores(view, fitted)
                    measured = metrics.binary_metrics(score >= native[key]['threshold'], truth)
                    assert measured == observations[mode][method]
                    if mode == 'identity':
                        original = mechanism['fields'][g][field][method]
                        with np.load(study_products.verify_archive(LOCAL, original['score_hash']),
                                     allow_pickle=False) as maps:
                            assert maps[field].tobytes() == score.tobytes()
