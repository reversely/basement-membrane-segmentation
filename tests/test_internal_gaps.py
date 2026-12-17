"""Audit the released constant late ensemble. No projection or fitting occurs here."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from itertools import groupby
import json
import sqlite3
from statistics import mean

import numpy as np
import pytest

from interplane import internal_gaps
from interplane.paths import locations
from nomad_harness import objective_design
from nomad_harness.data import MARKED
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest


@pytest.fixture(scope='module')
def release():
    name = 'five-split-depth'
    ledger = PRIVATE/name/'ledger.sqlite'
    if not ledger.is_file() or not (PUBLIC/name/'results.json').is_file():
        pytest.skip('Requires the released five-split-depth evidence and local predictions')
    registration, result = objective_design.released(name)
    trial = Trial(name, registration)
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        assert db.execute('SELECT state FROM study').fetchone()[0] == 'complete'
        jobs = {(row['fold'],row['method']):row for row in db.execute(
            "SELECT * FROM jobs WHERE phase='predict' AND method LIKE 'late-%'")}
    return trial, registration, result, jobs


def _check_spans(ref, mask, report):
    counts, identities = Counter(), set()
    for i, ((path, weights), chain) in enumerate(zip(ref.paths, report['chains'], strict=True)):
        assert chain['index'] == i
        assert chain['coordinates_sha256'] == sha256(path).hexdigest()
        on = mask[tuple(path.T)]
        runs = [list(indices) for recovered,indices in groupby(range(len(path)), key=on.__getitem__)
                if not recovered]
        assert chain['missed'] == sum(map(len,runs))
        for indices, span in zip(runs, chain['spans'], strict=True):
            lo, hi = indices[0], indices[-1]+1
            assert (span['start'],span['stop']) == (lo,hi)
            assert span['first'] == path[lo].tolist() and span['last'] == path[hi-1].tolist()
            assert span['length_nm'] == pytest.approx(float(weights[indices].sum()))
            before = path[lo-1].tolist() if lo else None
            after = path[hi].tolist() if hi < len(path) else None
            assert (span['before'],span['after']) == (before,after)
            if len(indices) == len(path):
                kind = 'whole'
            elif before is None or after is None:
                kind = 'terminal'
            elif before == after:
                kind = 'coincident'
            else:
                kind = 'internal'
                assert mask[tuple(before)] and mask[tuple(after)]
                segment = tuple(map(tuple,path[lo-1:hi+1]))
                identities.add(min(segment, segment[::-1]))
            counts[kind] += 1
            assert span['kind'] == kind
            assert bool(span['reason']) == (kind != 'internal')
            assert ('span_id' in span) == (kind == 'internal')
        assert chain['longest_nm'] == max((r['length_nm'] for r in chain['spans']), default=0.)
    assert Counter(report['counts']) == counts
    assert report['internal_count'] == counts['internal']
    assert report['distinct_bounded_spans'] == len(identities)
    assert report['longest_missed_nm'] == mean(c['longest_nm'] for c in report['chains'])


@pytest.mark.parametrize('field', sorted(MARKED))
def test_released_late_omissions(release, field):
    trial, registration, results, jobs = release
    root = locations()['data']
    entry = MARKED[field]
    fold = entry['group']
    assert field in registration['inputs'][fold]['test']
    job = jobs[fold,'late-'+field]
    if (not all((root/entry[k]['path']).is_file() for k in ('image','drawing'))
            or not trial.location(job).is_dir()):
        pytest.skip('Missing local acquisition or released late products for '+field)
    directory, prediction = trial.validated(job)
    calibration = results['calibration'][fold]['late']
    assert all(prediction[k] == v for k,v in calibration.items())
    ref = internal_gaps.reference(field, root)
    released = results['fields'][field]
    for grid in registration['design']['grids']:
        key = grid+'-late'
        cutoff = prediction['thresholds'][grid]
        assert cutoff == released['thresholds'][key]
        score = np.load(directory/(grid+'.npy'), mmap_mode='r', allow_pickle=False)
        source = dict(registration=digest(registration), arm='late', prediction=job['artifact_hash'],
                      state=calibration['fitted_state_hash'], field=field, grid=grid, fold=fold)
        report = internal_gaps.measure(score, cutoff, ref, fold=fold, grid=grid,
                                       role='evaluation', source=source)
        assert json.loads(json.dumps(report, allow_nan=False)) == report
        assert report['receipt'] == digest({k:v for k,v in report.items() if k != 'receipt'})
        assert report['source'] == source and report['score_sha256'] == sha256(score).hexdigest()
        mask = score >= cutoff
        assert report['mask_sha256'] == sha256(mask).hexdigest()
        assert report['pitch_nm'] == entry['image']['axis_i_step_nm']
        assert report['longest_missed_nm'] == released['extra'][key]
        assert all(released['metrics'][key]['whole'][k] == v for k,v in report['metrics'].items())
        _check_spans(ref, mask, report)
        print(field, grid, report['counts'], 'distinct bounded spans', report['distinct_bounded_spans'])
        with pytest.raises(ValueError, match='partition'):
            internal_gaps.measure(score, cutoff, ref, fold=fold, grid=grid, role='training', source=source)
