"""Reproduce genuine W-selected opportunities without loading a drawing."""
from hashlib import sha256
import numpy as np
import pytest

from interplane import (context_projection, context_ranking as ranking, selector_assessment,
                        selector_design, selector_sources as sources, transfer_heads)
from nomad_harness.data import MANIFEST, MARKED, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC
from nomad_harness.trial_control import read


def test_registered_microscopy_bytes_and_public_selection_ancestry():
    binding = sources.code()
    initial,followup = read(sources.RELEASE),read(sources.REPLAY)
    assert binding['study']==followup['plan']['parent']==initial['study']
    assert binding['operators']=={k:followup['plan']['code'][k] for k in binding['operators']}
    assert initial['plan']['W']==followup['plan']['W']==binding['weights']
    assert initial['replayed']==len(initial['outcomes']['cases'])
    for k,packet in initial['packets'].items():
        assert packet['site_selection']==followup['packets'][k]['site_selection']
        assert initial['plan']['input_arrays'][k]==followup['plan']['input_arrays'][k]
    def sites(study):
        return [(row['id'],row['field'],row['group'],row['origin'],row['scores'].get('image'))
                for row in study['outcomes']['cases']]
    assert sites(initial)==sites(followup)


def test_full_pool_reproduces_the_original_censored_coordinates_and_flank_strengths():
    root = sources.locations()['microscopy']
    release = read(sources.RELEASE)
    if not (root/release['archive']['name']).is_file() or not (root/'arrays').is_dir():
        pytest.skip('Needs the released microscopy archive and original acquisition arrays')
    sources_by_field = sources.published()
    assert set(sources_by_field)==set(MANIFEST['fields'])
    total = 0
    for f,record in sources_by_field.items():
        image,sites,w = sources.candidates(record)
        foot = record['footprint']
        print(f,len(sites),'eligible bands,',len(record['sites']),'exactly reproduced',flush=True)
        assert sites[:foot['selected']]==record['sites'] and len(sites)==foot['eligible']
        total += foot['selected']
        assert sha256(image).hexdigest()==foot['censored']
        assert not image.flags.writeable and not w.flags.writeable
        for s in sites:
            assert not set(np.array(s['rows'])[s['stations']]).intersection(foot['withheld'])
        values = {ranking.key(s):ranking.strength(w,s,record) for s in sites}
        assert [values[ranking.key(s)]['strength'] for s in sites]==[s['strength'] for s in sites]
        assert ranking.order(sites,values,foot['selected'])['order']==list(map(ranking.key,sites))
    assert total==release['replayed']


def test_native_field_reader_recovers_the_previous_reveal_on_only_its_published_slots():
    paths = sources.locations()
    original = read(sources.RELEASE)
    if (not (paths['microscopy']/original['archive']['name']).is_file()
            or not all((paths['data']/d['drawing']['path']).is_file() for d in MARKED.values())):
        pytest.skip('Requires the original archive and drawn native TEM fields')
    records = sources.published()
    for f in MARKED:
        _,drawing,pitch = study_field(f,paths['data'])
        prior = [r for r in original['outcomes']['cases'] if r['field']==f]
        req = records[f]['request']
        for site,case in zip(records[f]['sites'],prior,strict=True):
            observation = selector_assessment.sample(site,pitch,req['stations'],drawing)
            assert observation['origin']==case['origin']
            assert all(observation[k]==case['scores']['image'][k] for k in ('pixels','marked'))
    base = selector_design.baseline()
    assert base['hits']/base['slots']==base['pooled']
    assert (base['marked'],base['pixels'])==(521,15660)


def test_projection_gets_only_the_group_excluded_states_for_acquisitions_and_repeats():
    parent = read(PUBLIC/'five-split-depth'/'registration.json')
    d = parent['design']
    if not (PRIVATE/d['source_trial']/'ledger.sqlite').exists():
        pytest.skip('Needs the genuine local model receipts')
    frozen = transfer_heads.bind(d['source_trial'],{6:d['baseline'],12:d['alternate']})
    assert frozen.identity['release']==parent['outcome'] and frozen.identity['encoder']==parent['encoder']
    plan = read(sources.RELEASE)['plan']
    for field,group in plan['group'].items():
        heads = context_projection.held(frozen,dict(field=field,fold=group))
        assert set(heads)=={6,12} and all(s is frozen.states[b][group] for b,s in heads.items())
        for state in heads.values():
            assert context_projection._head(state)[2] is state
        with pytest.raises(ValueError,match='held group'):
            context_projection.held(frozen,dict(field=field,fold=next(g for g in parent['inputs'] if g!=group)))
