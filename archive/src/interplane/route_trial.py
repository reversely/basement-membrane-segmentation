"""Seal every shared route before any drawing or marked chain enters a job."""
import gzip
import json
from pathlib import Path

import numpy as np

from nomad_harness import data, geometry, matrix_trial, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read, sha256, slug, source
from . import (curved_routes as routes, directional_gaps, evidence_design, internal_gaps,
               interruption_assessment, route_design as design, successor)


def bindings(d):
    reg,r = evidence_design.parent(d['source_trial'])
    prior,late = evidence_design.parent(reg['design']['source_trial'])
    inventory,archive = evidence_design.parent(d['inventory'])
    if (digest(reg)!=d['panel'] or digest(r)!=d['outcome'] or digest(inventory)!=d['registration']
            or digest(archive)!=d['result'] or digest(prior)!=reg['design']['panel']
            or digest(late)!=reg['design']['outcome'] or prior['inputs']!=reg['inputs']
            or not archive['confirmed'] or archive['missing']):
        raise ValueError('Changed projection, training panel or omission inventory')
    inputs = {}
    for f,entry in MARKED.items():
        g = entry['group']
        pred = r['predictions'][f]
        inputs[f] = {}
        for grid in GRIDS:
            row = r['evaluations'][f][grid]
            held = archive['coverage'][g]['evaluation'][f][grid]
            if (f not in reg['inputs'][g]['test'] or row['products']!=pred['products'][grid]
                    or row['inventory']['receipt']!=held['receipt'] or row['inventory']['result']!=d['result']
                    or held['threshold']!=late['calibration'][g]['late']['thresholds'][grid]
                    or held['threshold']!=row['calibration']['late']['threshold']
                    or held['pitch_nm']!=entry['image']['axis_i_step_nm']):
                raise ValueError('Different late map, cutoff or marked span source')
            inputs[f][grid] = dict(field=f,fold=g,grid=grid,prediction=digest(pred),
                map=row['products']['late']['map'],inventory=held['receipt'],
                threshold=held['threshold'],pitch_nm=held['pitch_nm'])
    return inputs,late


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d!=design.authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned route census')
    inputs,late = bindings(d)
    modules = (design,routes,directional_gaps,geometry,data,matrix_trial,interruption_assessment,
               internal_gaps,evidence_design,successor)
    files = [__file__,*(m.__file__ for m in modules)]
    reg = dict(design=d,inputs=inputs,manifest=digest(data.MANIFEST),protocol=source(folder/'protocol.md'),
               controller=source(trial_control.__file__),sources={Path(f).name:source(f) for f in files})
    return reg,late


def _save(out,row):
    path = out/'record.json.gz'
    raw = json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    blob = gzip.compress(raw,mtime=0)
    if not path.exists():
        path.write_bytes(blob)
    elif path.is_symlink() or path.read_bytes()!=blob:
        raise ValueError('Route replay changed the local record')
    return sha256(path)


def predict(entry,archive,out):
    f,g,grid = (entry[k] for k in ('field','fold','grid'))
    directory,packet = archive['predict',g,f]
    path = directory/(grid+'-late.npy')
    if digest(packet)!=entry['prediction'] or path.is_symlink() or sha256(path)!=entry['map']:
        raise ValueError('Different frozen prediction')
    pool = routes.geometry(np.load(path,mmap_mode='r',allow_pickle=False),entry['threshold'],
                           entry['pitch_nm'],field=f,fold=g,grid=grid)
    return dict(input=digest(entry),geometry=pool['receipt'],sha256=_save(out,pool),
                inventory=entry['inventory'],competing=pool['competing'])


def evaluate(entry,prediction,late,root,out,barrier):
    directory,packet = prediction
    path = directory/'record.json.gz'
    if path.is_symlink() or sha256(path)!=packet['sha256'] or digest(entry)!=packet['input']:
        raise ValueError('Different route census')
    pool = json.loads(gzip.decompress(path.read_bytes()))
    inventory,result = interruption_assessment._inventory(late,entry['field'],entry['grid'])
    if pool['receipt']!=packet['geometry'] or inventory['receipt']!=entry['inventory']:
        raise ValueError('Different route or omission records')
    ref = internal_gaps.reference(entry['field'],root)
    measured = routes.coverage(pool,ref,inventory)
    compact = {k:v for k,v in measured.items() if k not in ('receipt','contacts')}
    return directional_gaps._seal(dict(**compact,barrier=barrier,result=result,
                                      sha256=_save(out,measured),measurement=measured['receipt']))


def validate(r):
    summary = routes.summarize(r['evaluations'])
    if (set(r['predictions'])!=set(MARKED) or r['barrier']!=digest(r['predictions'])
            or summary!=r['summary'] or r['prediction_met']!=summary['eligible']):
        raise ValueError('Different decision or geometry barrier')
    for f,rows in r['predictions'].items():
        if set(rows)!=set(GRIDS):
            raise ValueError('Both acquisition grids required')
        for grid,p in rows.items():
            v = r['evaluations'][f][grid]
            if (v['barrier']!=r['barrier'] or any(v[k]!=p[k] for k in ('geometry','inventory','competing'))
                    or sum(v['budgets'].values())!=v['competing']
                    or not 0<=v['differential_sites']<=v['reached_sites']<=v['internal_sites']
                    or not 0<=v['differential_spans']<=v['reached_spans']<=v['spans']):
                raise ValueError('Unpaired coverage or invalid opportunity counts')
    return summary


def evidence(r):
    s = validate(r)
    keys = ('competing','max_added','spans','reached_spans','differential_spans','differential_sites','missed')
    return dict(eligible=s['eligible'],reason=s['reason'],
                grids={g:{k:v for k,v in row.items() if k!='receipts'} for g,row in s['grids'].items()},
                fields={f:{g:{k:v[k] for k in keys} for g,v in rows.items()}
                        for f,rows in r['evaluations'].items()})


def execute(active,late):
    d,inputs = active.design,active.registration['inputs']
    archive = matrix_trial.committed(d['source_trial'],{'predict'})
    jobs = [(e['fold'],f+'-'+grid) for f,rows in inputs.items() for grid,e in rows.items()]
    def entry(g,job):
        f,grid = job.split('-')
        e = inputs[f][grid]
        if e['fold']!=g:
            raise ValueError('Foreign prediction partition')
        return e
    def generate(g,job,out):
        return predict(entry(g,job),archive,out)
    predictions = active.stage('predict',jobs,generate)
    def collect(stage,worker):
        rows = {f:{} for f in MARKED}
        for g,job in jobs:
            directory,packet = stage[g,job]
            if active.replay and packet!=worker(g,job,directory):
                raise ValueError('Changed route replay')
            e = entry(g,job)
            rows[e['field']][e['grid']] = packet
        return rows
    packets = collect(predictions,generate)
    barrier = digest(packets)
    root = Path(read(PRIVATE.parent/slug(d['study'])/'config.json')['data_root'])
    def reveal(g,job,out):
        return evaluate(entry(g,job),predictions[g,job],late,root,out,barrier)
    evaluations = collect(active.stage('evaluate',jobs,reveal),reveal)
    summary = routes.summarize(evaluations)
    r = dict(predictions=packets,barrier=barrier,evaluations=evaluations,
             summary=summary,prediction_met=summary['eligible'])
    validate(r)
    return r


def run(name,action):
    reg,late = setup(name)
    return Trial(name,reg).perform(action,lambda active:execute(active,late))
