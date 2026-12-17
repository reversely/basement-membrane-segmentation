"""Five-region execution of an independently validated training-only objective."""
from contextlib import nullcontext
from pathlib import Path

from threadpoolctl import threadpool_limits

from . import (course_trial, five_depth, five_trial, fixed_coding, geometry, head_models, implementation_design,
               loss_fitting, loss_inputs, loss_validation, matrix_trial, role_dispatch, tensor_boundary,
               trial_control, trial_measure)
from .comparisons import compare
from .data import GROUPS
from .encoder import sha256
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, slug, source


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    path = root/'implementations'/slug(d['source_trial'])
    assignment = read(path/'assignment.json')
    validation = read(path/'validation.json')
    submission = read(path/'submission.json')
    if (d!=implementation_design.design(root,assignment,validation) or d['proposal']!=name
            or validation['submission']!=digest(submission) or submission['revision']!=d['revision']
            or validation['runtime']!=tensor_boundary.identity()
            or validation['verifier']!=source(loss_validation.__file__)
            or validation['worker']!=source(loss_validation.WORKER)):
        raise ValueError('Study requires a verified assignment and unchanged tensor runtime')
    parent = PUBLIC/d['source_trial']
    receipt,released = read(parent/'registration.json'),read(parent/'results.json')
    if (receipt['design']!=read(parent/'design.json') or released['registration']!=digest(receipt)
            or released['result_digest']!=digest(released['results'])
            or any(source(Path(__file__).with_name(k))!=h for k,h in receipt['sources'].items())):
        raise ValueError('Changed parent activation or source')
    files = [__file__,loss_fitting.WORKER,*(m.__file__ for m in (
        loss_inputs,loss_fitting,head_models,geometry,matrix_trial,five_trial,five_depth,trial_measure,
        role_dispatch,tensor_boundary))]
    reg = dict(design=d,controller=source(trial_control.__file__),protocol=source(folder/'protocol.md'),
               parent=digest(receipt),parent_result=released['result_digest'],inputs=receipt['inputs'],
               sources={Path(f).name:source(f) for f in files},recipe=loss_fitting.recipe(d),
               controls=['overlap-archive','overlap-linear','overlap-parent','overlap-unchanged'])
    return reg,assignment,root


def run(name,action):
    reg,assignment,root = setup(name)
    trial = loss_fitting.NumericTrial(name,reg)
    def execute(active):
        inputs = loss_inputs.Inputs(assignment['question']['parent'])
        if inputs.folds!=reg['inputs']:
            raise ValueError('Changed training fold, grid or original coordinates')
        with fixed_coding.store_for(root,assignment) as (store,_):
            return Comparison(active,inputs,store,assignment).run()
    with threadpool_limits(limits=2,user_api='blas'):
        trial.perform(action,execute)


