"""Replay released investigator decisions and score receipts without starting another agent."""
from copy import deepcopy

import pytest

from nomad_harness import score_review
from nomad_harness.cycle import PLANS, digest, read
from nomad_harness.trial_control import PUBLIC


def decisions():
    return sorted(PLANS.glob('*/decisions/*.json'))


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
    for path in PUBLIC.glob('*-repeat/registration.json'):
        plan = read(path)
        design = plan['design']
        parent = read(PUBLIC/design['repeat_of']/'registration.json')
        assert plan['parent_registration']==digest(parent)
        assert design['arms']==parent['design']['arms']
        assert design['limits']==parent['design']['limits']
        assert design['seed_offset']!=parent['design']['seed_offset']
        for g,info in plan['inputs'].items():
            a,b = parent['inputs'][g]['receipt'],info['receipt']
            assert a['coordinate_digest']!=b['coordinate_digest']
            assert a['train_fields']==b['train_fields']
            assert set(a['fields'])==set(b['fields'])
