"""Run all training and sealing jobs before any directional evaluation."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import (comparisons, course_trial, encoder, frontier_prediction, matrix_trial,
                           trial_control, trial_measure)
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source

from . import (directional_gaps as gaps, evidence_design, internal_gaps, interruption_assessment as assessment,
               interruption_design as design, interruption_fit, interruption_training as training, paired_scoring,
               prerequisite_cycle, verified_panel)


def setup(name):
    path = PUBLIC/slug(name)
    d = read(path/'design.json')
    root = PROGRAMS/slug(d['cycle'])
    if d!=design.authorized(root) or name!=d['proposal']:
        raise ValueError('The correction is not the authorized comparison')
    panel,previous,context = verified_panel.load(d['source_trial'])
    plan,_,spec = design.specification(root)
    prior,release,authorization,_ = design.resolve(plan,spec)
    if (digest(previous)!=d['outcome'] or digest(panel)!=d['panel']
            or prior['inputs']!=panel['inputs'] or panel['encoder']!=prior['encoder']
            or any(prior['sources'][k]!=v for k,v in panel['sources'].items())
            or prior['controller']!=source(trial_control.__file__)):
        raise ValueError('The projection panel changed after the inventory')
    sources = prior['sources'].copy()
    modules = (gaps, internal_gaps, assessment, design, interruption_fit, training, paired_scoring,
               evidence_design, prerequisite_cycle, verified_panel, comparisons, course_trial,
               matrix_trial, trial_measure)
    for file in (__file__,*(m.__file__ for m in modules)):
        value = source(file)
        if sources.setdefault(Path(file).name,value)!=value:
            raise ValueError('Different scientific dependency '+Path(file).name)
    reg = dict(design=d,inputs=panel['inputs'],encoder=panel['encoder'],sources=sources,
               protocol=source(path/'protocol.md'),controller=source(trial_control.__file__))
    return reg,(panel,previous,context,prior,release,authorization)


def predict(data,previous,trained,archive,fold,field,out):
    if field not in data.folds[fold]['test'] or trained['policy']['fold']!=fold:
        raise ValueError('Held projection assigned to another training fold')
    image,pitch = trial_measure.clean(data.config,field)
    maps,features,_ = frontier_prediction.both(data,fold,'late',field,False)
    directory,payload = archive['predict',fold,'late-'+field]
    late = previous['calibration'][fold]['late']
    if payload!=dict(late,features=features):
        raise ValueError('The held projection has different weights, features or training calibration')
    products,proposals = {},{}
    for grid in GRIDS:
        original = directory/(grid+'.npy')
        score = maps[grid]
        frozen = np.load(original,mmap_mode='r',allow_pickle=False)
        if (original.is_symlink() or score.dtype!=frozen.dtype or score.shape!=frozen.shape
                or score.tobytes()!=frozen.tobytes()):
            raise ValueError('The unchanged late comparison no longer reproduces')
        masks,trace = gaps.propose(image,score,pitch,late['thresholds'][grid],trained['policy'],
                                   field=field,grid=grid,role='evaluation')
        proposals[grid] = training.save(out,trace)
        products[grid] = {}
        for arm in assessment.ARMS:
            value = score if arm=='late' else interruption_fit.apply(score,masks[arm],trained['fit']['strength'])
            label = key(arm,grid)
            trial_measure.seal(out,label,image,pitch,value)
            products[grid][arm] = dict(map=encoder.sha256(out/(label+'.npy')),
                                       proposals=encoder.sha256(out/(label+'.proposals.json')))
    return dict(field=field,fold=fold,training=digest(trained),features=features,products=products,
                proposals=proposals,prior=digest(read(directory.parent/'receipt.json')))


def validate_training(training_rows,authorization):
    if set(training_rows)!=set(GROUPS):
        raise ValueError('Every exclusion fold must be fitted')
    for g,training_row in training_rows.items():
        policy,fit = training_row['policy'],training_row['fit']
        gaps._verify(policy)
        gaps._verify(fit)
        fields = {f for f,v in MARKED.items() if v['group']!=g}
        if (fit['fold']!=g or policy['fold']!=g or set(fit['fields'])!=fields
                or policy['authorization']!=digest(authorization)
                or set(training_row['proposals'])!=fields or set(policy['witnesses'])!=fields):
            raise ValueError('Unbound training selection')
        for grid in GRIDS:
            assessment._check_calibration(training_row['calibration'][grid])
            for f in fields:
                row = training_row['proposals'][f][grid]
                if (row['witness_digest']!=policy['witnesses'][f][grid] or row['policy']!=policy['receipt']
                        or row['counts']['directional']!=row['counts']['intensity']
                        or row['counts']['directional']>policy['budget_pixels']):
                    raise ValueError('Mismatched training proposal or area budget')


def require_seal(trained,records):
    if set(records)!=set(MARKED):
        raise ValueError('Incomplete prediction barrier')
    for f,row in records.items():
        g = MARKED[f]['group']
        policy = trained[g]['policy']
        if (row['fold']!=g or row['field']!=f or row['training']!=digest(trained[g])
                or set(row['products'])!=set(GRIDS) or set(row['proposals'])!=set(GRIDS)):
            raise ValueError('Mismatched training and prediction partitions')
        for grid,proposal in row['proposals'].items():
            if (set(row['products'][grid])!=set(assessment.ARMS) or proposal['policy']!=policy['receipt']
                    or proposal['budget_pixels']!=policy['budget_pixels']
                    or proposal['counts']['directional']!=proposal['counts']['intensity']
                    or proposal['counts']['directional']>policy['budget_pixels']):
                raise ValueError('Held method, profile policy or selected area changed')
    return digest(records)


def execute(active,panel,previous,context,prior,release,authorization):
    data = verified_panel.training(panel,context)
    jobs = [(g,'correction') for g in GROUPS]
    if len(jobs)!=active.limits['max_fits']:
        raise ValueError('Each fold needs exactly one common scalar fit')
    fit = training.trainer(data,previous,prior,release,authorization)
    completed = active.stage('fit',jobs,fit)
    trained = {g:completed[g,arm][1] for g,arm in jobs}
    validate_training(trained,authorization)
    archive = matrix_trial.committed(active.design['source_trial'],{'predict'})
    fields = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
    predictions = active.stage('predict',fields,lambda g,f,out:predict(data,previous,trained[g],archive,g,f,out))
    records = {f:predictions[g,f][1] for g,f in fields}
    seal = require_seal(trained,records)

    def evaluate(g,method,out):
        f,grid = method.split('-')
        directory,_ = predictions[g,f]
        row = assessment.evaluate(data.config,f,grid,out,directory,trained[g]['calibration'][grid],previous)
        return dict(barrier=seal,measurement=row)

    jobs = [(g,f+'-'+grid) for g,f in fields for grid in GRIDS]
    scored = active.stage('evaluate',jobs,evaluate)
    evaluations = {f:{} for _,f in fields}
    for g,method in jobs:
        f,grid = method.split('-')
        item = scored[g,method][1]
        row = item['measurement']
        if (item['barrier']!=seal or row['products']!=records[f]['products'][grid]
                or row['calibration']!=trained[g]['calibration'][grid]
                or row['inventory']['result']!=release['result_digest']):
            raise ValueError('An assessment lost its prediction or training identity')
        evaluations[f][grid] = row
    summary = assessment.summarize(evaluations,[f for _,f in fields])
    return dict(prediction_met=summary['prediction_met'],summary=summary,evaluations=evaluations,
                barrier=seal,predictions=records,proposals={f:r['proposals'] for f,r in records.items()},
                fits={g:r['fit'] for g,r in trained.items()},policies={g:r['policy'] for g,r in trained.items()},
                training_proposals={g:r['proposals'] for g,r in trained.items()})


def run(name,action):
    reg,params = setup(name)
    with threadpool_limits(limits=2,user_api='blas'):
        return Trial(name,reg).perform(action,lambda active:execute(active,*params))
