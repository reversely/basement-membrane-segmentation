"""Fit each authorized objective crossing once and evaluate only after all predictions are sealed."""
from contextlib import nullcontext
from pathlib import Path

from threadpoolctl import threadpool_limits

from . import (encoder, fixed_coding, loss_fitting, loss_transport, loss_trial, loss_validation,
               objective_design, objective_fitting, objective_measure, paired_grids, tensor_boundary,
               trial_control)
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, slug, source


def setup(name):
    target = PUBLIC/slug(name)
    d = read(target/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if d['proposal']!=name or d!=objective_design.design(root,d['origin'],d['sites']):
        raise ValueError('Unapproved objective or arm set')
    folder = root/'objective-matrix'/name
    q = read(folder/'screening.json')['question']
    joint,other = (read(PUBLIC/slug(d[k])/'registration.json') for k in ('source_trial','objective'))
    trained = other if d['sites']=='centerline' else read(PUBLIC/slug(other['design']['source_trial'])/'registration.json')
    original = trained['design'].get('decode_from',trained['design']['proposal'])
    base,assignment,repo = loss_trial.setup(original)
    if (base!=read(PUBLIC/original/'registration.json') or repo!=root or q['registered']!=digest(joint)
            or q['loss_registration']!=digest(other) or base['design']['source_trial']!=d['implementation']
            or trained['design']['revision']!=d['revision'] or d['revision']!=base['design']['revision']
            or base['inputs']!=joint['inputs'] or other['inputs']!=base['inputs']
            or trained['recipe']!=loss_fitting.recipe(d) or trained['recipe']!=base['recipe']
            or len(d['arms'])*len(GROUPS)!=d['limits']['max_fits'] or d['fits']!=d['limits']['max_fits']):
        raise ValueError('Incompatible intervention, inputs or reservation')
    sources = {}
    for reg in (joint,trained,other):
        for k,h in reg['sources'].items():
            if h!=source(Path(__file__).with_name(k)) or sources.setdefault(k,h)!=h:
                raise ValueError('Source no longer matches '+k)
    for path in (__file__,objective_design.__file__,objective_measure.__file__,objective_fitting.__file__,
                 objective_fitting.WORKER,loss_transport.__file__,fixed_coding.__file__,paired_grids.__file__,
                 loss_validation.__file__,encoder.__file__):
        sources[Path(path).name] = source(path)
    plan = dict(design=d,controller=source(trial_control.__file__),protocol=source(target/'protocol.md'),
                inputs=base['inputs'],reference=joint['reference'],encoder=joint['encoder'],sources=sources,
                parent=digest(joint),objective=digest(other),screening=digest(q),recipe=base['recipe'])
    return plan,q,assignment,root


def execute(active,q,patch):
    d = active.design
    training = objective_fitting.Training(q)
    training.active,training.patch = active,patch
    model = training.model
    if (training.folds!=active.registration['inputs'] or set(training.folds)!=set(GROUPS)
            or {f for g,f in model.jobs}!=set(MARKED) or len(model.jobs)!=len(MARKED)
            or digest(training.config['encoder_identity'])!=active.registration['encoder']):
        raise ValueError('Different fixed study')
    support = [(g,f) for g in GROUPS for f in training.folds[g]['train']]
    training.support = active.stage('support',support,training.prepare)
    jobs = [(g,a) for g in GROUPS for a in d['arms']]
    need = len(jobs)-sum(r['state']=='committed' for r in active.ledger.rows('fit'))
    with (tensor_boundary.provision(need) if need and not active.replay else nullcontext()) as invoke:
        training.invoke = invoke
        fits = active.stage('fit',jobs,training.fit)
    for (g,a),(path,r) in fits.items():
        parent = d['parents'][a]
        original = training.stored['fit',g,parent][1]
        if (r['arm']!=a or r['variant']!=parent or r['fold']!=g or r['source']!=digest(patch)
                or r['prior']!=original['fitted_state_hash'] or r['revision']!=d['revision']
                or r['fitted_state_hash']!=encoder.sha256(path/'state.npz')
                or any(r[k]!=original[k] for k in ('inputs','weights','coordinate_digest','initialization',
                        'permutations','iterations','seed','validation_fields','train_fields','activation'))):
            raise ValueError('Changed classifier or training procedure')
    model.fits = {(g,d['parents'][a]):fits[g,a] for g,a in jobs}
    calibration = active.stage('calibrate',jobs,lambda g,a,path:model.calibrate(g,d['parents'][a],path))
    model.calibration = {(g,d['parents'][a]):calibration[g,a] for g,a in jobs}
    def predict(g,task,path):
        arm,f = task.rsplit('-',1)
        return model.predict(g,d['parents'][arm]+'-'+f,path)
    training.predictions = active.stage('predict',[(g,a+'-'+f) for g,f in model.jobs for a in d['arms']],predict)
    tests = [(g,key(a,grid)+'-'+f) for g,f in model.jobs for a in d['admitted'] for grid in GRIDS]
    rows = active.stage('evaluate',tests,lambda *args:objective_measure.evaluate(training,*args))
    result = objective_measure.summarize(training,rows)
    result['fits'] = {g:{a:dict(fits[g,a][1],calibration=calibration[g,a][1]) for a in d['arms']} for g in GROUPS}
    print('Supported objective combinations',result['supported'],flush=True)
    return result


def run(name,action):
    plan,q,assignment,root = setup(name)
    def work(active):
        patch = read(root/'implementations'/q['implementation']/'submission.json')['patch']
        with fixed_coding.store_for(root,assignment) as (store,scope):
            for alias in fixed_coding.aliases(assignment).values():
                if store.fit_source(scope+'-objective/penalty/'+alias)!=patch:
                    raise ValueError('Training source differs from signed implementation')
        return execute(active,q,patch)
    with threadpool_limits(limits=2,user_api='blas'):
        loss_fitting.NumericTrial(name,plan).perform(action,work)
