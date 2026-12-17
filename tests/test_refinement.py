"""Compare the spatial operators to independent arithmetic on real development fields."""
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import (contour_decisions as contour, encoder, fusion_features as fusion, grid_features,
                           matrix_trial, metrics, refinement_design as policy)
from nomad_harness.cycle import PLANS
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


def test_pair_authorization_and_fit_reservations_are_traceable():
    from nomad_harness import refinement_cycle
    from nomad_harness.research_map import research
    from nomad_harness.trial_control import digest
    data = research()
    topics = {t['id']:t for a in data['areas'] for t in a['threads']}
    for cycle in data['cycles']:
        total = 0
        for h in cycle['refinements']:
            q = h['screening']['question']
            if 'jobs' not in h:
                assert not q['eligible'] or 'assignment' not in h or h['assignment']['decision']['decision']=='defer'
                continue
            assert q['eligible']
            jobs = h['jobs']
            assert len(jobs['jobs'])==len(q['draws'])==2 and h['assignment']['decision']['decision']=='execute'
            assert jobs['assignment']==digest(h['assignment'])
            total += q['fits']
            for t,draw in zip(jobs['order'],q['draws'],strict=True):
                r = read(PUBLIC/t/'registration.json')
                assert jobs['jobs'][t]==digest(r)
                assert r['outcome']==draw['outcome'] and r['design']['seed_offset']==draw['draw']
                assert set(r['inputs'])==set(draw['changes']['parent']['regions'])
                assert topics[t]['entries'] and topics[t]['proposals']
            if 'decision' in h:
                releases = refinement_cycle.released(jobs)
                assert h['decision']['eligible']==all(r['results']['mask_gain'] for r in releases.values())
        if total:
            assert total<=policy.rules(PLANS/cycle['id'])[0]['max_fits']


def screens():
    for p in sorted(PLANS.glob('*/refinements.json')):
        for v in sorted((p.parent/'reviews').glob('*.json')):
            d = read(PUBLIC/v.stem/'design.json')
            if read(v)['review']['action']=='propose' and 'repeat_of' in d:
                yield policy.screen(p.parent,v.stem)


def test_eligibility_replays_the_two_real_draws():
    for q in screens():
        if not q['eligible']:
            assert q['fits']==0 and q['reason']
            continue
        region = q['region']
        recipe = q['recipe']
        assert len({r['draw'] for r in q['draws']})==2
        for r in q['draws']:
            assert min(v['delta']['dice'] for v in r['changes'].values())>0
            loss = r['changes'][recipe['regional_control']]['regions'][region]
            assert loss['recall']<0 and loss['dice']<0
            for f in q['fields']:
                assert MARKED[f]['group']==region
                assert r['changes'][recipe['field_control']]['fields'][f]<0
        assert q['fits']==2*len(q['draws'][0]['changes']['parent']['regions'])*recipe['new_fits_per_fold']


def test_common_transfer_receipts_only_use_complete_paired_scores():
    from nomad_harness import refinement_cycle, spatial_design
    for path in PLANS.glob('*/refinements/*/jobs.json'):
        root = path.parents[2]
        p,_ = spatial_design.rules(root)
        jobs = read(path)
        releases = refinement_cycle.released(jobs)
        if not releases:
            assert not (root/'spatial'/path.parent.name/'job.json').exists()
            continue
        if (path.parent/'decision.json').exists():
            s = spatial_design.screen(root,path.parent.name)
            assert s['eligible']==all(min(r['results']['gains'].values())>0 for r in releases.values())
            if s['eligible']:
                d = spatial_design.design(root,s)
                assert d['limits']['max_fits']<=p['max_fits']
                assert {'archive','linear'}<set(d['controls'])
            else:
                with pytest.raises(ValueError,match='Not eligible'):
                    spatial_design.design(root,s)


