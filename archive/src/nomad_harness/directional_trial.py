"""Ledger-backed native-grid localization on two frozen training draws."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import (directional_design as design, directional_maps as maps, directional_measure as measure,
               directional_scores, directional_sources, evidence, trial_control)
from .data import study_field
from .trial_control import PUBLIC, digest, read, sha256, slug, source


def setup(name):
    directory = PUBLIC/slug(name)
    d = read(directory/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if d['proposal'] != name or d != design.design(root) or d['limits']['max_fits']:
        raise ValueError('Unregistered spatial test or extra fit')
    draws = directional_sources.open_pair()
    inputs = {k:draw.record for k,draw in draws.items()}
    if {k:v['receipt_digest'] for k,v in inputs.items()} != read(root/'assignment.json')['sources']:
        raise ValueError('Frozen input receipts differ from the admission packet')
    names = [s['trial'] for s in d['draws']]
    if list(draws) != names or any(any(inputs[v['trial']][k] != v[k] for k in ('registration','outcome'))
                                  or inputs[v['trial']]['seed_offset'] != v['draw'] for v in d['draws']):
        raise ValueError('Changed reference pair')
    modules = ('directional_design','directional_sources','directional_filter','directional_maps',
               'directional_measure','directional_scores','directional_trial','secondary_fusion',
               'depth_trial','data','encoder','methods','evidence','geometry','comparisons','model_state')
    sources = dict(read(PUBLIC/names[0]/'registration.json')['sources'])
    sources.update({m+'.py':source(Path(__file__).with_name(m+'.py')) for m in modules})
    return (dict(design=d, inputs=inputs, controller=source(trial_control.__file__),
                 protocol=source(directory/'protocol.md'), sources=sources), draws)


def evaluate(d, draw, g, f, directory, applied, truth, ref, baseline):
    native, matched = {}, {}
    for arm in d['arms']:
        if arm in directional_sources.ARMS:
            score = draw.reference(g,f,arm)
        else:
            product = applied['products'][arm]
            path = directory/(draw.name+'-'+arm+'.npy')
            if (product['file'] != path.name or path.is_symlink() or sha256(path) != product['sha256']):
                raise ValueError('Changed transformed product for '+arm)
            score = np.load(path,mmap_mode='r',allow_pickle=False)
        if score.dtype != np.float32 or score.shape != truth.shape:
            raise ValueError('Expected native float32 predictions')
        native[arm] = measure.deployed(score,truth,ref,applied['thresholds'][arm])
        if arm in directional_sources.ARMS:
            if (applied['thresholds'][arm] != baseline['thresholds'][arm]
                    or any(native[arm][k] != baseline['metrics'][arm]['whole'][k]
                           for k in ('intersection','predicted','painted'))):
                raise ValueError('Changed frozen reference on '+f)
        elif native[arm]['threshold'] != native[d['reference']]['threshold']:
            raise ValueError('A transformed map used a different operating cutoff')
        matched[arm] = measure.matched(score,truth,ref,d['policy']['target'])
    primary = d['primary']
    return dict(deployed=native, matched={a:v[0] for a,v in matched.items()},
                shared={a:measure.shared(v,matched[primary]) for a,v in matched.items() if a!=primary},
                prediction=digest(applied))


def pipeline(active, draws):
    d = active.design
    first = next(iter(draws.values()))
    if any(v.folds != first.folds or v.search != d['search'] for v in draws.values()):
        raise ValueError('Unpaired validation partitions')
    groups = sorted(first.folds)
    p = d['policy']
    def calibrate(group, name, directory):
        return maps.calibrate(draws[name],group,p['target'],p['strengths'])
    calibrated = active.stage('calibrate',[(g,k) for g in groups for k in draws],calibrate)
    locks = {k:v[1] for k,v in calibrated.items()}
    training = {name:{g:locks[g,name] for g in groups} for name in draws}
    unresolved = [dict(region=g,trial=name) for (g,name),v in sorted(locks.items()) if v['selection'] is None]
    if unresolved:
        return dict(training=training, unresolved=unresolved, fields={}, draws={}, available=False,
                    prediction_met=None, consistent=None, eligible=False)

    targets = [(g,f) for g in groups for f in first.folds[g]]
    def predict(g, f, out):
        return maps.predict(draws,g,f,locks,out)
    predictions = active.stage('predict',targets,predict)
    for (g,f),(_,values) in predictions.items():
        if (set(values) != set(draws) or any(v['lock'] != digest(locks[g,k])
                or v['source']['field'] != f or v['source']['source'] != draws[k].record['receipt_digest']
                or v['selection'] != locks[g,k]['selection'] for k,v in values.items())):
            raise ValueError('Unbound prediction or changed training selection')

    originals = {k:read(PUBLIC/k/'results.json')['results']['fields'] for k in draws}
    def observe(g, f, out):
        path, applied = predictions[g,f]
        image, truth, pitch = study_field(f,Path(first.config['data_root']))
        ref = evidence.reference(image,truth,pitch)
        return {k:evaluate(d,draw,g,f,path,applied[k],truth,ref,originals[k][f]) for k,draw in draws.items()}
    evaluations = active.stage('evaluate',targets,observe)
    fields = {f:evaluations[g,f][1] for g,f in targets}
    if any(fields[f][k]['prediction'] != digest(predictions[g,f][1][k]) for g,f in targets for k in draws):
        raise ValueError('Mixed prediction and measurement receipts')
    return dict(training=training,unresolved=[],fields=fields,**directional_scores.summarize(d,fields))


def run(name,action):
    with threadpool_limits(limits=2,user_api='blas'):
        registration, draws = setup(name)
        trial_control.Trial(name,registration).perform(action,lambda active:pipeline(active,draws))
