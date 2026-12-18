"""Check the actual calibration and its protected resource projection."""
from contextlib import closing
import json
import sqlite3

import pytest

from nomad_harness import study_meter as meter, study_policy as policy
from nomad_harness.data import ROOT
from nomad_harness.ledger import Ledger
from nomad_harness.study_queue import Queue


ARCHIVES = sorted((ROOT/'artifacts/reports/measurement').glob('*.json'))


def test_real_envelopes_preserve_both_repeat_and_confirmation_costs():
    assert ARCHIVES
    for path in ARCHIVES:
        report = json.loads(path.read_text(encoding='utf-8'))
        assert report['identity'] == path.stem
        projection = meter.forecast(report)
        assert all(r['cost']['cpu_seconds']>0 and r['cost']['wall_seconds']>0 for r in report['samples'])
        assert all('fields' not in r and 'threshold' not in r for r in report['samples'])
        assert projection['phases']['confirmation']['cpu_seconds'] > projection['phases']['outer']['cpu_seconds']
        config = json.loads((ROOT/'config/study.json').read_text(encoding='utf-8'))
        budget = policy.allocate(config,projection['phases'])
        assert budget['total']['fits'] == sum(budget['fixed_fits'].values()) == 145
        cap = budget['total']['storage_bytes']-1
        short = policy.allocate(dict(config,max_storage_gb=cap/10**9),projection['phases'])
        assert short['shortfall']['storage_bytes'] == pytest.approx(1)
        with pytest.raises(ValueError,match='Modified'):
            meter.forecast(dict(report,samples=report['samples'][1:]))


def test_live_timing_records_bind_the_complete_launch_list():
    paths = sorted(meter.HOME.glob('*/timing.json'))
    if not paths:
        pytest.skip('The local protected role measurement is unavailable')
    for path in paths:
        record = json.loads(path.read_text(encoding='utf-8'))
        file = path.parent/'ledger.sqlite'
        with closing(sqlite3.connect(file.as_uri()+'?mode=ro',uri=True)) as db:
            manifest, state = db.execute('SELECT manifest,state FROM study').fetchone()
        config = json.loads(manifest)
        assert state == 'complete'
        with closing(Ledger(file)) as ledger:
            queue = Queue(ledger,config)
            assert not queue.current() and queue.audit()
            assert meter.receipts(queue) == record['samples']
        plan = meter.project(config)
        assert plan['measurement'] == record['receipt']
        jobs = [job for scope in plan['jobs'].values() for phase in scope.values() for job in phase]
        assert len(set(jobs)) == len(jobs) == 100
        for key in jobs:
            phase, search, fold, method, draw = key.split('/')
            assert (phase=='inner') == (search!=fold)
            assert method in meter.BASES and draw=='0'
