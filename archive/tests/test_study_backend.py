"""No model calls. Inspect the installed CLI and replay genuine accepted operator material."""
from contextlib import closing
import os
import shutil

import pytest

from nomad_harness import native_triggers, operator_build, study_build, study_native_plan, study_roles
from nomad_harness import study_backend as backend
from nomad_harness.research import ResearchStore
from nomad_harness.trial_control import read
from test_study_evidence import LOCAL, SEARCH
from test_study_policy import read as archived


@pytest.mark.skipif(os.name != 'nt' or not shutil.which('codex'), reason='Requires the native Windows CLI')
def test_offline_cli_contract():
    events = []
    with backend._workspace() as workspace:
        version = backend._transport(workspace, ['--version'], '', lambda kind, data: events.append(kind),
                                     lambda cpu, home, output, done: None)
    metadata = backend._metadata()
    assert version.strip() == metadata['version'] and events == ['started']
    if metadata['tools']:
        with pytest.raises(RuntimeError, match='still declares model tools') as failure:
            backend._require_clean(metadata)
        assert all(name in str(failure.value) for name in metadata['tools'])
    elif metadata['enabled'] or metadata['missing']:
        with pytest.raises(RuntimeError, match='Unverified CLI'):
            backend._require_clean(metadata)
    else:
        backend._require_clean(metadata)


@pytest.mark.skipif(not (LOCAL/'verification'/SEARCH/'scope.json').is_file(), reason='Requires inner01 study')
def test_scoped_assignment_and_independent_numeric_validation(tmp_path):
    original = read(LOCAL/'verification'/SEARCH/'scope.json')
    config = read(LOCAL/'config.json')
    native = {k:v for k,v in archived('inner-receipts').items() if k.split('/')[1] == SEARCH}
    records = dict(mechanisms=archived('mechanisms-evidence')[SEARCH+'.json'],
                   losses=archived('losses-evidence')[SEARCH+'/results.json'],
                   controls=archived('controls-evidence')[SEARCH+'.json'])
    decision = native_triggers.diagnose(SEARCH, **records, native=native)
    trigger, = [job for job in decision['training'] if job['family'] == 'B' and job['parent'] == 'W']
    task = study_native_plan._task(decision, trigger, study_build.identity(study_build.package()))
    assert config['agent_backend'] == original['backend'] == 'builtin'
    assert backend.preflight(config) == []
    result = backend.turn(config, tmp_path, task, reservation=original['reservation'])
    study_roles.verify(result)
    assert result['state'] == 'accepted', result['reason']
    assert result['reported_tokens'] == result['usage']['agent_tokens'] == 0
    assert all(result['usage'][k] > 0 for k in ('wall_seconds', 'cpu_seconds', 'storage_bytes'))
    assert backend.turn(config, tmp_path, task, reservation=original['reservation']) == result
    with closing(ResearchStore(tmp_path/'implementation'/'research.sqlite')) as store:
        assert len(store.db.execute('SELECT * FROM submissions').fetchall()) == 1
        for method, grant in result['accepted']['grants'].items():
            assert sorted(grant['jobs']) == task['folds']
            for job in grant['jobs'].values():
                operator = {'B-local':'brightness_local','B-global':'brightness_global'}[method]
                assert store.fit_source(job) == operator_build.files(operator)
    # Register the historical provenance for source resolution only. Never submit these jobs.
    provenance = dict(sources=decision['sources'], implementation={k:v['implementation'] for k,v in records.items()})
    _, plan = study_native_plan._comparison(SEARCH, trigger, native, provenance, task['source'],
                                            result['accepted'], {}, None)
    for spec in study_native_plan.jobs(plan):
        operator = {'B-local':'brightness_local','B-global':'brightness_global'}[spec['method']]
        assert backend.for_spec(tmp_path, plan, spec) == operator_build.files(operator)
    with pytest.raises(ValueError, match='Unregistered study arm or fold'):
        backend.candidate(tmp_path, plan, trigger['arms'][0], SEARCH)
