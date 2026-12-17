"""Lock each censored acquisition and all orderings before evaluating any site."""
import json
from pathlib import Path

import numpy as np

from nomad_harness import data, encoder, five_models, grid_features, head_models, loss_fitting, methods, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source
from . import (context_projection as projection, context_ranking as ranking, selector_assessment as assessment,
               selector_design as design, selector_sources as sources, serial, transfer_heads)


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or design.authorized(PROGRAMS/slug(d['cycle']))!=d:
        raise ValueError('The design lost its signed decision')
    frozen = transfer_heads.bind(d['models'],{int(k):v for k,v in d['heads'].items()})
    panel = read(PUBLIC/d['source_trial']/'registration.json')
    if (frozen.identity['release']!=panel['outcome'] or digest(panel)!=d['panel']
            or frozen.identity['encoder']!=panel['encoder'] or sources.code()!=d['archive']):
        raise ValueError('Frozen models, depth comparison or archive changed')
    records = sources.published()
    for f,r in records.items():
        request = r['request']
        if (len(r['sites'])!=4 or len(r['footprint']['centres'])!=r['footprint']['eligible']
                or request['field']!=f or request['pitch'][0]!=request['pitch'][1]):
            raise ValueError('Require the original complete pool and four slots on each field')
        projection.held(frozen,request)
    modules = (projection,ranking,assessment,design,sources,serial,transfer_heads,encoder,five_models,
               grid_features,head_models,loss_fitting,methods,data)
    files = [Path(__file__),*(Path(m.__file__) for m in modules),sources.MICROSCOPY/'context_candidates.py',
             sources.MICROSCOPY/'images.py',sources.MICROSCOPY/'uv.lock',sources.ROOT/'uv.lock']
    code = {p.resolve().relative_to(sources.ROOT).as_posix():source(p) for p in files}
    reg = dict(design=d,protocol=source(folder/'protocol.md'),inputs=records,models=frozen.identity,
               controller=source(trial_control.__file__),sources=code,manifest=digest(data.MANIFEST))
    return reg,frozen


def predict(active,model,frozen,fold,f,out):
    reg = active.registration
    record = reg['inputs'][f]
    settings = active.design['settings']
    if record['request']['fold']!=fold:
        raise ValueError('An acquisition entered the wrong prediction job')
    def charge(seconds):
        active.ledger.event('isolated_cpu',dict(group=fold,field=f,arm='w',cpu=seconds))
    def progress(done,total):
        if done==total or done%settings['report_views']==0:
            print(f'  {f} excluding {fold}    {done}/{total} censored encoder views',flush=True)
    states = projection.held(frozen,record['request'])
    raster,sites,w = sources.candidates(record,charge)
    scores = projection.project(raster,record,model,states,batch=settings['view_batch'],progress=progress)
    scores['w'] = w
    rankings = ranking.rank(sites,record,scores)
    products = {}
    for arm in ranking.ARMS:
        path = out/(arm+'.npy')
        np.save(path,scores[arm],allow_pickle=False)
        products[path.name] = encoder.sha256(path)
    return dict(field=f,fold=fold,input=digest(record),model=digest(frozen.identity['folds'][fold]),
                sites=sites,rankings=rankings,products=products)


def verify(active,predictions):
    rows = {r['method']:r for r in active.ledger.rows('predict')}
    records = active.registration['inputs']
    if set(rows)!=set(records) or len(predictions)!=len(records):
        raise ValueError('Missing an acquisition before reveal')
    verified = {}
    for f,record in records.items():
        g = record['request']['fold']
        directory,packet = predictions[g,f]
        row = rows[f]
        receipt = json.loads(row['receipt'])
        if (row['state']!='committed' or row['fold']!=g or receipt['attempt']!=row['attempt']
                or receipt['result']!=packet or receipt['products']!=packet['products']
                or set(packet['products'])!={k+'.npy' for k in ranking.ARMS}
                or packet['field']!=f or packet['fold']!=g or packet['input']!=digest(record)
                or packet['model']!=digest(active.registration['models']['folds'][g])):
            raise ValueError('Unverified projection or score product for '+f)
        maps = {a:np.load(directory/(a+'.npy'),mmap_mode='r',allow_pickle=False) for a in ranking.ARMS}
        if ranking.rank(packet['sites'],record,maps)!=packet['rankings']:
            raise ValueError('Score maps disagree with the locked orderings')
        verified[f] = packet
    return verified


def execute(active,frozen):
    records = active.registration['inputs']
    model = None
    def inference(g,f,out):
        nonlocal model
        if model is None:
            model = encoder.load_encoder(frozen.encoder_path,frozen.encoder_digest)
        return predict(active,model,frozen,g,f,out)

    fields = [(r['request']['fold'],f) for f,r in records.items()]
    packets = verify(active,active.stage('predict',fields,inference))
    seal = digest(packets)

    def evaluate(g,f,out):
        if f not in data.MARKED or packets[f]['fold']!=g:
            raise ValueError('Invalid drawing assignment')
        return dict(seal=seal,observations=assessment.reveal(records[f],packets[f]))

    jobs = [(g,f) for g,f in fields if f in data.MARKED]
    measured = active.stage('evaluate',jobs,evaluate)
    samples = {}
    for g,f in jobs:
        item = measured[g,f][1]
        if item['seal']!=seal or active.replay and item!=evaluate(g,f,None):
            raise ValueError('Invalid ranking seal or native observations')
        samples[f] = item['observations']
    summary = assessment.summarize(packets,samples)
    for k in ('hits','slots','marked','pixels','pooled','region_mean','regions'):
        if summary['scores']['w'][k]!=active.design['baseline'][k]:
            raise ValueError('W outcomes differ from the archived comparison')
    return dict(summary=summary,prediction_met=summary['prediction_met'],predictions=packets,samples=samples,seal=seal)


def run(name,action):
    reg,frozen = setup(name)
    return loss_fitting.NumericTrial(name,reg).perform(action,lambda active:execute(active,frozen))
