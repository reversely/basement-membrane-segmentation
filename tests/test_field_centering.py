"""Witness the field transforms on one released logit map without drawing access or calibration."""
import json
import sqlite3

import numpy as np
import pytest

from interplane import evidence_design, field_centering as centering
from nomad_harness.trial_control import PRIVATE, Trial


def test_trigger_uses_repeated_fields_in_four_groups():
    reg, prior = evidence_design.parent(centering.SOURCE)
    result = centering.trigger(reg, prior)
    assert result['eligible'] and all(result['checks'].values())
    assert result['groups'] == dict(high=['T01', 'T32'], low=['T28', 'T40'])
    fields = result['fields']
    assert [f for f, v in fields.items() if v['high']] == ['T05', 'T38']
    assert [f for f, v in fields.items() if v['low']] == ['T28', 'T44', 'T46']
    assert result['opposing_pitch'] == [dict(high='T38', low='T28', pitch_nm=fields['T28']['pitch_nm'])]
    assert sum(v['overlap']['predicted'] for v in fields.values()) == 815959
    assert sum(v['original']['intersection'] for v in fields.values()) == 410772
    json.dumps(result, allow_nan=False)


@pytest.fixture(scope='module')
def released():
    name = centering.SOURCE
    path = PRIVATE/name/'ledger.sqlite'
    if not path.is_file():
        pytest.skip('Needs the released depth panel on this workstation')
    reg, prior = evidence_design.parent(name)
    fold, field, grid = 'T32', 'T38', 'overlap'
    db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        assert db.execute('SELECT state FROM study').fetchone()[0] == 'complete'
        row = db.execute("SELECT * FROM jobs WHERE phase='predict' AND fold=? AND method=?",
                         (fold, 'late-'+field)).fetchone()
        directory, receipt = Trial(name, reg).validated(row)
    finally:
        db.close()
    assert receipt['thresholds'] == prior['calibration'][fold]['late']['thresholds']
    score = np.load(directory/(grid+'.npy'), mmap_mode='r', allow_pickle=False)
    return score, receipt['thresholds'][grid]


@pytest.mark.parametrize('arm', centering.ARMS)
def test_numeric_contract_without_drawing_or_new_operating_point(released, arm):
    score, prior_cutoff = released
    transformed = centering.transform(score, arm)
    # Use an existing level to witness cutoff rounding. This is not a calibration pass.
    cutoff = prior_cutoff if arm == 'late' else float(transformed.flat[0])
    report = centering.audit(score, arm, transformed, cutoff)
    assert transformed.shape == score.shape and transformed.dtype == np.float32
    assert not np.shares_memory(score, transformed)
    assert report['ties']['raw']['tied_pixels'] > 0
    assert report['median'] == float(np.median(score.astype(np.float64)))
    json.dumps(report, allow_nan=False)
    if arm == 'midrank':
        sorted_scores = np.sort(score, axis=None)
        repeated = np.flatnonzero(sorted_scores[:-1] == sorted_scores[1:])
        witness = sorted_scores[repeated[len(repeated)//2]]
        first, last = (np.searchsorted(sorted_scores, witness, side=s) for s in ('left', 'right'))
        assert last > first and np.all(transformed[score == witness] == (first + last)/(2*score.size))
        assert report['ties']['merged_levels'] == report['rounding']['changed'] == 0
    else:
        shift = {'late': 0., 'centered': -report['median'], 'opposite': report['median']}[arm]
        expected = score.astype(np.float64) + shift
        assert np.array_equal(transformed, expected.astype(np.float32))
        assert report['rounding']['effective_raw'] == cutoff - shift
        assert report['rounding']['changed'] == np.count_nonzero((expected >= cutoff) != (transformed >= cutoff))
    for k, area in report['areas'].items():
        if arm in ('late', 'midrank'):
            assert area['changed_weights'] == 0
        for row in (area['raw'], area['transformed']):
            assert row['above'] + row['tie_weight']*row['tied'] == pytest.approx(float(k)*score.size)
            assert 'R' not in row


def test_reject_crop_and_nonfinite_cutoff(released):
    score, _ = released
    with pytest.raises(ValueError, match='native'):
        centering.transform(score[:-1], 'late')
    with pytest.raises(ValueError, match='cutoff'):
        centering.audit(score, 'late', score, float('nan'))
