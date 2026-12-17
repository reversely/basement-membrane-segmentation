"""Private smoothing replay from genuine, training-calibrated T01 benchmark products."""
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import (smoothing, study_placement_plan as planner, study_policy,
                           study_products, study_review)
from nomad_harness.data import study_field
from nomad_harness.study_roles import verify
from nomad_harness.trial_control import read
from test_study_evidence import ARCHIVE, LOCAL, SEARCH
from test_study_policy import archive


@pytest.fixture(scope='module')
def measured():
    if not (LOCAL/'config.json').is_file():
        pytest.skip('Requires the original inner01 native maps and marked fields')
    config = read(LOCAL/'config.json')
    native = {key: row for key, row in read(ARCHIVE/'inner-receipts.json').items()
              if key.startswith('inner/'+SEARCH+'/')}
    archive = read(ARCHIVE/'smoothing-evidence.json')
    reports = {m: archive[f'{SEARCH}/{m}/comparison.json'] for m in planner.PARENTS}
    sources = {m: v['sources'] for m, v in reports.items()}
    rows, originals, reviews = {}, {}, {}
    for g, fields in reports['W']['fields'].items():
        rows[g], originals[g], reviews[g] = {}, {}, {}
        for f in fields:
            image, truth, pitch = study_field(f, Path(config['data_root']))
            scores, thresholds = {}, {}
            for parent, report in reports.items():
                path = study_products.verify_archive(LOCAL, sources[parent][g]['score'])
                with np.load(path, allow_pickle=False) as maps:
                    scores[parent] = maps[f]
                thresholds[parent] = report['fields'][g][f]['raw']['threshold']
                for nm in smoothing.SCALES:
                    name = f'{parent}@{nm}'
                    scores[name] = smoothing.smooth(scores[parent], pitch, nm)
                    thresholds[name] = report['fields'][g][f][str(nm)]['threshold']
            row = rows[g][f] = planner._measure(SEARCH, g, f, image=image, truth=truth, pitch=pitch,
                                                scores=scores, thresholds=thresholds)
            originals[g][f] = {m: row['reviews'][m] for m in planner.PARENTS}
            reviews[g][f] = {m: row['reviews'][m] for m in planner.ARMS}
            for name, recipe in planner.ARMS.items():
                assert row['metrics'][name] == reports[recipe.method]['fields'][g][f][str(recipe.smooth_nm)]
    decisions = planner._decisions(SEARCH, rows, native, sources)
    return dict(search=SEARCH, native=native, decisions=decisions, reviews=reviews, originals=originals,
                rows=rows, reports=reports)


def test_all_four_supports_preserve_common_sites_and_complete_strong_interval_evidence(measured):
    decisions = measured['decisions']
    published = read(ARCHIVE/'smoothing-reviews.json')
    assert set(decisions) == {'W@50', 'W@100', 'W+E@50', 'W+E@100'}
    for name, decision in decisions.items():
        verify(decision)
        parent, scale = name.split('@')
        controls = measured['reports'][parent]['scales'][scale]['smoothing']
        review = published[f'{SEARCH}/{parent}/{scale}/results.json']['summary']
        assert not decision['placement_eligible'] and decision['actions'] == review['actions']
        assert all(decision['mean'][k] == v for k, v in {**controls['mean'], **review['mean']}.items())
        smooth = {f: x[name] for fields in measured['reviews'].values() for f, x in fields.items()}
        raw = {f: x[parent] for fields in measured['originals'].values() for f, x in fields.items()}
        assert decision['review'] == study_review.diagnose(SEARCH, smooth, raw, smoothing=True)
        for g, fields in decision['fields'].items():
            for f, row in fields.items():
                assert row['comparison']['shared'] == controls['shared_sites'][f]
                assert row['arms'][scale]['strong'] == row['arms']['raw']['strong'] is not None
                assert row['maps'][scale]['threshold'] == decision['calibration'][g]['smoothed']
    assert decisions['W@50']['fields']['T40']['T44']['comparison']['shared']['shared'] == 0
    assert decisions['W@50']['mean']['Err'] is None


def test_sixteen_calibrations_reuse_the_heads_and_placement_stays_closed(measured, archive):
    native = measured['native']
    brief, plan = planner._schedule(SEARCH, native, {})
    assert brief['mandatory'] and plan['stage'] == 'smoothing' and not plan['placement_only']
    specs = planner.jobs(plan)
    assert len(specs) == 16 and plan['fits'] == 0
    for spec in specs:
        method, scale = spec['method'].split('@')
        fold = spec['split']['fold']
        assert spec['reuse'] == f'inner/{SEARCH}/{fold}/{method}/0'
        assert spec['procedure']['smooth_nm'] == int(scale)
        assert brief['arms'][method]['receipts'][fold] == native[spec['reuse']]['receipt_digest']
    scheduled = study_policy.schedule(SEARCH, archive['allocation'], [brief])
    assert scheduled['actions'][brief['id']]['state'] == 'missing_probe_bound'
    scores = planner._measurements(measured['rows'], measured['decisions'])
    for name, detail in scores.items():
        assert detail['mean']['dice'] == detail['mask_vs_W']['candidate']['dice']
        assert detail['delta'] == measured['decisions'][name]['mean']
        assert detail['shared_with_W'] == {
            f: planner.smoothing.shared_errors(row['profiles'][name], row['profiles']['W'])
            for group in measured['rows'].values() for f, row in group.items()}
        assert detail['shared_sites'] == measured['reports'][detail['parent']]['scales'][
            name.split('@')[1]]['smoothing']['shared_sites']
        with pytest.raises(ValueError, match='authorization'):
            planner._schedule(SEARCH, native, {}, decision=measured['decisions'][name])


def test_cold_timing_and_incomplete_release_do_not_authorize_extra_work(archive):
    native = {key: row for key, row in read(ARCHIVE/'inner-receipts.json').items()
              if key.startswith('inner/'+SEARCH+'/')}
    _, cold = planner._schedule(SEARCH, native, {})
    limits = {op: archive['protected']['inner'] for op in cold['operations'].values()}
    brief, plan = planner._schedule(SEARCH, native, limits)
    action = study_policy.schedule(SEARCH, archive['allocation'], [brief])['reservation']
    assert action['kind'] == 'timing' and action['cost']['fits'] == 0
    assert action['brief'] == plan['brief'] and cold['trigger'] == plan['trigger']
    task, = action['tasks'].values()
    assert task['operation'] in limits and task['units'] == 1
    with pytest.raises(ValueError, match='partition'):
        planner.assess(plan, {}, native_products={}, products={})
    with pytest.raises(ValueError, match='scoped'):
        planner.observation(None, None, plan, 'T24', 'T26', native_products={}, products={})
