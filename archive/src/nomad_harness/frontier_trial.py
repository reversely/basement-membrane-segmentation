"""Bind a research decision and its exact predecessor, then fit, seal and independently score."""
from contextlib import nullcontext
from pathlib import Path

from threadpoolctl import threadpool_limits

from . import (encoder, five_models, fixed_board, fixed_coding, frontier_design, frontier_fitting,
               frontier_measure, frontier_models, frontier_prediction, frontier_weights, loss_fitting,
               matched_rate, matrix_trial, metrics, objective_design, objective_trial, paired_grids,
               tensor_boundary, trial_control)
from .data import GROUPS, MARKED
from .five_trial import GRIDS
from .trial_control import PUBLIC, digest, read, slug, source


def setup(name):
    path = PUBLIC/slug(name)
    d = read(path/'design.json')
    folder = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if d['proposal']!=name or d!=frontier_design.design(folder,d['branch']):
        raise ValueError('Trial was not commissioned by the score reviewer')
    prior = slug(d['source_trial'])
    parent,q,assignment,root = objective_trial.setup(prior)
    original,results = objective_design.released(prior)
    if (original!=parent or parent['recipe']!=loss_fitting.recipe(d)
            or d['fits']!=d['limits']['max_fits'] or d['fits']!=len(d['models'])*len(GROUPS)
            or d['primary'] not in d['models'] or set(parent['inputs'])!=set(GROUPS)
            or any(k not in d['arms'] for k in d['models'])):
        raise ValueError('Different assignment, fixed study or training reservation')
    sources = parent['sources'].copy()
    paths = [__file__,frontier_fitting.WORKER,*(m.__file__ for m in (
        five_models,fixed_board,frontier_design,frontier_fitting,frontier_measure,frontier_models,
        frontier_prediction,frontier_weights,matched_rate,metrics,paired_grids,objective_design))]
    for file in paths:
        key = Path(file).name
        h = source(file)
        if sources.setdefault(key,h)!=h:
            raise ValueError('Parent uses a different version of '+key)
    reg = dict(design=d,controller=source(trial_control.__file__),protocol=source(path/'protocol.md'),
               parent=digest(parent),outcome=digest(results),inputs=parent['inputs'],encoder=parent['encoder'],
               sources=sources,recipe=parent['recipe'],reference=parent['reference'])
    return reg,q,assignment,root,results


def verify_fits(data):
    d = data.plan
    for (g,arm),(path,r) in data.fits.items():
        spec = d['models'][arm]
        ref = data.parent['fits'][g][data.primary]
        weights = (ref['weights'] if spec['assignment']=='parent' else
                   data.allocations[g,'examples'][1]['weights'][spec['assignment']])
        if (r['fold']!=g or r['arm']!=arm or r['model']!=spec or r['prior']!=ref['fitted_state_hash']
                or r['source']!=digest(data.patch) or r['revision']!=d['revision'] or r['weights']!=weights
                or r['wire']!=encoder.sha256(path/'wire.npz')
                or any(r[k]!=ref[k] for k in ('initialization','permutations','iterations','seed','inputs',
                                               'coordinate_digest','train_fields','validation_fields'))):
            raise ValueError('Fit did not preserve the registered training contract')
        frontier_fitting.restore(path,r)


def execute(active,q,patch,parent):
    d = active.design
    data = frontier_fitting.Training(d,q,patch,parent)
    data.active = active
    if (data.folds!=active.registration['inputs'] or digest(data.config['encoder_identity'])!=active.registration['encoder']
            or set(data.model.jobs)!={(v['group'],f) for f,v in MARKED.items()}):
        raise ValueError('Different fixed-study identity or validation fields')
    data.inherited = {}
    for prior in d['prior'].values():
        reg,release = objective_design.released(prior['trial'])
        if (digest(reg)!=prior['registration'] or digest(release)!=prior['outcome'] or not release['prediction_met']
                or reg['inputs']!=data.folds or reg['parent']!=active.registration['parent']):
            raise ValueError('Single intervention cannot anchor this interaction')
        data.inherited[prior['arm']] = matrix_trial.committed(prior['trial'],{'predict'}),release
    assignments,summary = {},{}
    if any(m['assignment']!='parent' for m in d['models'].values()):
        data.allocations = active.stage('allocation',[(g,'examples') for g in GROUPS],data.allocation)
        assignments = {g:data.allocations[g,'examples'][1] for g in GROUPS}
        summary = {g:{k:v[k] for k in ('concentration','weighted_mean_logit','passed','reasons')}
                   for g,v in assignments.items()}
        failed = [g for g in GROUPS if not assignments[g]['passed']]
        if failed:
            return dict(unresolved=failed,allocation_summary=summary,assignments=assignments,
                        prediction_met=None,fields={},fits={})
    jobs = [(g,k) for g in GROUPS for k in d['models']]
    need = len(jobs)-sum(r['state']=='committed' for r in active.ledger.rows('fit'))
    with (tensor_boundary.provision(need) if need and not active.replay else nullcontext()) as invoke:
        data.invoke = invoke
        data.fits = active.stage('fit',jobs,data.fit)
    verify_fits(data)
    data.target = active.stage('reference',[(g,'incumbent') for g in GROUPS],
                               lambda g,a,path:frontier_prediction.references(data,g,a))
    data.calibration = active.stage('calibrate',[(g,k) for g in GROUPS for k in d['arms']],
                                    lambda g,a,path:frontier_prediction.calibrate(data,g,a))
    data.predictions = active.stage('predict',[(g,a+'-'+f) for g,f in data.model.jobs for a in d['arms']],
                                    lambda *args:frontier_prediction.predict(data,*args))
    rows = active.stage('evaluate',[(g,grid+'-'+f) for g,f in data.model.jobs for grid in GRIDS],
                        lambda *args:frontier_measure.evaluate(data,*args))
    result = frontier_measure.summarize(data,rows)
    calibration = {g:{a:data.calibration[g,a][1] for a in d['arms']} for g in GROUPS}
    fits = {g:{a:dict(data.fits[g,a][1],calibration=calibration[g][a]) for a in d['models']} for g in GROUPS}
    result.update(fits=fits,calibration=calibration,assignments=assignments,allocation_summary=summary,
                  incumbent={g:data.target[g,'incumbent'][1] for g in GROUPS})
    frontier_measure.validate(d,result)
    print('Five-region decision',result['decision'],flush=True)
    return result


def run(name,action):
    reg,q,assignment,root,parent = setup(name)
    def work(active):
        patch = read(root/'implementations'/q['implementation']/'submission.json')['patch']
        with fixed_coding.store_for(root,assignment) as (store,scope):
            for alias in fixed_coding.aliases(assignment).values():
                if store.fit_source(scope+'-objective/penalty/'+alias)!=patch:
                    raise ValueError('Different centerline implementation')
        return execute(active,q,patch,parent)
    with threadpool_limits(limits=2,user_api='blas'):
        loss_fitting.NumericTrial(name,reg).perform(action,work)
