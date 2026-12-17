"""Exercise the published source audit on the actual lung annotations and investigator receipts."""
from copy import deepcopy

import pytest

from nomad_harness import reference_cycle as ref
from nomad_harness import prompt_design, prompt_trial
from nomad_harness.cycle import PLANS
from nomad_harness.research_map import research
from nomad_harness.trial_control import digest, read


@pytest.mark.parametrize('path',sorted(PLANS.glob('*/references/*/audit.json')))
def test_original_rules_and_actual_receipts(path):
    folder = path.parent
    root = folder.parent.parent
    plan = read(folder/'registration.json')
    spec,identity = ref.rules(root)
    assert plan['policy']==identity and plan['audit_sources']==ref.sources()
    assert plan['trigger']==ref.trigger(root,spec,plan['origins'])
    audit = read(path)
    assert digest(plan)==audit['registration']
    data = research()
    area, = [s for s in data['areas'] if s['id']==spec['area']]
    threads = {t['id']:t for t in area['threads']}
    assert len(threads['cofi']['observations']['rows'])==len(ref.MARKED)
    assert set(threads['cofi']['related'])>={'cofi-coarse','cofi-prompts','cofi-decoder'}
    assert not any('cofi' in r['trial'] for r in data['fixed_results']
                   if r['trial']==spec['reference'])
    fields = audit['fields']
    ref.validate_drawings(fields,spec['filters'])
    # There are true examples for which the documentation's AND would disagree with the code.
    axis = spec['filters']['minimum_axis']
    assert any(c['stage']=='survived' and min(c['height'],c['width'])<axis for r in fields.values()
               for c in r['components'])
    altered = deepcopy(fields)
    altered.pop(next(iter(altered)))
    with pytest.raises(ValueError,match='Incomplete'):
        ref.validate_drawings(altered,spec['filters'])
    altered = deepcopy(fields)
    next(iter(altered.values()))['components'][0]['stage'] = 'unknown'
    with pytest.raises(ValueError,match='component eligibility'):
        ref.validate_drawings(altered,spec['filters'])
    if (folder/'review.json').exists():
        reviewed = read(folder/'review.json')
        paper_ids = {s['id'] for s in reviewed['review']['screening']}
        literature = area['literature']
        original = spec['reference']
        queries = [q for q in literature['searches'] if q['round']==original]
        records = [read(folder/(q['id']+'.json')) for q in read(folder/'queries.json')]
        assert reviewed['searches']==[digest(record) for record in records]
        assert [q['digest'] for q in queries]==[record['response_digest'] for record in records]
        assert paper_ids=={k for q in queries for k in q['ids']}
        assert paper_ids=={p['id'] for p in literature['papers']
                           if any(row['round']==original for row in p['readings'])}
        # Later rounds can retain a different reading of a paper already in the library.
        assert {p['id'] for p in literature['papers']}=={
            k for q in literature['searches'] for k in q['ids']}
        assert set(reviewed['review']['sources'])<=paper_ids
        assert all(q['status']=='recorded' for q in area['literature']['searches'])
        assert reviewed['response_digest']==digest(reviewed['review'])
        assert reviewed['proposal']==digest(read(folder/'proposal.json'))
        assert len(reviewed['searches'])==spec['searches']
        assert digest(ref.brief(spec,plan,audit))==read(folder/'proposal.json')['packet']


@pytest.mark.parametrize('path',sorted(PLANS.glob('*/prompt-transfer.json')))
def test_three_image_transfer_preserves_the_group_barrier(path):
    root = path.parent
    d = prompt_design.design(root)
    seen = []
    assert d['review']==digest(read(root/'references/cofi/review.json'))
    assert d['folds']==prompt_design.folds(read(path)['support'])
    for group,fold in d['folds'].items():
        assert len(fold['train'])==len({ref.MARKED[f]['group'] for f in fold['train']})==3
        assert all(ref.MARKED[f]['group']!=group for f in fold['train'])
        assert all(ref.MARKED[f]['group']==group for f in fold['test'])
        assert set(fold['point_seeds'])==set(fold['test'])
        assert not set(fold['train'])&set(fold['test'])
        seen.extend(fold['test'])
    assert sorted(seen)==sorted(ref.MARKED)


@pytest.mark.parametrize('path',sorted(PLANS.glob('*/references/*/transfer.json')))
def test_bound_prompt_study_and_release(path):
    from nomad_harness.fixed_board import paired
    order = read(path)
    name = order['name']
    registration = prompt_trial.registration(name)
    assert digest(registration)==order['registration']
    data = research()
    topic, = [t for a in data['areas'] for t in a['threads'] if t['id']==name]
    assert topic['registration']['identity']==order['registration']
    rows = [r for r in data['fixed_results'] if r['trial']==name]
    if 'outcome' not in topic:
        assert not rows and not topic['effects']
        return
    result = topic['outcome']['results']
    assert len(rows)==1 and rows[0]['arm']==result['candidate']
    assert set(result['fields'])==set(ref.MARKED)
    for arm,summary in result['stage_scores'].items():
        assert paired(result['fields'],arm,result['reference'])==summary
    for f,row in result['fields'].items():
        s = row['stages']
        assert s['absent']+s['lost_area']+s['lost_extent']+s['retained']==s['sites']
        assert s['signed']['protected']['negative_rejected']==0
        assert s['signed']['source']['positive']==s['signed']['protected']['positive']
