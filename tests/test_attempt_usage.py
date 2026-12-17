"""Reconcile actual study attempts with the local timing stream."""
import json
import os
import shutil
import sqlite3
from cProfile import Profile

import pytest

from nomad_harness import attempt_usage, desk
from nomad_harness.trial_control import PRIVATE


@pytest.fixture(scope='module')
def incumbent_snapshot():
    """The committed reference whose attempt reported a Windows publication failure."""
    root = PRIVATE/'five-split-depth'
    path = root/'ledger.sqlite'
    if not path.is_file():
        pytest.skip('The five-region shared readout ledger is unavailable')
    db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
    try:
        db.execute('BEGIN')
        row = db.execute("""SELECT key,attempt FROM jobs WHERE phase='reference'
                          AND fold='T01' AND method='incumbent' AND state='committed'""").fetchone()
        if not row:
            pytest.skip('The T01 reference is not committed locally')
        sample = attempt_usage.location(root, *row)
        if not sample.is_file():
            pytest.skip('The original reference timing snapshot is unavailable')
        identity, = db.execute('SELECT manifest_hash FROM study').fetchone()
        events = [json.loads(v) for v, in db.execute("SELECT detail FROM events WHERE kind='cost'")]
        final, = [e for e in events if (e['job'], e['attempt']) == row]
        coverage = desk._timings(db, root, identity)['cost_coverage']
        assert coverage['final'] == len(events)
        print('T01 incumbent final cost', final, 'trial coverage', coverage)
        return sample, final, identity
    finally:
        db.close()


def test_incumbent_cost_was_finalized_after_sample_warning(incumbent_snapshot):
    sample, final, identity = incumbent_snapshot
    observation = json.loads(sample.read_text(encoding='utf-8'))
    assert observation['identity'] == identity
    assert all(observation[k] == final[k] for k in ('job', 'attempt'))
    assert 0 <= observation['elapsed'] <= final['elapsed']
    assert 0 <= observation['cpu'] <= final['cpu']


@pytest.mark.skipif(os.name != 'nt', reason='Windows sharing semantics')
def test_desk_can_hold_a_snapshot_during_atomic_replacement(tmp_path, incumbent_snapshot):
    from nomad_harness.win_usage import PublishingUsagePath
    source, final, _ = incumbent_snapshot
    key = final['job'], final['attempt']
    target = attempt_usage.location(PublishingUsagePath(tmp_path), *key)
    target.parent.mkdir()
    staged = target.with_suffix('.pending')
    # Keep the source immutable. Two files with the same real contents have
    # distinct file identities, so a failed or skipped replacement cannot pass.
    shutil.copyfile(source, staged)
    staged.replace(target)
    assert target.is_file() and not staged.exists()
    shutil.copyfile(source, staged)
    new = staged.stat()
    view = attempt_usage.location(desk._timing_root(tmp_path), *key)
    with view.open(encoding='utf-8') as reader:
        old = os.fstat(reader.fileno())
        staged.replace(target)
        assert os.path.samestat(new, target.stat()) and not os.path.samestat(old, new)
        assert reader.read() == view.read_text(encoding='utf-8') == source.read_text(encoding='utf-8')
    with pytest.raises(FileNotFoundError) as missing:
        view.with_suffix('.pending').read_text(encoding='utf-8')
    assert missing.value.filename == str(staged)


def test_scheduler_reads_only_command_lifecycle():
    """A sampled timing file cannot decide whether there is room for more work."""
    from nomad_harness.cycle_runner import active_trials
    with Profile() as profile:
        active = active_trials()
    called = {v.code for v in profile.getstats()}
    assert desk.command_history.__code__ in called
    assert desk.trial_status.__code__ not in called
    assert attempt_usage.totals.__code__ not in called
    assert active <= {row['trial_id'] for row in desk.command_history(progress=False)
                      if 'trial_id' in row}
    with Profile() as display:
        desk.command_history()
    assert attempt_usage.totals.__code__ not in {v.code for v in display.getstats()}


def test_observed_attempts_and_missing_timing_are_disjoint():
    inspected = 0
    for p in PRIVATE.glob('*/ledger.sqlite'):
        db = sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)
        try:
            db.execute('BEGIN')
            study = db.execute('SELECT manifest_hash FROM study').fetchone()
            if not study:
                continue
            t = desk._timings(db,p.parent,study[0])
            counts = t['cost_coverage']
            events = [json.loads(r[0]) for r in db.execute("SELECT detail FROM events WHERE kind='cost'")]
            isolated = [json.loads(r[0]) for r in db.execute("SELECT detail FROM events WHERE kind='isolated_cpu'")]
            assert counts['final']==len(events)
            assert t['cpu_seconds']==sum(e['cpu'] for e in events)+sum(e['cpu'] for e in isolated)+counts['sampled_cpu_seconds']
            assert t['elapsed_seconds']==sum(e['elapsed'] for e in events)+counts['sampled_elapsed_seconds']
            total,busy = db.execute("SELECT sum(attempt),sum(state='leased') FROM jobs").fetchone()
            if total:
                assert total==counts['final']+counts['partial']+counts['missing']+busy
            for (raw,) in db.execute("SELECT detail FROM events WHERE kind='job_failure'"):
                failure = json.loads(raw)
                if failure['reason']=='lease expired':
                    assert counts['partial']+counts['missing']>=1
            inspected += 1
        finally:
            db.close()
    if not inspected:
        pytest.skip('Local trial ledgers unavailable')


def test_closed_trials_never_charge_a_heartbeat_twice():
    found = 0
    for r in desk.trial_status():
        if r['status']!='complete' or r['cost_coverage']['partial']:
            continue
        c = r['cost_coverage']
        assert c['sampled_cpu_seconds']==c['sampled_elapsed_seconds']==0
        assert c['final']+c['missing']==sum(s['attempts'] for s in r['stages'])
        found += 1
    if not found:
        pytest.skip('No completed comparison in the workspace')
