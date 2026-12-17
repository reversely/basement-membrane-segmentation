"""One prespecified draw. The repeated-draw conclusion belongs to the controller."""
from contextlib import nullcontext
from pathlib import Path

from threadpoolctl import threadpool_limits

from . import (course_trial, encoder, five_trial, fixed_coding, head_models, loss_fitting,
               loss_inputs, loss_transport, matrix_trial, paired_grids, replication_design,
               replication_fit, specificity_trial, tensor_boundary, trial_control, trial_measure)
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, slug, source


def setup(name):
    directory = PUBLIC/slug(name)
    d = read(directory/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if (d['proposal'] != name or d != replication_design.design(root,d['index'])
            or d['arms'] != list(replication_fit.ARMS)):
        raise ValueError('Unregistered draw, arm order or objective')
    prev = read(PUBLIC/d['source_trial']/'registration.json')
    original = prev['design']
    origin = root.parent/slug(original['cycle'])
    submission = read(origin/'implementations'/slug(d['implementation'])/'submission.json')
    if (d['revision'] != original['revision'] or d['recipe'] != original['recipe']
            or any(source(Path(__file__).with_name(k)) != h for k,h in prev['sources'].items())):
        raise ValueError('Changed registered objective or implementation')
    modules = (__file__,replication_design.__file__,replication_fit.__file__,specificity_trial.__file__,
               five_trial.__file__,fixed_coding.__file__,loss_fitting.__file__,loss_inputs.__file__,
               loss_transport.__file__,head_models.__file__,paired_grids.__file__,encoder.__file__,
               trial_measure.__file__,course_trial.__file__,tensor_boundary.__file__)
    sources = dict(prev['sources'])
    sources.update({Path(f).name:source(f) for f in modules})
    registration = dict(design=d,controller=source(trial_control.__file__),protocol=source(directory/'protocol.md'),
                        parent=digest(prev),inputs=prev['inputs'],sources=sources,
                        revision=digest(submission),recipe=loss_fitting.recipe(dict(d,seed_offset=d['draw']['initialization'])),
                        controls=[key(c,'overlap') for c in d['required']])
    return registration, submission['patch']


class Comparison:
    def __init__(self, active, patch):
        self.active, self.d = active, active.design
        self.data = data = loss_inputs.Inputs(self.d['implementation'])
        if data.folds != active.registration['inputs'] or not data.head:
            raise ValueError('Changed paired partitions')
        self.worker = replication_fit.Training(data, self.d['draw'], patch, None, active)
        self.scorers = {a:five_trial.Comparison(dict(data.design,seed_offset=self.d['seed_offset']),
                                               data.root,data.config,data.b) for a in self.d['arms']}
        self.archive = matrix_trial.committed(self.d['implementation'], {'predict'})

    def reference(self,g,arm,directory):
        if arm != self.d['reference']:
            raise ValueError('Wrong ordinary reference')
        return self.worker.reference(g,directory)

    def calibrate(self,g,arm,directory):
        return self.scorers[arm].calibrate(g,self.data.arm,directory)

    def predict(self,g,job,directory):
        arm, field = job.split('-')
        return self.scorers[arm].predict(g,self.data.arm+'-'+field,directory)

    def evaluate(self,g,job,directory):
        grid, field = job.split('-')
        predictions = {a:self.predictions[g,a+'-'+field] for a in self.d['arms']}
        predictions['archive'] = self.archive['predict',g,'archive-'+field]
        ref = self.data.b['results']['fields'][field]
        baseline = {key('archive',grid):ref['parent' if grid == 'original' else 'changed']}
        return paired_grids.evaluate(self.data.config,field,directory,grid,self.d['primary'],
                                     self.d['required'],predictions,baseline)

    def run(self):
        active, data, d = self.active, self.data, self.d
        all_arms = [(g,a) for g in GROUPS for a in d['arms']]
        ordinary = [(g,d['reference']) for g in GROUPS]
        if len(ordinary) + len(all_arms) != d['limits']['max_fits']:
            raise ValueError('Full paired comparison was not reserved')
        baseline = active.stage('reference',ordinary,self.reference)
        for (g,_), (path, receipt) in baseline.items():
            self.worker.bind_reference(g,path,receipt)
        remaining = len(all_arms) - sum(r['state']=='committed' for r in active.ledger.rows('fit'))
        with (tensor_boundary.provision(remaining) if remaining and not active.replay else nullcontext()) as invoke:
            self.worker.invoke = invoke
            fitted = active.stage('fit',all_arms,self.worker.fit)
        pairs = {g:self.worker.verify(g,{a:fitted[g,a] for a in d['arms']}) for g in GROUPS}
        for arm,scorer in self.scorers.items():
            scorer.fits = {(g,data.arm):fitted[g,arm] for g in GROUPS}
        calibration = active.stage('calibrate',all_arms,self.calibrate)
        for arm,scorer in self.scorers.items():
            scorer.calibration = {(g,data.arm):calibration[g,arm] for g in GROUPS}
            for g in GROUPS:
                if fitted[g,arm][1]['fitted_state_hash'] != calibration[g,arm][1]['fitted_state_hash']:
                    raise ValueError('Crossed calibration')
        targets = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
        self.predictions = active.stage('predict',[(g,a+'-'+f) for g,f in targets for a in d['arms']],self.predict)
        for (g,job), (_,result) in self.predictions.items():
            a = job.split('-')[0]
            if (result['fitted_state_hash'] != fitted[g,a][1]['fitted_state_hash']
                    or result['thresholds'] != calibration[g,a][1]['thresholds']):
                raise ValueError('Crossed prediction or cutoff')
        records = active.stage('evaluate',[(g,k+'-'+f) for g,f in targets for k in GRIDS],self.evaluate)
        fields, results = {}, {}
        for grid in GRIDS:
            rows = {f:records[g,grid+'-'+f][1] for g,f in targets}
            if set(rows) != set(MARKED):
                raise ValueError('Missing held-out drawing')
            results[grid] = paired_grids.summarize(rows,grid,d['primary'],d['required'],fields)
        lengths = {k:specificity_trial.omissions(fields,k) for k in GRIDS}
        gains = {a:v['estimate']['delta']['dice'] for a,v in results['overlap'].items()}
        print('Draw',d['index'],'paired overlap Dice differences',gains,
              'centerline minus foreground nm',lengths['overlap']['region_mean'],flush=True)
        return dict(candidate=key(d['primary'],'overlap'), control=key(d['control'],'overlap'),
                    reference='overlap-archive', comparisons=results['overlap'],original_grid=results['original'],
                    fields=fields,draw=d['draw'],pairs=pairs,omissions=lengths,gains=gains,
                    fits={g:{a:dict(fitted[g,a][1],calibration=calibration[g,a][1]) for a in d['arms']}
                          for g in GROUPS},prediction_met=min(gains.values())>0,
                    centerline_specific=lengths['overlap']['region_mean']<0)


def run(name,action):
    registration, patch = setup(name)
    with threadpool_limits(limits=2,user_api='blas'):
        loss_fitting.NumericTrial(name,registration).perform(action,lambda active:Comparison(active,patch).run())
