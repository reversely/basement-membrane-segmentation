"""Public pairing contract and optional replay of actual sealed products."""
from collections import Counter
from contextlib import closing
import sqlite3

import numpy as np
import pytest

from interplane import paired_scoring as scoring
from interplane.paths import locations
from nomad_harness import matched_rate, metrics, objective_design
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read


def test_four_heads_and_six_pairs_preserve_the_depth_contract():
    reg, result = objective_design.released('five-split-depth')
    design = reg['design']
    parent, original = objective_design.released(design['source_trial'])
    plan = scoring.scheme(reg)
    assert plan['source'] == digest(reg) and plan['anchor'] == 'u'
    assert scoring.SINGLES == ('ma','fa','mb','fb')
    assert plan['heads'] == {
        'ma':dict(arm=design['baseline'],schedule='a'),
        'fa':dict(arm=design['alternate'],schedule='a'),
        'mb':dict(arm=design['baseline'],schedule='b'),
        'fb':dict(arm=design['alternate'],schedule='b')}
    assert plan['blends'] == {
        'u':['ma','mb'],'v':['fa','fb'],'cross-ab':['ma','fb'],'cross-ba':['mb','fa'],
        'shared-a':['ma','fa'],'shared-b':['mb','fb']}
    assert scoring.ARMS == (*plan['heads'],*plan['blends'])
    for a,b in (('u','v'),('cross-ab','cross-ba'),('shared-a','shared-b')):
        assert Counter(plan['blends'][a]+plan['blends'][b]) == Counter(scoring.SINGLES)
    for fold in GROUPS:
        fits = original['fits'][fold]
        states = {h['arm']:fits[h['arm']]['fitted_state_hash'] for h in plan['heads'].values()}
        assert digest(states) == result['calibration'][fold]['late']['fitted_state_hash']
        for k,h in plan['heads'].items():
            assert ('depth' in fits[h['arm']]['variant'].split('-')) == k.startswith('m')
    with pytest.raises(ValueError,match='representation'):
        scoring.scheme(parent)
    fresh = PUBLIC/'five-depth-pairing'/'registration.json'
    if fresh.is_file():
        assert read(fresh)['pairing'] == plan


def _released(name):
    ledger, directory = PRIVATE/name/'ledger.sqlite', PUBLIC/name
    if not (directory/'results.json').is_file() or not ledger.is_file():
        pytest.skip('Requires the published '+name+' result and its local products')
    reg, release = (read(directory/(k+'.json')) for k in ('registration','results'))
    assert release['registration'] == digest(reg) and release['result_digest'] == digest(release['results'])
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory = sqlite3.Row
        assert tuple(db.execute('SELECT state,manifest_hash FROM study').fetchone()) == ('complete',digest(reg))
        jobs = {(r['phase'],r['fold'],r['method']):r for r in db.execute('SELECT * FROM jobs')}
    return Trial(name,reg),release['results'],jobs


@pytest.fixture(scope='module')
def pilot():
    trial, result, jobs = _released('depth-pair-cost')
    folder, witness = trial.validated(jobs['pilot',GROUPS[0],'training'])
    assert witness == result['measurement']
    return folder,witness


def test_training_witness_reproduces_published_cutoffs(pilot):
    folder, witness = pilot
    reg, result = objective_design.released('five-split-depth')
    _, original = objective_design.released(reg['design']['source_trial'])
    fold, field = witness['fold'],witness['field']
    assert witness['registration'] == digest(reg)
    assert field in reg['inputs'][fold]['train'] and MARKED[field]['group'] != fold
    assert witness['storage']['npy_bytes'] == sum(f.stat().st_size for f in folder.glob('*.npy'))
    assert witness['storage']['proposal_bytes'] == sum(f.stat().st_size for f in folder.glob('*.proposals.json'))
    units = witness['timing']['units']
    assert units['calibrated_arm_grids'] == units['matched_arm_grids'] == units['reference_arm_grids'] == 6
    for k,arm in (('m','baseline'),('f','alternate'),('late',None)):
        expected = (original['fits'][fold][reg['design'][arm]]['calibration'] if arm
                    else result['calibration'][fold]['late'])
        assert witness['arms'][k]['thresholds'] == expected['thresholds']
        assert witness['arms'][k]['fitted_state_hash'] == expected['fitted_state_hash']
    with pytest.raises(ValueError,match='Incomplete paired comparison'):
        scoring.read_maps(witness,GRIDS[0],folder)


@pytest.mark.parametrize('grid',GRIDS)
def test_exact_sweep_on_complete_training_region(pilot,grid):
    folder, witness = pilot
    maps = scoring.read_pilot(witness,grid,folder)
    assert np.array_equal(maps['late'],(maps['m']+maps['f'])/2)
    f, root = witness['field'],locations()['data']
    group = MARKED[f]['group']
    assert {k for k,v in MARKED.items() if v['group'] == group} == {f}
    if not all((root/MARKED[f][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Local training field unavailable')
    _, truth, _ = study_field(f,root)
    masks, groups = {f:truth},{f:group}
    # An independent single-region replay on the one complete training region
    # sealed by the pilot. Its full-fold check covers all six arm/grid pairs.
    target = None
    for arm in ('m','late'):
        scores = {f:maps[arm]}
        actual = scoring._sweep(scores,masks,groups,target)
        cutoff = metrics.calibrate(scores,masks,groups)
        rates = matched_rate.at_cutoff(scores,masks,groups,cutoff)
        if arm == 'm':
            target = rates['recall']
        expected = matched_rate.choose(scores,masks,groups,'recall',target)
        assert actual == (cutoff,rates,expected)


def test_fresh_pair_from_completed_ledger():
    trial, _, jobs = _released('five-depth-pairing')
    pair = sorted(trial.registration['schedules'])[0]
    fold = GROUPS[0]
    field = min(f for f,v in MARKED.items() if v['group'] == fold)
    folder, prediction = trial.validated(jobs['predict',fold,pair+'-'+field])
    _, calibration = trial.validated(jobs['calibrate',fold,pair])
    assert prediction['calibration'] == digest(calibration)
    assert prediction['pair'] == pair and prediction['field'] == field
    assert prediction['seeds'] == trial.registration['schedules'][pair] == calibration['seeds']
    assert len(set(prediction['heads'].values())) == len(scoring.SINGLES)
    assert prediction['heads'] == calibration['heads']
    for grid in GRIDS:
        maps = scoring.read_maps(prediction,grid,folder)
        for arm in scoring.ARMS:
            r = prediction['arms'][arm]
            assert {k:v for k,v in r.items() if k not in ('maps','proposals')} == calibration['arms'][arm]
            assert r['matched'][grid]['target'] == calibration['arms']['u']['training'][grid]['recall']
        for arm,(a,b) in scoring.BLENDS.items():
            assert np.array_equal(maps[arm],(maps[a]+maps[b])/2)
