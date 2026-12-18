"""Reconstruct the TEM admission and the independently marked serial comparison."""
import pytest

from interplane import serial_cycle, serial_design, serial_evaluation, serial_trial
from nomad_harness import fixed_board
from nomad_harness.cycle import PLANS
from nomad_harness.trial_control import PUBLIC, digest, read


PLAN = PLANS/'serial-recognition'


def test_source_and_matched_readout():
    q = serial_design.question(PLAN)
    plan = read(PLAN/'plan.json')
    assert serial_cycle.ready(PLANS/plan['policy']['predecessor'],plan)
    assert plan['policy']['trial_limits']['max_fits']==0
    trial = read(PUBLIC/q['source_trial']/'results.json')
    result = trial['results']
    assert q['origin']==digest(result) and q['eligible'] and result['prediction_met']
    assert q['candidate']==result['candidate']
    assert q['counterpart']==q['candidate'].replace('-depth-','-')
    for control in (q['archive'],q['counterpart']):
        observed = fixed_board.paired(result['fields'],q['candidate'],control)
        expected = q['evidence'][control]
        assert observed['delta']==expected['delta']
        assert observed['regions']==expected['regions']
        assert observed['delta']['dice']>0
    # Only the assigned primary is eligible. Individual regions can oppose the pooled gain.
    assert any(r['delta']['dice']<0 for r in q['evidence'][q['counterpart']]['regions'].values())


def test_registration_and_publication():
    if not (PLAN/'recognition'/'registration.json').exists():
        pytest.skip('Awaiting a signed serial transfer registration')
    d = serial_design.authorized(PLAN)
    directory = PUBLIC/d['proposal']
    reg = read(directory/'registration.json')
    assert d==reg['design'] and reg['sources']==serial_trial.sources()
    assert d['origin']==reg['models']['release']
    assert digest(reg)==read(PLAN/'recognition'/'registration.json')['registration']
    assert d['held']==reg['inputs']['held']['name']
    assert d['primary']==serial_evaluation.variant(d['blocks'][0],d['grids'][1])
    assert len(reg['inputs']['planes'])==7 and len(reg['models']['folds'])==5
    if (directory/'results.json').is_file():
        release = read(directory/'results.json')
        result = release['results']
        assert result['seal']==digest(result['receipts'])
        assert release['result_digest']==digest(result)
        assert set(result['receipts'])=={p['name'] for p in reg['inputs']['planes']}
        scores = result['scores']
        assert set(scores)=={'prior',*d['arms']}
        baseline = scores['prior']
        for k in d['arms']:
            score = scores[k]
            assert score['tp']+score['fn']==baseline['tp']+baseline['fn']
            assert score['dice']==2*score['tp']/(2*score['tp']+score['fp']+score['fn'])
            delta = result['comparisons'][k+'-vs-prior']
            assert delta['recovered']-delta['lost']==score['tp']-baseline['tp']
            assert delta['delta']['dice']==score['dice']-baseline['dice']
        assert result['prediction_met']==all(scores[d['primary']]['dice']>scores[k]['dice']
                                             for k in result['controls'])
