"""Exercise the signed omission rules on actual, independently released observations."""
from pathlib import Path
from statistics import mean

import numpy as np
import pytest

from interplane import internal_gaps, interruption_assessment as assessment
from nomad_harness import fixed_board, objective_design
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read
from test_frontier_models import _product, _release


@pytest.mark.parametrize('grid', GRIDS)
def test_measured_split_gains_fail_the_omission_and_matched_recall_guards(grid):
    reg, release = objective_design.released('five-split-depth')
    candidate, control = (key(reg['design'][k],grid) for k in ('primary','baseline'))
    result = release if grid == 'overlap' else release['original']
    rows = release['fields']
    delta = {f:r['extra'][candidate]-r['extra'][control] for f,r in rows.items()}
    value = assessment._omissions(delta)
    recorded = result['details']['omissions']
    assert value['fields'] == recorded['fields']
    assert value['regions'] == recorded['regions']
    assert value['region_mean'] == recorded['mean']
    assert value['region_mean'] != value['field_mean']
    for g in GROUPS:
        assert value['without'][g] == mean(v for h,v in recorded['regions'].items() if h != g)
    estimate = fixed_board.paired(rows,candidate,control)
    matched = result['details']['matched']['estimate']
    checks = assessment._checks(grid,estimate,matched,value)
    assert not checks['region_mean_nm'] and not checks['T28_nm'] and not checks['matched_recall']
    assert not any(checks['without_'+g] for g in GROUPS)
    if grid == 'overlap':
        assert checks['dice']
    else:
        assert 'dice' not in checks
    with pytest.raises(ValueError, match='every field'):
        assessment._omissions({f:d for f,d in delta.items() if f != 'T28'})


@pytest.mark.parametrize('grid', GRIDS)
def test_independent_zero_penalty_replay_fails_every_strict_length_guard(grid):
    # Two independently recorded arms with identical decisions on the real panel.
    _, result = objective_design.released('loss-five-nonlinear-head-layout')
    delta = {f:v['extra'][key('unchanged',grid)]-v['extra'][key('parent',grid)]
             for f,v in result['fields'].items()}
    assert not any(delta.values())
    assert not any(assessment._omission_checks(assessment._omissions(delta)).values())


@pytest.mark.parametrize('grid', GRIDS)
def test_verified_t28_chain_categories_recover_exact_sites_and_threshold_contributions(grid):
    reg, previous = _release('five-split-depth')
    if not (PRIVATE/'late-gap-inventory'/'ledger.sqlite').is_file():
        pytest.skip('Requires released original gap records')
    field = fold = 'T28'
    path = PRIVATE.parent/reg['design']['study']/'config.json'
    if not path.is_file():
        pytest.skip('Requires local microscopy registration')
    root = Path(read(path)['data_root'])
    if not all((root/MARKED[field][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires original T28 acquisition and drawing')
    source, identity = assessment._inventory(previous, field, grid)
    assert identity == read(PUBLIC/'late-gap-inventory'/'results.json')['result_digest']
    ref = internal_gaps.reference(field,root)
    scores, masks = {}, {}
    for arm in ('late','split'):
        product, record = _product(reg,'predict',fold,arm+'-'+field,grid+'.npy')
        score = scores[arm] = np.load(product, mmap_mode='r', allow_pickle=False)
        cutoff = previous['fields'][field]['thresholds'][key(arm,grid)]
        assert cutoff == record['thresholds'][grid]
        masks[arm] = score >= cutoff
    assert internal_gaps.measure(scores['late'],source['threshold'],ref,fold=fold,grid=grid,
                                 role='evaluation',source=source['source']) == source
    strata = assessment._strata(ref,source,masks['late'])
    cutoff = previous['fields'][field]['thresholds'][key('split',grid)]
    stats = assessment._changes(strata,masks['late'],masks['split'],scores['late'],scores['split'],cutoff)
    traced = ref.skeleton & ~ref.untraced
    assert stats['all']['sites'] == int(traced.sum()) == sum(v['sites'] for k,v in stats.items() if k != 'all')
    assert stats['internal']['sites'] > 0 and stats['terminal']['sites'] > 0
    gained = traced & masks['split'] & ~masks['late']
    assert stats['all']['gained'] == int(gained.sum())
    assert stats['all']['lost'] == int((traced & masks['late'] & ~masks['split']).sum())
    assert stats['all']['gain_requires_raise'] == int((gained & (scores['late'] < cutoff)).sum())
    assert stats['originally_recovered']['gained'] == 0
    for kind in assessment.KINDS:
        assert stats[kind]['lost'] == 0
        assert not masks['late'].ravel()[strata[kind]].any()


def test_released_interruption_decision_replays_on_both_grids_and_controls():
    name = 'five-directional-gaps'
    if not (PUBLIC/name/'results.json').is_file():
        pytest.skip('Requires publication of the actual directional trial')
    reg, record = (read(PUBLIC/name/(k+'.json')) for k in ('registration','results'))
    assert digest(reg) == record['registration'] and digest(record['results']) == record['result_digest']
    r = record['results']
    summary = assessment.summarize(r['evaluations'], MARKED)
    assert summary == r['summary']
    packet = assessment.evidence(summary)
    assert packet['prediction_met'] == r['prediction_met'] == (not summary['failed'])
    for grid, result in summary['grids'].items():
        assert set(result['comparisons']) == {key(a,grid) for a in assessment.CONTROLS}
        assert set(packet['grids'][grid]['controls']) == set(assessment.CONTROLS)
        for control, compare in result['comparisons'].items():
            assert compare['estimate'] == fixed_board.paired(summary['fields'],key('directional',grid),control)
            assert set(result['omissions'][control]['without']) == set(GROUPS)
    with pytest.raises(ValueError, match='both grids'):
        assessment.summarize({f:v for f,v in r['evaluations'].items() if f != 'T28'}, MARKED)
