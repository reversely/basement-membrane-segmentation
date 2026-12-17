"""Reconstruct research triggers and numerical controls exclusively from real releases."""
import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from nomad_harness import (fixed_board, frontier_design as design, frontier_fitting, frontier_measure,
                           frontier_prediction, objective_design, objective_trial)
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


PLAN = PUBLIC.parent/'cycles'/'shared-readouts'


@pytest.mark.parametrize('branch',design.SINGLE)
def test_frozen_recurrence(branch):
    q = design.screen(PLAN,branch)
    reg,r = objective_design.released(q['source_trial'])
    assert q['eligible'] and q['registration']==digest(reg) and q['outcome']==digest(r)
    assert q['fits']==len(q['models'])*len(GROUPS)
    assert set(q['fields'])==set(MARKED)
    for factor,record in q['signals'].items():
        recurring = set(GROUPS)
        for arm,changes in record['contrasts'].items():
            assert changes['primary'].removeprefix('overlap-')==reg['design']['primary' if arm=='centerline' else 'champion']
            assert changes['removed']==changes['primary'].replace('-'+factor+'-','-')
            paired = fixed_board.paired(r['fields'],changes['primary'],changes['removed'])
            assert paired['delta']==changes['delta']
            recurring.intersection_update(g for g,v in paired['regions'].items() if v['delta']['recall']<0)
        assert set(record['regional_losses'])==recurring
    assert set(q['controls']) >= {q['baseline'],q['alternate'],'archive',design.removal(reg['design'],'examples')}
    assert not set(q['diagnostics']) & {q['primary']}


@pytest.fixture(scope='module')
def training():
    plan = design.screen(PLAN,'representation')
    name = plan['source_trial']
    if not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Needs the local joint classifier products')
    with threadpool_limits(limits=2,user_api='blas'):
        reg,q,_,root = objective_trial.setup(name)
        assert reg==read(PUBLIC/name/'registration.json')
        patch = read(root/'implementations'/q['implementation']/'submission.json')['patch']
        data = frontier_fitting.Training(plan,q,patch,read(PUBLIC/name/'results.json')['results'])
        data.inherited = {}
        yield data


def test_all_inherited_predictions_match(training):
    for group,field in training.model.jobs:
        for arm in set(training.plan['controls'])-set(training.plan['arms']):
            (_,pred),source = frontier_measure.control(training,group,field,arm)
            for grid,threshold in pred['thresholds'].items():
                assert threshold==source['thresholds'][grid+'-'+arm]


def test_both_depth_rows_and_cutoffs(training):
    group = next(iter(GROUPS))
    for name,spec in training.plan['models'].items():
        arrays,scaler,secondary,_,fit,weights = training.batch(group,spec)
        assert weights==fit['weights'] and fit['coordinate_digest']==training.folds[group]['coordinate_digest']
        assert bool(secondary)==(name!='early')
        assert np.isfinite(scaler.scale_).all()
        assert all(np.isfinite(v).all() for v in arrays.values())
    calibration = frontier_prediction.references(training,group,'incumbent')
    assert calibration['thresholds']==training.parent['fits'][group][training.primary]['calibration']['thresholds']
    assert all(0<v['recall']<1 for v in calibration['training'].values())


def test_public_readouts_follow_the_approved_hypotheses():
    from nomad_harness import image_progress, research_map
    record = research_map.research()
    topics = {t['id']:t for a in record['areas'] for t in a['threads']}
    plan = read(PLAN/'plan.json')
    for branch,spec in plan['policy']['experiments'].items():
        if not (PLAN/branch/'screening.json').exists():
            assert spec['trial'] not in topics
            continue
        t = topics[spec['trial']]
        q = design.screen(PLAN,branch)
        assert t['trigger']['branch']==branch and t['trigger']['current']==q['score']
        assert t['trigger']['fits']==q['fits'] and t['area']==spec['area']
        assert t['prior']==q['source_trial'] and t['id'] in topics[t['prior']]['related']
        assert t['entries'][0]==t['id']+'-screening'
        if 'registration' not in t:
            continue
        d = design.design(PLAN,branch)
        assert t['registration']['design']==d
        rows = [r for r in record['fixed_results'] if r['trial']==t['id']]
        if 'outcome' not in t:
            assert not rows and not t['effects']
            continue
        frontier_measure.validate(d,t['outcome']['results'])
        assert len(rows)==1 and rows[0]['arm']=='overlap-'+d['primary']
        assert rows[0]['supported']==t['outcome']['results']['prediction_met']
        scores = {x['arm']:x for x in t['arm_scores']}
        assert set(scores)=={'overlap-'+arm for arm in d['arms']}
        result = t['outcome']['results']
        for arm in d['arms']:
            assert image_progress.candidate_format(d,t['outcome'],'overlap-'+arm)==(arm,'overlap.npy')
            label = 'overlap-'+arm
            row = scores[label]
            effect = fixed_board.paired(result['fields'],label,result['control'])
            assert row['scores']==effect['candidate'] and row['delta']==effect['delta']
            assert row['wins']==effect['wins'] and row['relative']==effect['relative']
            assert row['role']==('Primary' if arm==d['primary'] else
                                 'Diagnostic' if arm in d['diagnostics'] else 'Control')
        with pytest.raises(PermissionError):
            image_progress.candidate_format(d,t['outcome'],'overlap-'+d['baseline'])
    controls = [r for t in topics.values() for r in t.get('arm_scores',[]) if r['role']=='Control']
    if controls:
        leader = record['strongest_readout_control']
        assert leader['scores']['dice']==max(x['scores']['dice'] for x in controls)
        assert (record['best_fixed']['trial'],record['best_fixed']['arm'])!=(leader['trial'],leader['arm'])
