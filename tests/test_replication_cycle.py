"""Replay the actual signed site-control investigation and its five-draw registration."""
import pytest

from nomad_harness import replication_design as design
from nomad_harness.cycle import PLANS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.research_map import research
from nomad_harness.trial_control import PUBLIC, digest, read, source


ROOT = PLANS/'paired-draws'


def test_allocation_is_authorized_by_released_measurements_and_a_complete_review():
    question, review = design.authority(ROOT)
    plan, identity = design.rules(ROOT)
    reg = read(ROOT/'registrations.json')
    assert question['eligible'] and question['request']['action'] == 'propose'
    assert question['policy'] == identity
    assert reg['review'] == digest(review) and review['review']['action'] == 'compare'
    assert review['review']['sources'] and len(review['searches']) == plan['limits']['searches']
    assert reg['schedule'] == design.draws(plan,question['registration'])
    prior = read(PUBLIC/question['parent']/'results.json')['results']
    effect = question['findings']['overlap']
    assert effect['omissions'] == prior['omissions']['overlap']
    assert effect['omissions']['region_mean'] < 0 < effect['omissions']['regions']['T40']
    assert effect['scores']['delta']['dice'] > 0
    assert reg['fits'] == plan['limits']['additional_fits'] == 4*len(reg['schedule'])*len(GROUPS)
    seeds = set()
    for i,draw in enumerate(reg['schedule'],1):
        d = design.design(ROOT,i)
        folder = PUBLIC/d['proposal']
        registration = read(folder/'registration.json')
        assert reg['jobs'][d['proposal']] == digest(registration)
        assert registration['design'] == read(folder/'design.json') == d
        assert registration['protocol'] == source(folder/'protocol.md')
        assert d['draw'] == draw and d['schedule'] == digest(reg['schedule'])
        assert d['limits']['max_fits'] == 4 * len(GROUPS)
        seeds.add(draw['initialization'])
        for f in MARKED:
            for key in ('foreground','offset'):
                seeds.add(draw[key]+int(f[1:]))
    assert len(seeds) == len(reg['schedule']) * (1+2*len(MARKED))
    with pytest.raises(ValueError,match='Unapproved'):
        design.design(ROOT,1+len(reg['schedule']))


def test_every_draw_has_a_registered_thread_and_cannot_win_the_fixed_leaderboard():
    data = research()
    reg = read(ROOT/'registrations.json')
    topics = {t['id']:t for area in data['areas'] for t in area['threads']}
    block = set(reg['jobs'])
    assert block <= set(topics[ROOT.name]['related'])
    entry = next(e for e in data['entries'] if e['slug']==ROOT.name+'-registration')
    assert set(entry['runs']) == block and block <= set(entry['threads'])
    assert not block.intersection(r['trial'] for r in data['fixed_results'])
    for name in block:
        assert entry['slug'] in topics[name]['entries']
        assert topics[name]['registration']['identity'] == reg['jobs'][name]
    if any(not (PUBLIC/n/'results.json').exists() for n in block):
        with pytest.raises(FileNotFoundError):
            design.summarize(ROOT)
        assert 'observations' not in topics[ROOT.name]
    else:
        result = design.summarize(ROOT)
        assert len(result['draws']) == len(block)
        if (ROOT/'summary.json').exists():
            assert result == read(ROOT/'summary.json')['results']
