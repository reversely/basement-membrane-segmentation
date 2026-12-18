"""Independently check a stored native cutoff using sorted counts, without refitting."""

import argparse
import json
import sqlite3
from pathlib import Path

import numpy as np

from nomad_harness.data import MARKED, study_field
from nomad_harness.methods import predict
from nomad_harness.model_state import load_fitted

parser = argparse.ArgumentParser()
parser.add_argument('--id', default='native01')
parser.add_argument('--group', default='T01')
parser.add_argument('--method', default='W')
args = parser.parse_args()
root = Path('.nomad') / args.id
config = json.loads((root / 'config.json').read_text())
with sqlite3.connect(root / 'ledger.sqlite') as db:
    row = db.execute("SELECT receipt FROM jobs WHERE search=? AND method=? AND state='committed'",
                     (args.group, args.method)).fetchone()
if row is None:
    raise SystemExit('Requested fit is not committed')
receipt = json.loads(row[0])
model = load_fitted(root / 'objects' / (receipt['fitted_state_hash']+'.npz'), 'study')
ordered, positives, sizes = {}, {}, {}
candidates = [receipt['threshold'], float('inf')]
for field in receipt['train_fields']:
    image, truth, pitch = study_field(field, Path(config['data_root']))
    score = predict(image, pitch, model, 'study')
    ordered[field] = np.sort(score.ravel())
    positives[field] = np.sort(score[truth])
    sizes[field] = int(truth.sum())
    candidates.extend(np.quantile(score, np.linspace(0,1,129)).tolist())

def evaluate(threshold):
    regions = {}
    for field in ordered:
        selected = len(ordered[field])-np.searchsorted(ordered[field],threshold,side='left')
        hit = len(positives[field])-np.searchsorted(positives[field],threshold,side='left')
        dice = 2*hit/(selected+sizes[field])
        regions.setdefault(MARKED[field]['group'], []).append(float(dice))
    return float(np.mean([np.mean(values) for values in regions.values()]))

actual = evaluate(receipt['threshold'])
best_checked = max(evaluate(t) for t in candidates)
if actual + 1e-10 < best_checked:
    raise ValueError('Stored cutoff loses to an independently checked candidate')
result = {'group':args.group, 'method':args.method, 'threshold':receipt['threshold'],
          'independent_training_dice':actual, 'best_checked_dice':best_checked,
          'checked_cutoffs':len(candidates), 'status':'passed',
          'scope':'Independent counts at stored cutoff and 129 quantiles per training field; not an exhaustive second sweep'}
(root / f'calibration-audit-{args.group}-{args.method}.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
