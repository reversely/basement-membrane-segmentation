"""Bind one evidence contract. No scoring stage can start before the entire input set is sealed."""
from pathlib import Path

from nomad_harness import trial_control
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source

from . import boundary, evidence_design as design
from .paths import locations


def profiles(active,root):
    inputs = active.registration['inputs']
    jobs = [(name,active.design['primary']) for name in sorted(inputs['fields'])]
    def predict(name,arm,out):
        return boundary.predict(root,inputs,name)
    locked = active.stage('predict',jobs,predict)
    predictions = {name:locked[name,arm][1] for name,arm in jobs}
    for name,values in predictions.items():
        if (values['field']!=name or values['inventory']!=inputs['receipt']
                or set(values['sites'])!=set(inputs['fields'][name]['sites'])
                or active.replay and boundary.predict(root,inputs,name)!=values):
            raise ValueError('Incomplete or inconsistent prediction for '+name)
    # Trial.stage verifies all product and receipt hashes before returning.
    # Evaluation binds every field to the same full prediction set.
    seal = digest(predictions)
    def evaluate(name,arm,out):
        measured = boundary.evaluate(root,inputs,name,predictions[name])
        return dict(seal=seal,measurement=measured)
    assessed = active.stage('evaluate',jobs,evaluate)
    outcomes = {}
    for name,arm in jobs:
        result = assessed[name,arm][1]
        if result['seal']!=seal or active.replay and result!=evaluate(name,arm,None):
            raise ValueError('Different native evidence at '+name)
        outcomes[name] = result['measurement']
    report = boundary.summarize(inputs,predictions,outcomes)
    return dict(report,seal=seal,predictions=predictions,outcomes=outcomes)


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    cycle = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if d['proposal']!=name or d!=design.authorized(cycle):
        raise ValueError('Changed evidence or investigator authorization')
    sources = {Path(p).name:source(p) for p in (__file__,design.__file__)}
    registration = dict(controller=source(trial_control.__file__),protocol=source(folder/'protocol.md'),design=d)
    if d['branch']=='boundaries':
        root = locations()['microscopy']
        inputs = boundary.inventory(root)
        if (inputs['lock']!=d['original_lock'] or digest(read(boundary.RELEASE))!=d['acquisition']
                or inputs['study']!=d['study']):
            raise ValueError('Unverified source study')
        for path in (boundary.RELEASE,boundary.MANIFEST,Path(boundary.__file__)):
            sources[path.name] = source(path)
        registration.update(inputs=inputs,sources=sources)
        def execute(active):
            return profiles(active,root)
    elif d['branch']=='references':
        from . import reference_study
        inputs,context = reference_study.dependencies(d)
        registration.update(inputs)
        registration['sources'].update(sources)
        def execute(active):
            return reference_study.Comparator(d,inputs,context).pipeline(active)
    else:
        raise ValueError('Unsupported evidence study')
    return Trial(name,registration).perform(action,execute)
