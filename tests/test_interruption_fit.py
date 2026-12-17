"""Exact float32 events on released training logits and paired counts on publication."""
from contextlib import closing
from fractions import Fraction
from hashlib import sha256
import sqlite3

import numpy as np
import pytest

from interplane import directional_gaps, interruption_fit, paired_scoring
from interplane.paths import locations
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read


def _released(name):
    folder = PUBLIC/name
    if not (folder/'results.json').is_file():
        pytest.skip('Requires the genuine '+name+' release')
    reg, publication = (read(folder/(k+'.json')) for k in ('registration','results'))
    assert digest(reg) == publication['registration']
    assert digest(publication['results']) == publication['result_digest']
    return reg,publication['results']


@pytest.fixture(scope='module')
def witness():
    name = 'depth-pair-cost'
    reg,result = _released(name)
    ledger = PRIVATE/name/'ledger.sqlite'
    record = result['measurement']
    root, field = locations()['data'],record['field']
    if not ledger.is_file() or not all((root/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires the archived training planes and their source acquisition')
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory = sqlite3.Row
        assert tuple(db.execute('SELECT state,manifest_hash FROM study').fetchone()) == ('complete',digest(reg))
        job, = db.execute("SELECT * FROM jobs WHERE phase='pilot' AND fold=? AND method='training'",
                          (record['fold'],))
    folder,verified = Trial(name,reg).validated(job)
    assert record == verified and MARKED[field]['group'] != record['fold']
    return folder,record,study_field(field,root)


@pytest.mark.parametrize('grid',GRIDS)
def test_certified_flip_events_on_actual_training_interruptions(witness,grid):
    folder,record,(image,truth,pitch) = witness
    score = paired_scoring.read_pilot(record,grid,folder)['late']
    cutoff = record['arms']['late']['thresholds'][grid]
    observed = directional_gaps.observe(record['field'],grid,image,score,pitch,cutoff,fold=record['fold'])
    # Use every measurable background run from this genuine training field.
    # This tests arithmetic before arm selection. No policy or strength is fitted.
    indices = {p for pair in observed['pairs'] for lane in pair['lanes']
               if lane['reason'] is None for p in lane['pixels']}
    mask = np.zeros_like(truth)
    mask.ravel()[sorted(indices)] = True
    values = score[mask]
    assert len(values) == len(indices) and np.all(values < cutoff)
    events = interruption_fit._flips(values,cutoff)
    assert events.dtype == np.float32 and np.isfinite(events).all() and np.all(events > 0)
    assert np.all(values+np.nextafter(events,np.float32(0)) < cutoff)
    assert np.all(values+events >= cutoff)
    levels,counts,hits,signature = interruption_fit._events(values,truth[mask],cutoff)
    assert signature == sha256(events).hexdigest()
    assert np.array_equal(levels,np.unique(events))
    for level,n,m in zip(levels,counts,hits,strict=True):
        promoted = values+level >= cutoff
        assert np.count_nonzero(promoted) == n
        assert np.count_nonzero(promoted & truth[mask]) == m
    before = sha256(score).hexdigest()
    for strength in (0.,*levels[:1],*levels[-1:]):
        result = interruption_fit.apply(score,mask,float(strength))
        assert result.dtype == np.float32 and not np.shares_memory(result,score)
        assert np.array_equal(result[~mask],score[~mask])
        assert np.array_equal(result[mask],values+np.float32(strength))
    assert sha256(score).hexdigest() == before
    with pytest.raises(ValueError,match='below'):
        interruption_fit._flips(score[score >= cutoff],cutoff)
    with pytest.raises(ValueError,match='boolean'):
        interruption_fit.apply(score,score,0.)


def _dice(metrics):
    return Fraction(2*metrics['intersection'],metrics['painted']+metrics['predicted'])


def test_published_paired_fit_equal_region_replay():
    _,release = _released('five-directional-gaps')
    assert set(release['fits']) == set(GROUPS)
    for fold,fit in release['fits'].items():
        assert fit['fold'] == fold
        assert fit['receipt'] == digest({k:v for k,v in fit.items() if k != 'receipt'})
        assert float(np.float32(fit['strength'])) == fit['strength'] >= 0
        assert set(fit['fields']) == {f for f,v in MARKED.items() if v['group'] != fold}
        baseline, best = [], []
        for g in GROUPS:
            if g == fold:
                continue
            group_base, group_best = [], []
            for f,rows in fit['fields'].items():
                if MARKED[f]['group'] != g:
                    continue
                assert set(rows) == set(GRIDS)
                assert len({v['truth_sha256'] for v in rows.values()}) == 1
                for row in rows.values():
                    base,arms = row['baseline'],row['arms']
                    assert set(arms) == set(directional_gaps.ARMS)
                    assert len({a['selected'] for a in arms.values()}) == 1
                    group_base.append(_dice(base))
                    for arm in arms.values():
                        scored = arm['metrics']
                        assert 0 <= arm['recovered'] <= arm['flipped'] <= arm['selected']
                        assert base['predicted']+arm['flipped'] == scored['predicted']
                        assert base['intersection']+arm['recovered'] == scored['intersection']
                        assert base['painted'] == scored['painted']
                        group_best.append(_dice(scored))
            baseline.append(sum(group_base)/len(group_base))
            best.append(sum(group_best)/len(group_best))
        start, end = sum(baseline)/len(baseline),sum(best)/len(best)
        assert fit['baseline'] == float(start)
        assert fit['best'] == float(end)
        assert fit['gain'] == float(end-start) >= 0
        assert (fit['strength'] == 0) == (end == start)
