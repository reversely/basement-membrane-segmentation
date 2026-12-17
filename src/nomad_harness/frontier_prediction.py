"""Use each fold's own training drawings for calibration. Never select a depth on an evaluation field."""
from pathlib import Path

import numpy as np

from . import (fit_trial, five_models, frontier_fitting, frontier_models, matched_rate, metrics, trial_measure)
from .data import MARKED, study_field
from .five_trial import GRIDS
from .trial_control import digest


def source(data,g,arm,f,training):
    r = data.parent['fits'][g][arm]
    if training:
        return data.model.scores(g,r['variant'],f,True)
    if f not in r['validation_fields'] or MARKED[f]['group']!=g:
        raise ValueError('Unregistered control prediction')
    path,p = data.committed['predict',g,arm+'-'+f]
    if any(p[k]!=v for k,v in r['calibration'].items()):
        raise ValueError('Different control prediction or calibration')
    return {k:np.load(path/(k+'.npy'),allow_pickle=False) for k in GRIDS},p['features'],None


def late_state(data,g):
    return {a:data.parent['fits'][g][a]['fitted_state_hash'] for a in (data.primary,data.other)}


def both(data,g,arm,f,training):
    if (f not in data.folds[g]['train' if training else 'test'] or (MARKED[f]['group']==g)==training):
        raise ValueError('Field belongs to a different partition')
    if arm=='late':
        a,b = (source(data,g,k,f,training) for k in (data.primary,data.other))
        return ({k:(a[0][k]+b[0][k])/2 for k in GRIDS},
                dict(depth=a[1],original=b[1]),dict(depth=a[2],original=b[2]))
    path,fit = data.fits[g,arm]
    model = frontier_fitting.restore(path,fit)
    routing = fit['model']['routing']
    image,pitch = trial_measure.clean(data.config,f)
    depth,dense,h = data.model.depth(f)
    tokens,features = None,dict(depth=h)
    if routing!='single':
        a,b,hashes = five_models.features(data.config,f,image)
        features.update(hashes)
        tokens = a,b
    maps = frontier_models.both(image,pitch,tokens,(depth,dense),model,routing,data.config['stride'])
    error = None
    if training:
        registered = fit['inputs'][f]
        if h!=registered['depth'] or (tokens and features['original']!=registered['original']):
            raise ValueError('Training tokens changed')
        with np.load(data.model.inputs[g,f][0]/'rows.npz',allow_pickle=False) as batch:
            x,other = batch['depth'],None
            if routing in frontier_fitting.PAIRED:
                other = batch['original']
            if routing=='early':
                x = frontier_fitting.average(x,batch['original'])
            expected = frontier_models.logits(model,routing,x,other)
            actual = maps['original'].ravel()[batch['indices']]
        if not np.allclose(actual,expected,atol=2e-5,rtol=2e-5):
            raise ValueError('Dense logits disagree with the corresponding training rows')
        error = float(np.max(np.abs(expected-actual)))
    return maps,features,error


def references(data,g,kind):
    if kind!='incumbent':
        raise ValueError('Unregistered calibration reference')
    baseline = data.parent['fits'][g][data.primary]
    fields = data.folds[g]['train']
    masks,groups,errors = {},{},{}
    scores = {k:{} for k in GRIDS}
    for f in fields:
        fit_trial.progress('Verifying incumbent training projections on '+f)
        maps,_,errors[f] = source(data,g,data.primary,f,True)
        _,masks[f],_ = study_field(f,Path(data.config['data_root']))
        groups[f] = MARKED[f]['group']
        for grid in GRIDS:
            scores[grid][f] = maps[grid]
    thresholds = {grid:metrics.calibrate(scores[grid],masks,groups) for grid in GRIDS}
    record = dict(thresholds=thresholds,projection_errors=errors,fitted_state_hash=baseline['fitted_state_hash'])
    if record!=baseline['calibration']:
        raise ValueError('Active training cutoffs or projection checks failed to reproduce')
    return dict(**record,training={k:matched_rate.at_cutoff(scores[k],masks,groups,thresholds[k]) for k in GRIDS})


def identity(data,g,arm):
    return digest(late_state(data,g)) if arm=='late' else data.fits[g,arm][1]['fitted_state_hash']


def calibrate(data,g,arm):
    groups,masks,errors,training,matched,thresholds = {},{},{},{},{},{}
    scores = {k:{} for k in GRIDS}
    for f in data.folds[g]['train']:
        fit_trial.progress('Calibrating '+arm+' on '+f)
        maps,_,errors[f] = both(data,g,arm,f,True)
        _,masks[f],_ = study_field(f,Path(data.config['data_root']))
        groups[f] = MARKED[f]['group']
        for grid in GRIDS:
            scores[grid][f] = maps[grid]
    base = data.target[g,'incumbent'][1]
    for grid in GRIDS:
        thresholds[grid] = metrics.calibrate(scores[grid],masks,groups)
        if not np.isfinite(thresholds[grid]):
            raise ValueError('Invalid cutoff')
        training[grid] = matched_rate.at_cutoff(scores[grid],masks,groups,thresholds[grid])
        if arm==data.plan['primary']:
            matched[grid] = matched_rate.choose(scores[grid],masks,groups,'recall',base['training'][grid]['recall'])
    return dict(thresholds=thresholds,projection_errors=errors,fitted_state_hash=identity(data,g,arm),
                training=training,matched=matched,reference=digest(base))


def predict(data,g,task,directory):
    arm,f = task.rsplit('-',1)
    record = data.calibration[g,arm][1]
    if (record['fitted_state_hash']!=identity(data,g,arm)
            or record['reference']!=digest(data.target[g,'incumbent'][1])):
        raise ValueError('Changed fitted parameters or calibration target')
    maps,features,_ = both(data,g,arm,f,False)
    image,pitch = trial_measure.clean(data.config,f)
    for grid in GRIDS:
        trial_measure.seal(directory,grid,image,pitch,maps[grid])
    return dict(features=features,**record)
