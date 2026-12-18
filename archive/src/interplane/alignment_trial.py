"""Rank existing censored logits before any native target is opened for this comparison."""
from pathlib import Path

import numpy as np

from nomad_harness import data, matrix_trial, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, sha256, slug, source
from . import (alignment_design as design, context_ranking, evidence_design, flank_alignment as alignment,
               selector_assessment, selector_design, selector_sources, successor)


def bindings(d,reg,r):
    if (d['source_trial']!=design.SEED or digest(reg)!=d['panel'] or digest(r)!=d['outcome']
            or d['settings']!=dict(readout='final',shift='lower',link='expit')):
        raise ValueError('The censored readout and all opportunities must match the approved parent')
    inputs = {}
    for f,record in reg['inputs'].items():
        packet = r['predictions'][f]
        geo = alignment.geometry(record,packet)
        if geo['length']-1!=d['offsets'][f]:
            raise ValueError('Changed shift support')
        inputs[f] = dict(fold=geo['fold'],geometry=digest(geo),input=digest(record),
                         packet=digest(packet),final=packet['products']['final.npy'])
    return inputs


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d!=design.authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned alignment test')
    panel,r = design.released()
    inputs = bindings(d,panel,r)
    modules = (design,alignment,context_ranking,selector_assessment,selector_design,
               selector_sources,evidence_design,successor,matrix_trial,data)
    files = [__file__,*(m.__file__ for m in modules)]
    reg = dict(design=d,inputs=inputs,manifest=digest(data.MANIFEST),protocol=source(folder/'protocol.md'),
               controller=source(trial_control.__file__),sources={Path(f).name:source(f) for f in files})
    return reg,panel,r


def predict(binding,record,job):
    """Only the original, censored final projection enters the profile function."""
    directory,packet = job
    path = directory/'final.npy'
    if (digest(record)!=binding['input'] or digest(packet)!=binding['packet'] or path.is_symlink()
            or not sha256(path)==binding['final']==packet['products']['final.npy']):
        raise ValueError('Missing or changed final block prediction')
    logits = np.load(path,mmap_mode='r',allow_pickle=False)
    p = alignment.predict(record,packet,logits)
    if digest(p['geometry'])!=binding['geometry']:
        raise ValueError('Different profile geometry')
    return p


def validate(reg,results,panel,prior):
    """Check the lock, all integer slot comparisons and the final reference on any platform."""
    predictions = results['predictions']
    rows = results['evaluations']
    d = reg['design']
    if reg['inputs']!=bindings(d,panel,prior) or results['seal']!=digest(predictions):
        raise ValueError('Different source evidence or ranking lock')
    for f,entry in reg['inputs'].items():
        p = predictions[f]
        old = prior['predictions'][f]
        if (digest(p['geometry'])!=entry['geometry'] or p['final']!=old['rankings']['final']
                or p['fold']!=entry['fold']):
            raise ValueError('Changed held fold, reviewed strip or original ordering')
        if f in data.MARKED and rows[f]!=alignment.evaluate(p,prior['samples'][f]):
            raise ValueError('Revealed samples disagree with a paired comparison')
    summary = alignment.summarize(predictions,rows)
    control = prior['summary']['scores']['final']
    if (summary!=results['summary'] or summary['prediction_met']!=results['prediction_met']
            or summary['pooled']['slots']!=control['slots'] or summary['pooled']['final_hits']!=control['hits']
            or any(row['final_hits']!=prior['summary']['fields'][f]['arms']['final']['hits']
                   for f,row in summary['fields'].items())):
        raise ValueError('Alignment statistics or archived final selection changed')
    return summary


def execute(active,panel,prior):
    inputs = active.registration['inputs']
    fields = [(v['fold'],f) for f,v in inputs.items()]
    archive = matrix_trial.committed(active.design['source_trial'],{'predict'})
    if set(archive)!={('predict',g,f) for g,f in fields}:
        raise ValueError('Missing a parent projection')

    def infer(g,f,out):
        return predict(inputs[f],panel['inputs'][f],archive['predict',g,f])

    jobs = active.stage('predict',fields,infer)
    predictions = {}
    for g,f in fields:
        p = jobs[g,f][1]
        if (p['field']!=f or p['fold']!=g or digest(p['geometry'])!=inputs[f]['geometry']
                or p['final']!=prior['predictions'][f]['rankings']['final']
                or [v['offset'] for v in p['shifts']]!=list(range(1,active.design['offsets'][f]+1))
                or p!=infer(g,f,None)):
            raise ValueError('A field did not reproduce from the signed projection before reveal')
        predictions[f] = p
    seal = digest(predictions)

    def reveal(g,f,out):
        if f not in data.MARKED or data.MARKED[f]['group']!=g:
            raise ValueError('Wrong native drawing for this fold')
        samples = selector_assessment.reveal(panel['inputs'][f],prior['predictions'][f])
        if samples!=prior['samples'][f]:
            raise ValueError('The observations must match every archived window')
        return dict(seal=seal,measurement=alignment.evaluate(predictions[f],samples))

    marked = [(g,f) for g,f in fields if f in data.MARKED]
    evaluated = active.stage('evaluate',marked,reveal)
    rows = {}
    for g,f in marked:
        row = evaluated[g,f][1]
        if row['seal']!=seal or active.replay and row!=reveal(g,f,None):
            raise ValueError('The native comparison does not follow this complete ranking lock')
        rows[f] = row['measurement']
    summary = alignment.summarize(predictions,rows)
    results = dict(seal=seal,predictions=predictions,evaluations=rows,summary=summary,
                   prediction_met=summary['prediction_met'])
    validate(active.registration,results,panel,prior)
    return results


def run(name,action):
    reg,panel,prior = setup(name)
    return Trial(name,reg).perform(action,lambda active:execute(active,panel,prior))
