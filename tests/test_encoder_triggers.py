"""Replay real inner studies with no encoder extraction, fitting or dispatch."""
from pathlib import Path
import sqlite3
from statistics import mean

import numpy as np
import pytest

from nomad_harness import encoder_triggers as policy, evidence, grid_evaluation, review_triggers
from nomad_harness.data import GROUPS, ROOT, study_field
from nomad_harness.trial_control import digest, read, sha256


ARCHIVE = ROOT/'artifacts'/'reports'/'inner01'
LOCAL = ROOT/'.nomad'/'inner01'


@pytest.fixture(scope='module')
def records():
    reports = {k:read(ARCHIVE/(k+'-evidence.json')) for k in ('mechanisms','controls','review','retrieval','grid')}
    reports['native'] = read(ARCHIVE/'inner-receipts.json')
    return reports


def inputs(records,search):
    mechanism = records['mechanisms'][search+'.json']
    reviews = {}
    for g,group in mechanism['fields'].items():
        reviews[g] = {}
        for f,values in group.items():
            items = reviews[g][f] = {}
            for m in policy.METHODS:
                path = f'{search}/{g}/{m}/{f}.json'
                work = dict(records['review'][path],**records['retrieval'][path])
                items[m] = review_triggers.observe(search,g,f,m,dict(values[m],**values[m]['0.02']),work)
    native = {key:v for key,v in records['native'].items() if key.startswith('inner/'+search+'/')}
    return dict(mechanism=mechanism,native=native,reviews=reviews,controls=records['controls'][search+'.json'])


def test_each_private_alignment_replays_the_real_q10_and_route_reversals(records):
    for search in GROUPS:
        data = inputs(records,search)
        decision = policy.eligibility(search,**data)
        prior = records['grid'][search+'.plan.json']
        assert decision['grid']==prior['grid'] and decision['expansion']==prior['expansion']
        assert not decision['refit_expansion'] and decision['training']['N']['new_fits']==0
        assert decision['receipt']==digest({k:v for k,v in decision.items() if k!='receipt'})
        assert set(decision['folds'])==set(GROUPS)-{search}
        for g,record in decision['regions'].items():
            for k,val in prior['regions'][g].items():
                assert record[k]==val
            for pair,row in record['geometry'].items():
                old = data['mechanism']['evidence'][pair]['regions'][g]
                assert all(row['delta'][k]==old[k] for k in ('P','chord_P',*policy.ROUTE_CHECKS))
            for f in record['fields']:
                assert 'middle_recovery' in decision['missing'][f]
                source = data['controls']['fields'][g][f]
                methods = decision['fields'][g][f]['methods']
                for m in ('shift_E','roll_W+E','roll_W','roll_E'):
                    assert methods[m]==source[m]
                for m in policy.METHODS:
                    assert methods[m]['source']['receipt_hash']==prior['fields'][g][f][m]['review']
        if search=='T01':
            assert decision['regions']['T40']['losses']==['Q10']
            assert decision['regions']['T40']['responses']==dict(R='removed',F='removed')
            assert decision['grid']==['T40']
            data.pop('controls')
            pending = policy.eligibility(search,**data)
            assert pending['regions']['T40']['responses']==dict(R='unavailable',F='unavailable')
            assert pending['pending_displacement']==['T40']
            assert not pending['grid'] and not pending['expansion']
        if search=='T28':
            region = decision['regions']['T40']
            assert region['losses']==['P']
            assert region['geometry']['W+E vs W']['status']=='geometry-dependent'
            assert region['alignment']['F']['displaced_vs_W']<0


def test_foreign_controls_or_incomplete_receipts_cannot_open_a_branch(records):
    search = 'T28'
    data = inputs(records,search)
    controls = data.pop('controls')
    with pytest.raises(ValueError,match='rolled encoder'):
        policy.eligibility(search,**data,controls=records['controls']['T01.json'])
    data['reviews']['T40'].pop('T44')
    with pytest.raises(ValueError,match='partition'):
        policy.eligibility(search,**data,controls=controls)


