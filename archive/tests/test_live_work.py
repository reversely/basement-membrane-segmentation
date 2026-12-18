"""The dashboard's live strip must work independently of journal replay."""

import json

import pytest

from nomad_harness import dashboard, desk, trial_records


def test_live_revision_tracks_scientific_inputs_and_excludes_rendered_journal():
    docs = dashboard.PROJECT/'docs'
    progress = docs/'progress'
    files = {p for p,_,_ in dashboard.publication_version()}
    assert str(progress/'cycles'/'journal.md') not in files
    for path in (docs/'INTERPLANE.md',progress/'maps'/'context-selection.md',
                 progress/'microscopy-interplane.json',progress/'cycles'/'context-ranking'/'plan.json'):
        assert str(path) in files


def test_cold_work_reads_only_ledger_counts_and_active_commands(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail('Live work tried to replay results, read timings or inspect archived outcomes')

    monkeypatch.setattr(dashboard, '_verified_replacements', (None, {}))
    monkeypatch.setattr(dashboard, 'research', unexpected)
    monkeypatch.setattr(dashboard, 'live_trials', unexpected)
    monkeypatch.setattr(dashboard.adaptive_progress, 'snapshot', unexpected)
    monkeypatch.setattr(desk, '_timings', unexpected)
    data = dashboard.live_work()
    assert set(data) == {'revision', 'commands', 'trials', 'runs', 'trial_queue'}
    assert data['revision'] and json.dumps(data, allow_nan=False)
    for job in data['commands']:
        assert job['status'] in ('running', 'starting')
        assert {'arguments', 'output', 'prompt'}.isdisjoint(job)
    for run in data['runs']:
        assert {'reason', 'active', 'scores', 'receipt'}.isdisjoint(run)
        if run['adaptive_study']:
            assert set(run['adaptive_study']) == {'current'}
    for item in data['trial_queue']:
        source = dashboard.PROJECT/'docs/progress/experiments'/item['id']/'registration.json'
        assert item['registration'] == trial_records.digest(trial_records.read(source))
        assert item['id'] not in {row['id'] for row in data['trials']}
    ledgers = {t['id']:t for t in desk.trial_status(timings=False)}
    owners = {job.get('trial_id') for job in data['commands']}
    for trial in data['trials']:
        assert trial['registration'] == ledgers[trial['id']]['registration']
        assert trial['status'] != 'blocked'
        if trial.get('ledger_status') == 'blocked':
            assert trial['status'] == 'verifying'
        if trial['status'] == 'running':
            assert trial['id'] in owners
        assert {'scores', 'receipt', 'outcome', 'timings', 'effect'}.isdisjoint(trial)


def test_verified_replacements_follow_exact_local_registrations():
    failed = [t for t in desk.trial_status(timings=False) if t['status']=='blocked']
    if not failed:
        pytest.skip('Needs a stopped local trial')
    overview = dashboard.overview()
    data = dashboard.live_work()
    if overview['revision'] != data['revision']:
        pytest.skip('Publications changed during the comparison')
    resolved = {t['id']:t for t in data['trials']}
    replacements = {t['id']:t['superseded_by'] for t in overview['trials'] if t['status']=='superseded'}
    if not replacements:
        pytest.skip('Needs a stopped trial with a published successor')
    for original in failed:
        if original['id'] not in replacements:
            continue
        topic = overview['trial_topics'][original['id']]
        item = resolved[original['id']]
        assert item['registration'] == topic['registration'] == original['registration']
        assert item['ledger_status'] == 'blocked'
        assert item['status'] == 'superseded'
        assert item['superseded_by'] == topic['superseded_by'] == replacements[original['id']]
        assert topic['status'] == 'Superseded'
