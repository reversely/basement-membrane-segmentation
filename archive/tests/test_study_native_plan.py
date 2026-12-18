"""Replay the genuine T01-excluded benchmark and its isolated operator receipts."""
import json

import pytest

from nomad_harness import operator_build, study_build, study_evidence, study_native_plan as planner
from nomad_harness import study_policy, study_queue
from nomad_harness.research import ResearchStore, digest
from nomad_harness.study_roles import Split, verify
from nomad_harness.trial_control import read
from test_study_evidence import LOCAL, SEARCH, inputs
from test_study_policy import archive


def test_brightness_consumes_only_recurrent_evidence_and_reuses_existing_parent(inputs, archive):
    native = inputs['native']
    diagnostics = study_evidence.diagnose(SEARCH, **inputs)
    result = planner.proposals(SEARCH, diagnostics, native=native)
    verify(json.loads(json.dumps(result, allow_nan=False)))
    brief, = result['briefs']
    plan = result['plans'][brief['id']]
    assert brief['family'] == 'B' and brief['parent'] == 'W'
    assert brief['support'] == diagnostics['native']['training'][0]['support']
    assert brief['support'][0]['regions'] == ['T32', 'T40']
    assert {r['finding']['stage']: r['finding']['regions'] for r in result['excluded']
            if r['reason'] == 'probes' and r['finding']['parent'] == 'W'} == {
                'frozen_half_contrast': ['T28'], 'frozen_route_and_corridor': ['T32']}
    assert plan['required_probe'] == 'frozen_half_contrast'
    assert plan['matched_control'] == 'B-global'
    assert plan['parent_receipts'] == brief['arms']['W']['receipts'] == {
        g: native[key]['receipt_digest'] for g, key in plan['control_jobs']['W'].items()}
    specs = planner.jobs(plan)
    assert len(specs) == plan['fits'] == 8
    assert {study_queue.identity(Split(**s['split']), s['method']) for s in specs} == {
        f'adaptive/{SEARCH}/{g}/{m}/0' for g in plan['folds'] for m in ('B-local', 'B-global')}
    for spec in specs:
        arm, fold = spec['method'], spec['split']['fold']
        assert spec['revision'] is None and planner.candidate(plan, arm, fold, None) is None
        assert digest({k: spec[k] for k in ('method', 'procedure', 'build')}) == plan['operations'][arm]
    scheduled = study_policy.schedule(SEARCH, archive['allocation'], result['briefs'])
    assert scheduled['actions'][brief['id']]['state'] == 'missing_probe_bound'
    assert scheduled['reservation'] is None
    # The archived high-water resource envelope is a limit, never a measured timing of a new build.
    probes = {op: archive['protected']['inner'] for op in plan['operations'].values()}
    bounded = planner.proposals(SEARCH, diagnostics, native=native, probes=probes)
    authorized = study_policy.schedule(SEARCH, archive['allocation'], bounded['briefs'])['reservation']
    assert authorized['action'] == plan['id'] and authorized['kind'] == 'timing'
    assert authorized['brief'] == bounded['plans'][plan['id']]['brief']
    assert authorized['cost']['fits'] == 0
    timing, = authorized['tasks'].values()
    assert timing['operation'] in probes and timing['units'] == 1
    assert timing['field'] in archive['probe']['outputs'][timing['fold']]
    assert result == planner.proposals(SEARCH, diagnostics, native=dict(reversed(native.items())))
    pending = planner.proposals(SEARCH, diagnostics, native=native, backend='codex')
    assert pending['plans'] == {} and not pending['briefs']
    task = pending['tasks'][brief['id']]
    assert any(p.get('task') == task['receipt'] for p in pending['pending'])
    binding = read(LOCAL/'verification'/SEARCH/'scope.json')
    private, request = planner.assignment(task, binding['scope'], binding['splits'])
    assert digest(request) == binding['hypothesis']
    assert set(private['evidence']['rank_loss']) == set(binding['evidence']['rank_loss'])
    for alias, rows in private['evidence']['rank_loss'].items():
        assert [r['fraction'] for r in rows] == [binding['evidence']['rank_loss'][alias]]
    with pytest.raises(ValueError, match='implementation task'):
        planner.accepted_source(task, None, binding)
    with pytest.raises(ValueError, match='benchmark receipts'):
        planner.proposals(SEARCH, diagnostics, native={k: v for k, v in native.items()
                                                      if k not in plan['control_jobs']['W'].values()})
    with pytest.raises(ValueError, match='unsupported candidate or removal'):
        planner.proposals(SEARCH, diagnostics, native=native, removals={brief['id']: diagnostics})


def test_verified_historical_grants_are_exact_but_cannot_authorize_another_task():
    path = LOCAL/'research.sqlite'
    if not path.is_file():
        pytest.skip('Requires the original inner01 accepted feature revision')
    binding = read(LOCAL/'verification'/SEARCH/'scope.json')
    brief = operator_build.physical_brief(sorted(binding['splits']), binding['scope'] + '-observation')
    store = ResearchStore(path)
    try:
        approved = planner._read_source(store, binding, brief)
        assert approved['backend'] == binding['backend']
        assert approved['hypothesis'] == binding['hypothesis']
        assert set(approved['grants']) == set(brief['arms'])
        for arm, grant in approved['grants'].items():
            assert set(grant['jobs']) == set(binding['splits'].values())
            for key in grant['jobs'].values():
                files = store.fit_source(key)
                assert study_build.identity(study_build.package(files)) == grant['build']
                assert digest(files) == grant['source']
                if arm == 'B-global':
                    assert files == brief['contract']['control']['files']
    finally:
        store.close()
