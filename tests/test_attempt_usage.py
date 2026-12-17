"""Reconcile actual study attempts with the local timing stream."""
import json
import sqlite3

import pytest

from nomad_harness import attempt_usage, desk
from nomad_harness.trial_control import PRIVATE


def test_observed_attempts_and_missing_timing_are_disjoint():
    inspected = 0
    for p in PRIVATE.glob('*/ledger.sqlite'):
        db = sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)
        try:
            db.execute('BEGIN')
            study = db.execute('SELECT manifest_hash FROM study').fetchone()
            if not study:
                continue
            t = attempt_usage.totals(db,p.parent,study[0])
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
