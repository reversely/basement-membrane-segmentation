"""Repeat an investigator-selected, supported comparison on the pre-existing second draw."""
import json
from pathlib import Path
import sqlite3

from threadpoolctl import threadpool_limits

from . import (course_trial, course_weights, depth_features, example_trial, factor_trial, fit_trial,
               grid_evaluation, head_models, head_trial, intensity_reference, intensity_trial, map_evidence,
               model_trial, proposals, score_review, trial_control, trial_measure)
from .data import ROOT
from .discontinuity import archive
from .provenance import verify_runtime
from .trial_control import PRIVATE, PUBLIC, Trial, digest, read, slug, source


def confirmation(root,base,offset):
    search = base['design']['search']
    method = base['design']['parent']
    reports = ROOT/'artifacts'/'reports'/root.name
    plan = read(reports/'confirmation-evidence.json')[search+'.plan.json']
    if method!=plan['method'] or offset!=plan['seed_offset'] or offset==base['design']['seed_offset']:
        raise ValueError('No matching independent training draw')
    receipts = read(reports/'confirmation-receipts.json')
    db = sqlite3.connect((root/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    parents = {}
    try:
        for fold,row in base['inputs'].items():
            key = f'confirmation/{search}/{fold}/{method}/{offset}'
            record = receipts[key]
            identity,raw = db.execute("SELECT artifact_hash,receipt FROM jobs WHERE key=? AND state='committed'",
                                      (key,)).fetchone()
            if (digest(json.loads(raw))!=record['receipt_digest']
                    or digest(json.loads(raw)['training_coordinates'])!=record['coordinate_digest']
                    or record['coordinate_digest']==row['receipt']['coordinate_digest']
                    or sorted(record['train_fields'])!=sorted(row['receipt']['train_fields'])
                    or sorted(record['fields'])!=sorted(row['receipt']['fields'])
                    or record['method']!=method or record['seed_offset']!=offset):
                raise ValueError('Different folds or incorrect draw for '+key)
            archive(root,identity)
            archive(root,record['fitted_state_hash'])
            parents[fold] = dict(receipt=record,archive=identity)
    finally:
        db.close()
    if base['design']['operator']=='course':
        repeat = read(reports/'grid-repeat.json')[search+'/overlap']
        for fold,p in parents.items():
            matched = repeat['plan']['arms'][method][fold]
            prior = repeat['outputs'][fold]
            if (repeat['plan']['offset']!=offset or matched['head']!=p['receipt']['fitted_state_hash']
                    or matched['coordinates']!=p['receipt']['coordinate_digest'] or matched['parent']!=p['archive']
                    or set(prior['fields'])!=set(p['receipt']['fields'])
                    or sorted(prior['training'])!=sorted(p['receipt']['train_fields'])):
                raise ValueError('Mismatched repeated overlap comparator')
            p['overlap'] = dict(threshold=prior['threshold'],fields={})
            for f,entry in prior['fields'].items():
                archive(root,entry['artifact'])
                p['overlap']['fields'][f] = dict(archive=entry['artifact'],
                                           metrics=repeat['results']['fields'][fold][f]['changed'])
    return parents


def trial_configuration(base,offset):
    d = base['design']
    root = ROOT/'.nomad'/slug(d['study'])
    config = read(root/'config.json')
    verify_runtime(config['runtime'])
    if config['scope']!='development':
        raise ValueError('Only released development trials may be repeated')
    parents = confirmation(root,base,offset)
    config.update(search=d['search'],draw=offset,optimizer_seed=d['seed_offset'])
    kind = d['operator']
    if kind=='examples':
        config['recipes'] = {a:{'unmarked':a} for a in d['arms']}
        config['parent_heads'] = {g:str(archive(root,p['receipt']['fitted_state_hash'])) for g,p in parents.items()}
    elif kind=='depth':
        config['recipes'] = {a:{'depth':a} for a in d['arms']}
        # Reuse the image-only feature stage. The pixel draw is downstream of it.
        config['depth_dirs'] = {}
        path = PRIVATE/d['proposal']
        db = sqlite3.connect((path/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
        db.row_factory = sqlite3.Row
        try:
            trial = Trial(d['proposal'],base)
            for r in db.execute("SELECT * FROM jobs WHERE phase='feature'"):
                folder,_ = trial.validated(r)
                config['depth_dirs'][r['method']] = str(folder)
        finally:
            db.close()
        if set(config['depth_dirs'])!={f for p in parents.values() for f in p['receipt']['fields']}:
            raise ValueError('Incomplete frozen feature coverage')
    elif kind=='head':
        config['recipes'] = {a:{'head':a} for a in d['arms']}
    elif kind=='course':
        config['grid_features'] = str(root/'grid'/'features')
    elif kind!='intensity':
        raise ValueError('Unknown repeat operator')
    return root,config,parents


def run(name,action):
    folder = PUBLIC/slug(name)
    design = read(folder/'design.json')
    parent = slug(design['repeat_of'])
    base,record = score_review.outcome(parent)
    choice = read(PUBLIC.parent/'cycles'/slug(design['cycle'])/'decisions'/(parent+'.json'))
    if (choice['decision']['action']!='replicate' or choice['outcome']!=record['result_digest']
            or choice['registration']!=digest(base) or not record['results']['prediction_met']
            or digest(choice)!=design['decision'] or not design['seed_offset']
            or base['design']['seed_offset']!=0):
        raise ValueError('Unapproved second draw')
    changed = {k:v for k,v in design.items() if k not in ('repeat_of','cycle','decision')}
    if changed!=dict(base['design'],proposal=name,seed_offset=design['seed_offset']):
        raise ValueError('A repeat must keep every scientific control')
    root,config,parents = trial_configuration(base,design['seed_offset'])
    kind = design['operator']
    files = [fit_trial,trial_measure,proposals,grid_evaluation,map_evidence]
    if kind in ('course','intensity'):
        workflow = fit_trial.TrainingComparison
        operator,method = (course_trial,course_weights) if kind=='course' else (intensity_trial,intensity_reference)
        files.extend([operator,method])
    else:
        workflow,operator = model_trial.ModelComparison,factor_trial
        files.extend([model_trial,factor_trial,head_trial,head_models,example_trial,depth_features,course_weights])
    sources = {Path(m.__file__).name:source(m.__file__) for m in files}
    sources[Path(__file__).name] = source(__file__)
    if any(sources[k]!=h for k,h in base['sources'].items() if k in sources):
        raise ValueError('A shared scientific implementation changed between draws')
    registration = dict(design=design,protocol=source(folder/'protocol.md'),review=base['review'],
        controller=source(trial_control.__file__),inputs=parents,encoder=digest(config['encoder_identity']),
        parent_registration=digest(base),sources=sources,additional_endpoint=base.get('additional_endpoint'))
    worker = workflow(config,root,design,operator,parents)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,registration).perform(action,worker.run)
