"""One reservation for a balanced training experiment, with separate held scoring."""
from contextlib import nullcontext
from pathlib import Path

from threadpoolctl import threadpool_limits

from nomad_harness import loss_fitting, tensor_boundary
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import (paired_assessment as assessment, paired_design as design, paired_heads,
               paired_pilot as pilot, paired_scoring as scoring, verified_panel)


def setup(name):
    root = PUBLIC/slug(name)
    d = read(root/'design.json')
    folder = PUBLIC.parent/'cycles'/slug(d['cycle'])
    q = design.trigger(folder)
    if name!=d['proposal'] or d!=design.design(folder,False,q):
        raise ValueError('The paired experiment lacks a matching authorization')
    previous,prior,context = verified_panel.load(d['source_trial'])
    p = d['pilot']
    rehearsal = checked_result(p['trial'],p['registration'])
    original = read(PUBLIC/p['trial']/'registration.json')
    sources = pilot.sources(previous)
    if (not rehearsal or rehearsal['result_digest']!=p['result'] or not rehearsal['results']['forecast']['eligible']
            or digest(original)!=p['registration'] or original['sources']!=sources
            or digest(previous)!=q['registration'] or digest(prior)!=q['result']):
        raise ValueError('Rehearsal, dependency or the measured panel changed')
    schedules = q['schedules']
    expected = pilot.expected(rehearsal['results']['verification'],schedules)
    sources[Path(__file__).name] = source(__file__)
    reg = dict(design=d,protocol=source(root/'protocol.md'),parent=digest(previous),outcome=digest(prior),
               sources=sources,inputs=previous['inputs'],encoder=previous['encoder'],recipe=previous['recipe'],
               pairing=q['paired'],schedules=schedules,expected=expected)
    return reg,previous,context


def train(active,data):
    reg = active.registration
    jobs = [(g,p+'-'+h) for g in GROUPS for p in assessment.PAIRS for h in scoring.SINGLES]
    if len(jobs)!=active.limits['max_fits']:
        raise ValueError('The entire pairing must be reserved at once')
    def request(g,method):
        pair,k = method.split('-')
        head = reg['pairing']['heads'][k]
        tag = head['schedule']
        return head['arm'],reg['schedules'][pair][tag],reg['expected'][g][pair][tag]
    def fit(g,method,out):
        arm,seed,proof = request(g,method)
        r = paired_heads.fit(data,g,arm,seed,out)
        if any(r[k]!=v for k,v in proof.items()):
            raise ValueError('New fit does not match the registered schedule')
        return r
    count = len(jobs)-sum(r['state']=='committed' for r in active.ledger.rows('fit'))
    with (tensor_boundary.provision(count) if count and not active.replay else nullcontext()) as invoke:
        data.invoke = invoke
        fits = active.stage('fit',jobs,fit)
    data.invoke = None
    heads = {}
    for g,method in jobs:
        pair,k = method.split('-')
        arm,seed,proof = request(g,method)
        path,receipt = fits[g,method]
        if any(receipt[t]!=v for t,v in proof.items()):
            raise ValueError('Different schedule in the restored state')
        head = paired_heads.restore(data,g,arm,seed,path,receipt)
        heads.setdefault((g,pair),{})[k] = head
    if len({h.receipt['fitted_state_hash'] for block in heads.values() for h in block.values()})!=len(jobs):
        raise ValueError('Repeated fitted classifier across schedule blocks')
    return heads


def sealed(active,data,heads):
    def calibrate(g,p,out):
        return scoring.calibrate(data,g,heads[g,p])
    cal = active.stage('calibrate',list(heads),calibrate)
    for (g,p),block in heads.items():
        item = cal[g,p][1]
        if (item['pair']!=p or item['fold']!=g or item['seeds']!=active.registration['schedules'][p]
                or item['heads']!={k:h.identity for k,h in block.items()}
                or set(item['training_features'])!=set(data.folds[g]['train'])):
            raise ValueError('Changed calibration block or training partition')
        scoring._check(item)
    tests = [(v['group'],p+'-'+f) for p in assessment.PAIRS for f,v in MARKED.items()]
    def predict(g,method,out):
        p,f = method.split('-')
        return scoring.predict(data,g,heads[g,p],cal[g,p][1],f,out)
    predictions = active.stage('predict',tests,predict)
    # Trial.stage validates every committed product, including each proposal and
    # each stored map. Bind every job to its own cutoff before any assessment.
    records = {p:{} for p in assessment.PAIRS}
    for g,method in tests:
        p,f = method.split('-')
        row = predictions[g,method][1]
        scoring._check(row)
        c = cal[g,p][1]
        if (row['role']!='evaluation' or row['field']!=f or row['calibration']!=digest(c)
                or any(c[k]!=row[k] for k in ('fold','pair','heads','seeds'))
                or any(row['arms'][a][k]!=v for a,r in c['arms'].items() for k,v in r.items())):
            raise ValueError('A sealed prediction is disconnected from training')
        records[p][f] = row['receipt']
    return predictions,records,digest(records),cal


def execute(active,previous,context):
    data = verified_panel.training(previous,context)
    data.active = active
    heads = train(active,data)
    predictions,records,seal,cal = sealed(active,data,heads)
    jobs = [(g,method+'-'+grid) for g,method in predictions for grid in GRIDS]
    def evaluate(g,method,out):
        p,f,grid = method.split('-')
        path,row = predictions[g,p+'-'+f]
        measurement = assessment.evaluate(data,g,f,grid,path,row,out)
        return dict(seal=seal,measurement=measurement)
    scored = active.stage('evaluate',jobs,evaluate)
    observations = {p:{f:{} for f in MARKED} for p in assessment.PAIRS}
    for g,method in jobs:
        p,f,grid = method.split('-')
        item = scored[g,method][1]
        r = item['measurement']
        if (item['seal']!=seal or r['prediction']!=records[p][f]
                or r['calibration']!=digest(cal[g,p][1]) or r['seeds']!=active.registration['schedules'][p]):
            raise ValueError('Evaluation does not match the full comparison lock')
        observations[p][f][grid] = r
    result = assessment.aggregate(observations)
    assessment.validate(observations,result)
    print('Paired effect',result['attribution'],'decision',result['decision'],flush=True)
    training = {p:{g:dict(calibration=cal[g,p][1],fits={k:h.receipt for k,h in heads[g,p].items()})
                   for g in GROUPS} for p in assessment.PAIRS}
    return dict(training=training,predictions=records,seal=seal,observations=observations,summary=result,
                prediction_met=result['decision']['supported'])


def run(name,action):
    with threadpool_limits(limits=2,user_api='blas'):
        reg,previous,context = setup(name)
        loss_fitting.NumericTrial(name,reg).perform(action,lambda active:execute(active,previous,context))