class Comparison:
    def __init__(self,trial,data,store,assignment):
        self.trial,self.data,self.store,self.assignment = trial,data,store,assignment
        self.d = trial.design
        self.jobs = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
        self.arms = self.d['arms']
        self.all_arms = ['archive','linear','parent',*self.arms]
        self.prior = matrix_trial.committed(self.d['source_trial'],{'calibrate','predict'})
        self.scorers = {}
        for arm in self.arms:
            if data.head:
                reader = five_trial.Comparison(data.design,data.root,data.config,data.b)
            else:
                reader = five_depth.Depth(data.design,data.root,data.config,data.b,
                                          five_depth.source_cache(data.design['source_trial']))
                reader.features = {(g,f):data.committed['feature',g,f] for g,f in self.jobs}
            self.scorers[arm] = reader

    def calibrate(self,g,arm,directory):
        result = self.scorers[arm].calibrate(g,self.data.arm,directory)
        if arm=='unchanged' and result['thresholds']!=self.prior['calibrate',g,self.data.arm][1]['thresholds']:
            raise ValueError('Zero-weight training calibration changed')
        return result

    def predict(self,g,task,directory):
        arm,field = task.split('-')
        k = self.data.arm+'-'+field
        result = self.scorers[arm].predict(g,k,directory)
        if arm=='unchanged':
            path,r = self.prior['predict',g,k]
            if (result['thresholds']!=r['thresholds'] or any(sha256(path/(grid+'.npy'))!=sha256(directory/(grid+'.npy'))
                        for grid in GRIDS)):
                raise ValueError('Matched control changed a threshold or raw held-out logit')
        return result

    def evaluate(self,g,field,directory):
        maps = {}
        for arm in self.all_arms:
            if arm in self.arms:
                path,r = self.predictions[g,arm+'-'+field]
            else:
                old = self.data.arm if arm=='parent' else arm
                path,r = self.prior['predict',g,old+'-'+field]
            for grid in GRIDS:
                maps[key(arm,grid)] = path,grid,r['thresholds'][grid]
        reference = self.data.b['results']['fields'][field]
        baseline = {'original-archive':reference['parent'],'overlap-archive':reference['changed']}
        result = trial_measure.evaluate(self.data.config,field,directory,maps,key(self.d['primary'],'overlap'),
                                        baseline,course_trial.longest_missed)
        published = read(PUBLIC/self.d['source_trial']/'results.json')['results']['fields'][field]
        for grid in GRIDS:
            for arm,old in [('archive','archive'),('linear','linear'),('parent',self.data.arm),('unchanged',self.data.arm)]:
                new,prior = key(arm,grid),key(old,grid)
                if (result['scores'][new]['whole']!=published['metrics'][prior]['whole']
                        or result['thresholds'][new]!=published['thresholds'][prior]
                        or result['extra'][new]!=published['extra'][prior]):
                    raise ValueError('Controls do not reproduce released masks or lengths')
        return result

    def run(self):
        active = self.trial
        jobs = [(g,a) for g in GROUPS for a in self.arms]
        need = len(jobs)-sum(r['state']=='committed' for r in active.ledger.rows('fit'))
        if len(jobs)!=self.d['limits']['max_fits']:
            raise ValueError('Wrong matched job allowance')
        with (tensor_boundary.provision(need) if need and not active.replay else nullcontext()) as invoke:
            runner = loss_fitting.FitJobs(self.store,self.assignment,active,self.data,invoke)
            fits = active.stage('fit',jobs,runner)
        for g,a in jobs:
            identifier = runner.key+'-objective/'+a+'/'+runner.alias[g]
            db = self.store.db
            state = db.execute('SELECT state FROM fit_jobs WHERE id=?',(identifier,)).fetchone()
            r = fits[g,a][1]
            if (not state or state['state']!='committed' or r['source']!=digest(self.store.fit_source(identifier))
                    or r!=role_dispatch.read_parts(self.store,identifier)['model'] or r['objective_arm']!=a
                    or r['revision']!=self.d['revision'] or r['fold']!=g):
                raise ValueError('Incomplete paired research jobs')
            if r['training_hashes']!=fits[g,self.d['control']][1]['training_hashes']:
                raise ValueError('Training inputs differed across arms')
        for arm,reader in self.scorers.items():
            reader.fits = {(g,self.data.arm):fits[g,arm] for g in GROUPS}
        calibration = active.stage('calibrate',jobs,self.calibrate)
        for arm,reader in self.scorers.items():
            reader.calibration = {(g,self.data.arm):calibration[g,arm] for g in GROUPS}
        self.predictions = active.stage('predict',[(g,a+'-'+f) for g,f in self.jobs for a in self.arms],self.predict)
        measured = active.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in measured.items()}
        primary = key(self.d['primary'],'overlap')
        comparisons = trial_measure.summarize(fields,'all',primary,
                        [k for k in next(iter(fields.values()))['scores'] if k!=primary])
        def masks(k):
            return {f:r['scores'][k]['whole'] for f,r in fields.items()}
        effects = {arm:compare(masks(key(arm,'original')),masks(key(arm,'overlap')),GROUPS) for arm in self.all_arms}
        gains = {k:comparisons[k]['estimate']['delta']['dice'] for k in active.registration['controls']}
        print('Training objective Dice changes',gains,flush=True)
        return dict(candidate=primary,control=key(self.d['control'],'overlap'),comparisons=comparisons,
            reference='overlap-archive',mask_gain=gains['overlap-archive']>0,prediction_met=min(gains.values())>0,
            grid_effects=effects,interactions={k:effects[self.d['primary']]['delta']['dice']-v['delta']['dice']
                                             for k,v in effects.items() if k!=self.d['primary']},
            fits={g:{a:dict(fits[g,a][1],calibration=calibration[g,a][1]) for a in self.arms} for g in GROUPS},
            fields={f:trial_measure.field_report(r) for f,r in fields.items()})
