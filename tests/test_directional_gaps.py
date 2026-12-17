"""Only the signed prerequisite and original training projections enter operator checks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pytest
from scipy import ndimage as ndi
from threadpoolctl import threadpool_limits

from interplane import directional_gaps as gaps, gap_inventory, interruption_training, prerequisite_cycle, verified_panel
from nomad_harness import evidence, frontier_prediction, geometry, matrix_trial
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


CYCLE = PUBLIC.parent/'cycles'/'omission-check'


def _verified():
    if not (CYCLE/'assessment.json').is_file():
        pytest.skip('Requires the signed omission-check assessment')
    receipt = read(CYCLE/'registration.json')
    directory = PUBLIC/receipt['name']
    reg, outcome = (read(directory/(k+'.json')) for k in ('registration','results'))
    assert digest(reg) == receipt['registration'] == outcome['registration']
    assert digest(outcome['results']) == outcome['result_digest']
    return prerequisite_cycle.verified(CYCLE, reg['design'], outcome)


def test_prior_deferral_cannot_substitute_for_an_investigate_decision():
    inputs = read(CYCLE.parent/'shared-readouts'/'representation'/'followup'/'inputs.json')
    assert inputs['decision'] == 'defer'
    with pytest.raises(PermissionError, match='omission-check'):
        gaps._authorize(inputs)
    checked = _verified()
    if checked['assessment']['action'] == 'investigate':
        gaps._authorize(checked)
    else:
        with pytest.raises(PermissionError, match='omission-check'):
            gaps._authorize(checked)


@pytest.fixture(scope='module')
def training():
    """Reconstruct just one real training projection with the original two released heads."""
    name = 'five-split-depth'
    if not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires the released training states')
    reg = read(PUBLIC/name/'registration.json')
    fold = GROUPS[0]
    field = reg['inputs'][fold]['train'][0]
    cfg = PRIVATE.parent/reg['design']['study']/'config.json'
    if not cfg.is_file() or not (Path(read(cfg)['data_root'])/MARKED[field]['image']['path']).is_file():
        pytest.skip('Requires the original training image')
    with threadpool_limits(limits=2, user_api='blas'):
        previous, result, context = verified_panel.load(name)
        assert previous == reg
        data = verified_panel.training(previous, context)
        maps, features, errors = frontier_prediction.both(data, fold, 'late', field, True)
        cal = result['calibration'][fold]['late']
        assert errors == cal['projection_errors'][field]
        image, truth, pitch = study_field(field,Path(data.config['data_root']))
        inventory = gap_inventory.Inventory(data,previous,result)
        origin = dict(inventory._source(fold),features=features,projection_errors=errors)
        image.flags.writeable = False
        for score in maps.values():
            score.flags.writeable = False
        return fold, field, image, pitch, maps, cal['thresholds'], origin, truth


@pytest.mark.parametrize('grid', GRIDS)
def test_training_tips_match_chain_ends_and_native_profiles(training, grid):
    fold, field, image, pitch, maps, thresholds, origin, truth = training
    score, threshold = maps[grid], thresholds[grid]
    row = gaps.observe(field, grid, image, score, pitch, threshold, fold=fold)
    assert json.loads(json.dumps(row, allow_nan=False)) == row
    assert row['receipt'] == digest({k:v for k,v in row.items() if k != 'receipt'})
    if (PRIVATE/'late-gap-inventory'/'ledger.sqlite').is_file():
        archive = matrix_trial.committed('late-gap-inventory',{'training'})
        directory,entry = archive['training',fold,'late']
        interruption_training.require_projection(directory,entry['fields'][field][grid],row,truth,origin)
        other, = set(GRIDS)-{grid}
        with pytest.raises(ValueError,match='inventory'):
            interruption_training.require_projection(directory,entry['fields'][field][other],row,truth,origin)
    assert row['image_sha256'] == sha256(image.tobytes()).hexdigest()
    assert row['score_sha256'] == sha256(score.tobytes()).hexdigest()
    mask = score >= threshold
    assert row['mask_sha256'] == sha256(mask.tobytes()).hexdigest()
    paths = list(geometry.chains(geometry.thin(mask)))
    degree = Counter(tuple(end) for p in paths for end in (p[0],p[-1]))
    assert {tuple(t['points'][0]) for t in row['tips']} == {p for p,n in degree.items() if n == 1}
    for tip in row['tips']:
        path = paths[tip['chain']]
        if tip['side'] == 'end':
            path = path[::-1]
        lengths = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1)*pitch)]
        assert np.array_equal(path[lengths <= gaps.RADIUS_NM], tip['points'])
        for partner in tip['nearest']:
            assert row['tips'][partner]['component'] != tip['component']

    smooth = ndi.gaussian_filter(image.astype(float), gaps.SMOOTH_NM/pitch, mode='reflect')
    for pair in row['pairs']:
        i, j = pair['ends']
        a, b = row['tips'][i], row['tips'][j]
        assert a['nearest'] == [j] and b['nearest'] == [i]
        delta = np.subtract(b['points'][0],a['points'][0])
        assert pair['length_nm'] == np.linalg.norm(delta)*pitch
        normal = np.array([-delta[1],delta[0]])/np.linalg.norm(delta)
        for lane in pair['lanes']:
            if lane['reason']:
                continue
            pixels = np.column_stack(np.unravel_index(lane['pixels'], mask.shape))
            span = np.vstack((lane['bounds'][0], pixels, lane['bounds'][1]))
            assert np.all(mask[tuple(span[[0,-1]].T)]) and not mask[tuple(pixels.T)].any()
            expected = evidence.contrast(smooth, span, np.broadcast_to(normal,span.shape), pitch)
            assert expected.tolist() == lane['contrast'] and min(expected) == lane['minimum']

    with pytest.raises(ValueError, match='training projections'):
        gaps.observe(field, grid, image, score, pitch, threshold, fold=fold, role='evaluation')
    with pytest.raises(ValueError, match='role'):
        gaps.observe(field, grid, image, score, pitch, threshold, fold=MARKED[field]['group'])


def test_released_policy_preserves_both_grids_and_excludes_every_held_region():
    name = 'five-directional-gaps'
    if not (PUBLIC/name/'results.json').is_file():
        pytest.skip('Requires actual publication of the controlled intervention')
    authorization = _verified()
    gaps._authorize(authorization)
    reg, record = (read(PUBLIC/name/(k+'.json')) for k in ('registration','results'))
    assert record['registration'] == digest(reg) and record['result_digest'] == digest(record['results'])
    result = record['results']
    assert set(result['policies']) == set(GROUPS)
    for fold, policy in result['policies'].items():
        gaps._verify(policy)
        assert policy['fold'] == fold and policy['authorization'] == digest(authorization)
        assert set(policy['witnesses']) == {f for f,v in MARKED.items() if v['group'] != fold}
        assert all(set(v) == set(GRIDS) for v in policy['witnesses'].values())
        if policy['status'] == 'abstain':
            assert policy['budget_pixels'] == 0 and policy['reason']
        else:
            assert 0 < policy['gap_nm'] <= 2*policy['tangent_nm'] <= 2*gaps.RADIUS_NM
            assert policy['contrast'] > 0 and policy['budget_pixels'] > 0
    assert set(result['proposals']) == set(MARKED)
    for field, rows in result['proposals'].items():
        policy = result['policies'][MARKED[field]['group']]
        assert set(rows) == set(GRIDS)
        for row in rows.values():
            assert row['policy'] == policy['receipt']
            assert row['budget_pixels'] == policy['budget_pixels']
            assert set(row['hashes']) == set(gaps.ARMS)
            assert not {'selected', 'witness', 'checks'}.intersection(row)
            count = min(policy['budget_pixels'], *row['available'].values())
            assert row['counts'] == {a:count for a in gaps.ARMS}
            assert 0 <= row['shared_pixels'] <= count
            assert (row['status'] == 'abstain') == bool(row['reason']) == (count == 0)
