"""Arithmetic and support checks on one released predictor, with no candidate comparison."""
from contextlib import closing
import json
from math import fsum
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from nomad_harness import directional_measure as measure, evidence, metrics
from nomad_harness.data import MANIFEST, ROOT, _read_array
from nomad_harness.encoder import sha256
from nomad_harness.trial_control import PRIVATE, read
from test_directional_filter import RELEASE, _field


@pytest.fixture(scope='module')
def original():
    # The genuine T11 drawing has an odd number of painted pixels. Its median
    # target falls between attainable recalls even when all logits are distinct.
    field = 'T11'
    image, score, pitch, _ = _field(field)
    entry = MANIFEST['fields'][field]
    data = Path(read(ROOT/'.nomad'/'inner01'/'config.json')['data_root'])
    truth = _read_array(data, entry['drawing'], image.shape) > 0
    assert int(truth.sum()) == entry['drawing']['painted_pixels']
    root = PRIVATE/RELEASE
    with closing(sqlite3.connect((root/'ledger.sqlite').resolve().as_uri()+'?mode=ro', uri=True)) as db:
        key, attempt, identity, raw = db.execute(
            "SELECT key,attempt,artifact_hash,receipt FROM jobs WHERE state='committed' AND phase='fit' "
            "AND method='middle' AND fold=?", (entry['group'],)).fetchone()
        fit = db.execute("SELECT json_extract(receipt,'$.result.fitted_state_hash') FROM jobs "
                         "WHERE state='committed' AND phase='predict' AND method=?", ('middle-'+field,)).fetchone()
    path = root/'work'/key/str(attempt)/'receipt.json'
    assert sha256(path) == identity and read(path) == json.loads(raw)
    registered = read(path)['result']
    assert fit[0] == registered['fitted_state_hash'] and field in registered['validation_fields']
    return image, score, truth, evidence.reference(image, truth, pitch), registered['threshold']


def _direct(score, truth, ref, threshold):
    overlap = metrics.binary_metrics(score >= threshold, truth)
    profiles = evidence.profile_evidence(score, score, ref, threshold, inclusive=True)
    values = profiles['summary']['all']
    return dict(overlap, threshold=threshold, eligible=values['eligible'], reached=values['reached'],
                profile_ties=values['ties'], reach=values['reach'], Err=values['median_absolute_error'],
                displacement_nm=values['median_displacement_nm']), profiles['records']


def test_real_median_endpoints_have_exact_counts_and_shared_site_sensitivity(original):
    _, score, truth, ref, _ = original
    target = .5
    result = measure.matched(score, truth, ref, target)
    row, records = result
    assert json.loads(json.dumps(row, allow_nan=False)) == row
    assert row['available'] and row['reason'] is None and row['metrics']['recall'] == target
    assert len(row['endpoints']) == len(records) == 2
    low, high = row['endpoints']
    assert low['threshold'] > high['threshold'] and low['recall'] < target < high['recall']
    assert low['weight'] + high['weight'] == 1
    assert low['intersection'] + high['painted_ties'] == high['intersection']
    assert high['weight'] == (target*truth.sum()-low['intersection'])/(high['intersection']-low['intersection'])
    reached = []
    for v in row['endpoints']:
        direct, sites = _direct(score, truth, ref, v['threshold'])
        assert all(v[k] == value for k, value in direct.items())
        assert min(score[truth & (score >= v['threshold'])]) == v['threshold']
        reached.append({s['id']: s for s in sites if s['reached']})
    for k in measure.METRICS:
        assert row['metrics'][k] == fsum(v['weight']*v[k] for v in row['endpoints'])

    # A self-pair isolates the intersection and interpolation arithmetic.
    shared = measure.shared(result, result)
    assert json.loads(json.dumps(shared, allow_nan=False)) == shared
    ids = reached[0].keys() & reached[1].keys()
    assert shared['available'] and shared['count'] == len(ids) and shared['eligible'] == len(ref['ids'])
    for report, value in ((shared, lambda s: abs(s['placed_contrast']-s['reference_contrast'])),
                          (shared['displacement_nm'], lambda s: abs(s['displacement_nm']))):
        expected = fsum(v['weight']*np.median([value(sites[i]) for i in ids])
                        for sites, v in zip(reached, row['endpoints']))
        assert report['before'] == report['after'] == expected and report['difference'] == 0
    with pytest.raises(ValueError, match='endpoint'):
        measure.shared(result, (row, records[:-1]))


def test_exact_positive_ties_are_whole_and_never_extrapolated(original):
    _, score, truth, ref, _ = original
    positive = score[truth]
    distinct, frequency = np.unique(positive, return_counts=True)
    tied = np.flatnonzero(frequency > 1)
    assert len(tied)
    index = tied[len(tied)//2]
    cutoff = distinct[index]
    target = int(np.count_nonzero(positive >= cutoff))/len(positive)
    row, records = measure.matched(score, truth, ref, target)
    endpoint, = row['endpoints']
    assert len(records) == 1 and endpoint['weight'] == 1 and endpoint['threshold'] == cutoff
    assert endpoint['painted_ties'] == frequency[index]
    assert endpoint['intersection'] == int((positive > cutoff).sum()) + frequency[index]
    assert endpoint['predicted'] == int((score >= cutoff).sum())
    assert row['metrics'] == {k: endpoint[k] for k in measure.METRICS}
    minimum = int(frequency[-1])/len(positive)
    outside = measure.matched(score, truth, ref, minimum/2)
    compact, sites = outside
    assert not compact['available'] and compact['reason'] == 'outside_positive_recall_support'
    assert compact['support'] == [minimum, 1.] and not compact['endpoints'] and not sites
    assert set(compact['metrics'].values()) == {None}
    assert measure.shared(outside, outside)['count'] is None
    with pytest.raises(ValueError, match='target'):
        measure.shared((row, records), outside)


def test_deployment_is_the_released_training_cutoff(original):
    _, score, truth, ref, threshold = original
    result = measure.deployed(score, truth, ref, threshold)
    assert result == _direct(score, truth, ref, threshold)[0]
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    with pytest.raises(ValueError, match='aligned'):
        measure.matched(score[1:], truth, ref, .5)


def test_real_single_pixel_crops_distinguish_no_support_and_no_sites(original):
    image, score, truth, ref, _ = original
    for marked in (False, True):
        y, x = np.unravel_index(np.argmax(truth == marked), truth.shape)
        crop = np.s_[y:y+1, x:x+1]
        local = evidence.reference(image[crop], truth[crop], ref['pitch'])
        result = measure.matched(score[crop], truth[crop], local, 1.)
        row = result[0]
        assert not row['available'] and row['metrics']['Err'] is None
        assert row['metrics']['displacement_nm'] is None and row['metrics']['reach'] is None
        if marked:
            assert row['reason'] == 'no_eligible_profiles' and row['metrics']['recall'] == 1
            assert measure.shared(result, result)['count'] == 0
        else:
            assert row['reason'] == 'no_painted_pixels' and row['metrics']['recall'] is None
            assert not row['endpoints'] and measure.shared(result, result)['count'] is None