@pytest.mark.parametrize('search',['T01','T28'])
def test_held_out_grid_replay_binds_tokens_heads_and_geometry_before_overlap(records,search):
    if not (LOCAL/'ledger.sqlite').is_file():
        pytest.skip('Private development ledger and token caches are required')
    config = read(LOCAL/'config.json')
    data = inputs(records,search)
    result = records['grid'][search+'/results.json']
    routes,partitions,tokens,jobs = {},{},{},{}
    db = sqlite3.connect((LOCAL/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        for g,rows in data['mechanism']['fields'].items():
            native = db.execute("SELECT * FROM jobs WHERE phase='inner' AND search=? AND fold=? AND seed_offset=0",
                                (search,g))
            jobs[g] = {r['method']:r for r in native if r['method'] in policy.METHODS}
            routes[g],partitions[g],tokens[g] = {},{},{}
            for f,measured in rows.items():
                image,truth,pitch = study_field(f,Path(config['data_root']))
                ref = evidence.reference(image,truth,pitch)
                scores = {}
                for m in policy.METHODS:
                    path = LOCAL/'objects'/(measured[m]['score_hash']+'.npz')
                    assert sha256(path)==jobs[g][m]['artifact_hash']
                    with np.load(path,allow_pickle=False) as maps:
                        scores[m] = maps[f]
                    key = f'{search}/{g}/{m}/{f}.json'
                    data['reviews'][g][f][m] = dict(work=read(LOCAL/'review'/key),
                                                   retrieval=records['retrieval'][key])
                routes[g][f] = policy.observe_routes(search,g,f,truth=truth,ref=ref,scores=scores,
                                                     measurements=measured)
                if f=='T46':
                    path = LOCAL/'objects'/(measured['L']['score_hash']+'.npz')
                    assert sha256(path)==measured['L']['score_hash']
                    with np.load(path,allow_pickle=False) as maps:
                        original = dict(L=maps[f],W=scores['W'])
                    native_pair = policy.observe_routes(search,g,f,truth=truth,ref=ref,scores=original,
                                                        measurements=measured,methods=('W','L'))
                    assert native_pair['arms']['W']==routes[g][f]['arms']['W']
                    assert native_pair['partition']==routes[g][f]['partition']
                partitions[g][f] = routes[g][f]['partition']
                tokens[g][f] = grid_evaluation.token_sources(LOCAL,config,f)
    finally:
        db.close()
    decision = policy.eligibility(search,**data,routes=routes)
    geometry = decision['regions']['T40']['geometry']['W+E vs W']
    assert geometry['delta']['middle_recovery'] is not None
    assert geometry['delta']['chord_recovery'] is not None
    for key in ('middle_recovery','chord_recovery','middle_minus_chord'):
        assert geometry['delta'][key]==mean(r['effects']['W+E vs W'][key] for r in decision['fields']['T40'].values())
    follow = policy.follow_up(decision,fields=result['fields'],tokens=tokens,partitions=partitions,jobs=jobs)
    assert follow['regions']==result['evidence']['regions']
    assert follow['actions']==result['evidence']['actions']
    assert follow['questions']==({'overlap':['T32']} if search=='T28' else {})
    for key in ('W+E@7 vs W+E','W+E@14 vs W+E'):
        measured = mean(r['effects'][key]['seam']['P'] for r in follow['inputs']['T32'].values())
        assert measured==follow['regions']['T32']['comparisons'][key]['seam']['P']
    assert follow['stride']==112 and follow['offset']==7 and follow['new_fits']==0
    tokens['T40']['T44'],tokens['T40']['T46'] = tokens['T40']['T46'],tokens['T40']['T44']
    with pytest.raises(ValueError,match='token'):
        policy.follow_up(decision,fields=result['fields'],tokens=tokens,partitions=partitions,jobs=jobs)
