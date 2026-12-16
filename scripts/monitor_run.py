"""Watch a local study until terminal, retaining bounded operational observations."""

import argparse
import json
import shutil
import sqlite3
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--id', required=True)
parser.add_argument('--interval', type=float, default=10)
args = parser.parse_args()
if not args.id.replace('-', '').replace('_', '').isalnum() or not 1 <= args.interval <= 60:
    parser.error('Use a simple study ID and an interval from 1 to 60 seconds')
root = Path(__file__).resolve().parents[1] / '.nomad' / args.id
if not (root / 'ledger.sqlite').is_file():
    parser.error('Study does not exist')
while True:
    with sqlite3.connect(f'file:{root / "ledger.sqlite"}?mode=ro', uri=True) as db:
        state, reason = db.execute('SELECT state,reason FROM study').fetchone()
        counts = dict(db.execute('SELECT state,count(*) FROM jobs GROUP BY state'))
        phases = {p: n for p, n in db.execute("SELECT phase,count(*) FROM jobs WHERE state='committed' GROUP BY phase")}
        leases = [{'key': k, 'age_seconds': round(time.time()-at, 1)}
                  for k, at in db.execute("SELECT key,leased_at FROM jobs WHERE state='leased'")]
    observation = {'at': time.time(), 'id': args.id, 'state': state, 'reason': reason,
                   'jobs': counts, 'committed_by_phase': phases, 'leases': leases,
                   'disk_free_mib': int(shutil.disk_usage(root).free / 1024**2)}
    line = json.dumps(observation, sort_keys=True)
    with (root / 'monitor.jsonl').open('a') as output:
        output.write(line + '\n')
    print(line, flush=True)
    if state in ('complete', 'blocked', 'stopped', 'paused'):
        break
    time.sleep(args.interval)