@pytest.mark.parametrize('factor',['depth','head'])
def test_spatial_transfer_binds_both_grids_and_all_real_single_factor_fits(factor):
    from nomad_harness import spatial_trial, five_trial
    q = next(v for v in screens() if v['eligible'] and v['family']==factor)
    parent = 'five-'+q['base']
    if not (PRIVATE/parent/'ledger.sqlite').exists():
        pytest.skip('Private common parent unavailable')
    base,root,config,benchmark,_ = five_trial.setup(parent)
    job = read(PLANS/base['cycle']/'refinements'/q['parent']/'jobs.json')
    locked = read(PUBLIC/job['order'][0]/'design.json')
    reader = spatial_trial.Fixed(locked,base,root,config,benchmark)
    for g,f in reader.jobs:
        for a in base['arms']:
            path,r = reader.archive['predict',g,a+'-'+f]
            for grid in five_trial.GRIDS:
                values = np.load(path/(grid+'.npy'),mmap_mode='r',allow_pickle=False)
                reader.verify_source(g,f,a,grid,values,r['thresholds'][grid])


def context(kind):
    q = next(item for item in screens() if item['eligible'] and item['family']==kind)
    parent = q['base']
    d = read(PUBLIC/parent/'design.json')
    path = ROOT/'.nomad'/d['study']/'config.json'
    if not path.is_file() or not (PRIVATE/parent/'ledger.sqlite').is_file():
        pytest.skip('Private development fields unavailable')
    return q,d,read(path)


def test_paired_cutoffs_count_whole_native_fields_without_splitting_ties():
    q,d,config = context('head')
    parent = matrix_trial.committed(q['base'],{'predict'})
    g = next(k for k in q['draws'][0]['changes']['parent']['regions'] if k!=q['region'])
    f = next(k for k in MARKED if MARKED[k]['group']==g)
    path,r = parent['predict',g,'identity-'+f]
    scores = {f:np.load(path/'score.npy',allow_pickle=False)}
    masks = {f:study_field(f,Path(config['data_root']))[1]}
    cutoff = r['threshold']
    actual = contour.calibrate(scores,masks,cutoff,q['recipe'])
    v = actual['rules']
    assert v['global']['recall']>=v['original']['recall']-1e-12
    assert v['global']['dice']>=v['original']['dice']-1e-12
    for k in ('shuffled','contour'):
        assert v[k]['dice']>=v['global']['dice']-1e-12
        assert v[k]['inner']<=v[k]['outer']
        assert v[k]['recall']>=v['original']['recall']-1e-12
    pair = fusion.sweep(scores,masks,actual['target'])
    assert pair['original']['threshold']==metrics.calibrate(scores,masks,{f:g})
    assert abs(pair['residual'])<1e-12


def test_local_vector_contrast_matches_bilinear_neighbors_on_real_tokens():
    q,d,config = context('depth')
    f = next(k for k,v in MARKED.items() if v['group'] not in (d['search'],q['region']))
    image = study_field(f,Path(config['data_root']))[0]
    tokens,_ = encoder.open_cache(config['encoder_cache'],image,config['encoder_identity'])
    actual = fusion.contrast(tokens,image.shape)
    origins = {p:i for i,p in enumerate(encoder.tile_origins(image.shape))}
    pitch = grid_features.TOKEN
    def vector(y,x):
        y,x = (n-1-abs(abs(i)-(n-1)) for i,n in zip((y,x),image.shape))
        cy,cx = y%encoder.CORE,x%encoder.CORE
        grid = tokens[origins[y-cy,x-cx]].astype(np.float64)
        u,v = [(k+encoder.HALO+.5)/pitch-.5-encoder.RECIPE['token_crop'][0] for k in (cy,cx)]
        i,j = int(u),int(v)
        return sum(grid[:,i+a,j+b]*(1-abs(u-i-a))*(1-abs(v-j-b)) for a in (0,1) for b in (0,1))
    for y in (0,pitch//2,encoder.CORE-1,encoder.CORE,image.shape[0]-1):
        for x in (pitch//2-1,pitch,encoder.CORE,2*encoder.CORE-1,image.shape[1]-1):
            neighbors = [vector(y+i,x+j) for i in range(-1,2) for j in range(-1,2) if i or j]
            expected = np.linalg.norm(vector(y,x)-np.mean(neighbors,axis=0))
            assert actual[y,x]==pytest.approx(expected,abs=1e-10)
