"""Replay released investigator decisions and score receipts without starting another agent."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import os
import time

import pytest

from nomad_harness import score_review
from nomad_harness.cycle import PLANS, digest, read, validate_plan
from nomad_harness.trial_control import PUBLIC
from nomad_harness.valency import write


def decisions():
    return sorted(PLANS.glob('*/decisions/*.json'))


def test_all_cycle_plans_can_enter_the_supervisor_with_their_actual_limits():
    from interplane import route_review
    for path in PLANS.glob('*/plan.json'):
        plan = read(path)
        validate_plan(path.parent.name,plan)
        if plan['policy'].get('kind')==route_review.KIND:
            assert plan['limits']['additional_fits']==0 and 'experiments' not in plan['policy']
        elif plan['limits'].get('additional_fits')==0:
            assert all(v['limits']['max_fits']==0 for v in plan['policy']['experiments'].values())


def test_reconnecting_to_the_study_preserves_a_finished_predecessor():
    from nomad_harness.cycle import Cycle, WORK
    from nomad_harness.cycle_runner import completed_parent, targets
    checked = 0
    for path in PLANS.glob('*/plan.json'):
        parent = read(path)['policy'].get('predecessor')
        if not parent or not (WORK/parent/'state.json').is_file():
            continue
        cycle = Cycle(parent)
        if not any(row['event']=='complete' for row in cycle.state['events']):
            continue
        if cycle.limits_ok() or cycle.ready():
            continue
        before = digest(cycle.state)
        assert completed_parent(cycle)
        assert set(targets(cycle))<=cycle.state['successors'].keys()
        assert digest(cycle.state)==before
        # Withhold a genuine transition in memory. Reconnection must then
        # decline to treat the partial history as complete.
        cycle.state['successors'].pop(next(iter(cycle.state['decisions'])))
        assert not completed_parent(cycle)
        checked += 1
    if not checked:
        pytest.skip('Requires a completed predecessor outside its original budget window')


@pytest.mark.skipif(os.name!='nt',reason='Windows file sharing semantics')
def test_publish_preserves_a_complete_receipt_while_a_reader_holds_it(tmp_path):
    first,last = decisions()[0],decisions()[-1]
    prior,current = read(first),read(last)
    output = tmp_path/'decision.json'
    write(output,prior)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with output.open('rb') as held:
            published = pool.submit(write,output,current)
            deadline = time.monotonic()+2
            while not output.with_suffix('.pending').exists() and time.monotonic()<deadline:
                time.sleep(0.01)
            time.sleep(0.06)
            assert not published.done()
            assert held.read()==output.read_bytes() and read(output)==prior
        published.result(timeout=6)
    assert read(output)==current
    assert not output.with_suffix('.pending').exists()


@pytest.mark.parametrize('path',decisions(),ids=lambda p:p.stem)
def test_scored_decisions_bind_the_released_comparison(path):
    d = read(path)
    base,r = score_review.outcome(path.stem)
    assert digest(base)==d['registration']
    assert d['outcome']==r['result_digest']
    assert digest(d['decision'])==d['turn']['response_digest']
    packet,pointers = score_review.packet(path.stem,d['history'],d['options'])
    assert score_review.validate(packet,pointers,d['decision'])==d['evidence']
    assert base['design']['search'] not in score_review.request(packet)
    changed = deepcopy(d['decision'])
    changed['evidence'][0] = next(iter(d['evidence']))+' = -99'
    with pytest.raises(ValueError,match='inaccurate'):
        score_review.validate(packet,pointers,changed)


def test_repeats_keep_the_same_regions_and_change_every_training_draw():
    pairs = []
    for path in PUBLIC.glob('*/registration.json'):
        plan = read(path)
        design = plan['design']
        if 'repeat_of' in design:
            parent = read(PUBLIC/design['repeat_of']/'registration.json')
            assert plan['parent_registration']==digest(parent)
            pairs.append((parent,plan))
    for path in PLANS.glob('*/refinements/*/jobs.json'):
        a,b = read(path)['order']
        parent,plan = [read(PUBLIC/n/'registration.json') for n in (a,b)]
        assert parent['design']['assignment']==plan['design']['assignment']
        assert parent['design']['recipe']==plan['design']['recipe']
        pairs.append((parent,plan))
    assert pairs
    for parent,plan in pairs:
        design = plan['design']
        assert set(plan['inputs'])==set(parent['inputs'])
        assert design['arms']==parent['design']['arms']
        assert design['limits']==parent['design']['limits']
        assert design['seed_offset']!=parent['design']['seed_offset']
        for g,info in plan['inputs'].items():
            a,b = parent['inputs'][g]['receipt'],info['receipt']
            assert a['coordinate_digest']!=b['coordinate_digest']
            assert a['train_fields']==b['train_fields']
            assert set(a['fields'])==set(b['fields'])
