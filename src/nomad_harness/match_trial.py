"""Training-only operating point comparison on registered five-region score arrays."""
from pathlib import Path
from statistics import mean

from threadpoolctl import threadpool_limits

from . import (continuation_design, course_trial, five_depth, five_models, five_trial, fit_trial, fixed_board,
               grid_features, head_models, map_evidence, matched_rate, matrix_trial, metrics,
               trial_control, trial_measure)
from .data import GROUPS, MARKED, study_field
from .trial_control import PUBLIC, Trial, digest, read, slug, source


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    parent = slug(d['source_trial'])
    program = PUBLIC.parent/'cycles'/slug(d['cycle'])
    review = read(program/'continuations'/parent/'review.json')
    if continuation_design.design(program,review)!=d or d['proposal']!=name:
        raise ValueError('Rate experiment differs from the reviewed assignment')
    original,release,_ = continuation_design.origin(program,parent)
    base,root,config,benchmark,_ = five_trial.setup(parent)
    if original['reference']!=digest(benchmark):
        raise ValueError('The five-region benchmark changed')
    files = [__file__,*(m.__file__ for m in (continuation_design,course_trial,five_depth,five_models,
                five_trial,fixed_board,grid_features,head_models,map_evidence,matched_rate,matrix_trial,trial_measure))]
    sources = {Path(f).name:source(f) for f in files}
    if any(sources[k]!=h for k,h in original['sources'].items() if k in sources):
        raise ValueError('Original five-region scientific sources differ')
    registration = dict(design=d,protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
                        reference=original['reference'],inputs=original['inputs'],sources=sources,
                        prior=digest(original),outcome=release['result_digest'])
    if base['factor']=='depth':
        worker = five_depth.Depth(base,root,config,benchmark,{})
    else:
        worker = five_trial.Comparison(base,root,config,benchmark)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,registration).perform(action,RateMatch(d,worker,release['results']).run)


class RateMatch:
    def __init__(self,design,worker,result):
        self.d,self.worker,self.result = design,worker,result
        self.primary = 'matched-'+design['primary']
        self.control = 'matched-'+design['control']

    def load(self):
        entries = matrix_trial.committed(self.d['source_trial'],('fit','refit','calibrate','feature','predict'))
        for attr,phases in [('fits',('fit','refit')),('features',('feature',)),('predictions',('predict',))]:
            setattr(self.worker,attr,{(g,k):item for (phase,g,k),item in entries.items() if phase in phases})
        for g in GROUPS:
            for a in self.d['arms']:
                _,fit = self.worker.fits[g,a]
                calibration = entries['calibrate',g,a][1]
                if (dict(fit,calibration=calibration)!=self.result['fits'][g][a]
                        or fit['coordinate_digest']!=self.worker.folds[g]['coordinate_digest']):
                    raise ValueError('Unbound calibration inputs')

    def sweep(self,g,arm,directory):
        scores,masks,groups = {},{},{}
        fit = self.result['fits'][g][arm]
        fp = self.worker.folds[g]
        for f in fp['train']:
            if MARKED[f]['group']==g or f in fp['test']:
                raise ValueError('Holdout leaked into a training sweep')
            fit_trial.progress('Reconstructing '+arm+' overlap map for '+f)
            maps,hashes = self.worker.scores(g,arm,f,True)
            if fit['calibration']['features'][f]!=hashes:
                raise ValueError('Wrong input features during training replay')
            scores[f] = maps['overlap']
            _,masks[f],_ = study_field(f,Path(self.worker.config['data_root']))
            groups[f] = MARKED[f]['group']
        optimum = metrics.calibrate(scores,masks,groups)
        if optimum!=fit['calibration']['thresholds']['overlap']:
            raise ValueError('Training replay did not reproduce the registered cutoff')
        rates = matched_rate.at_cutoff(scores,masks,groups,optimum)
        objective = self.d['match']
        if arm=='linear':
            result = dict(threshold=optimum,actual=rates,target=rates[objective],residual=0.)
        else:
            target = self.targets[g,'linear'][1]['target']
            result = matched_rate.choose(scores,masks,groups,objective,target)
        return dict(result,original=optimum,original_rates=rates,train=fp['train'],
                    fitted_state_hash=fit['fitted_state_hash'])

    def evaluate(self,g,f,directory):
        maps,expected = {},{}
        original = self.result['fields'][f]
        for a in ['archive',*self.d['arms']]:
            path,pred = self.worker.predictions[g,a+'-'+f]
            k = 'overlap-'+a
            cutoff = pred['thresholds']['overlap']
            if cutoff!=original['thresholds'][k]:
                raise ValueError('Wrong archived operating point')
            expected[k] = original['metrics'][k]['whole']
            maps[k] = path,'overlap',cutoff
            if a!='archive':
                _,entry = self.cutoffs[g,a]
                if pred['fitted_state_hash']!=entry['fitted_state_hash'] or cutoff!=entry['original']:
                    raise ValueError('Wrong fitted state for matched comparison')
                if a!='linear':
                    maps['matched-'+a] = path,'overlap',entry['threshold']
        row = trial_measure.evaluate(self.worker.config,f,directory,maps,self.primary,expected,course_trial.longest_missed)
        for a in [self.d['control'],self.d['primary']]:
            old,new = 'overlap-'+a,'matched-'+a
            summaries = row['assessment']['methods']
            if any(summaries[old][k]!=summaries[new][k] for k in ('R','F','P','Q5','Q10','Q20')):
                raise ValueError('A threshold change cannot change equal-area scores or retrieval')
        return row

    def run(self,trial):
        self.load()
        self.targets = trial.stage('target',[(g,'linear') for g in GROUPS],self.sweep)
        other = trial.stage('match',[(g,a) for g in GROUPS for a in self.d['arms'] if a!='linear'],self.sweep)
        self.cutoffs = {**self.targets,**other}
        rows = trial.stage('evaluate',self.worker.jobs,self.evaluate)
        fields = {f:v for (_,f),(_,v) in rows.items()}
        others = sorted(set(next(iter(fields.values()))['scores'])-{self.primary})
        results = trial_measure.summarize(fields,'all',self.primary,others)
        changes = {k:results[k]['estimate']['delta']['dice'] for k in (self.control,'overlap-linear')}
        gaps = {k:{g:mean(r['extra'][self.primary]-r['extra'][k] for f,r in fields.items()
                          if MARKED[f]['group']==g) for g in GROUPS} for k in others}
        print('Matched training '+self.d['match']+' Dice changes',changes,flush=True)
        return dict(candidate=self.primary,control=self.control,reference='overlap-archive',objective=self.d['match'],
                    prediction_met=min(changes.values())>0,mask_gain=results['overlap-archive']['estimate']['delta']['dice']>0,
                    intervention='threshold',comparisons=results,omissions_nm=gaps,
                    training={g:{a:self.cutoffs[g,a][1] for a in self.d['arms']} for g in GROUPS},
                    fields={f:trial_measure.field_report(r) for f,r in fields.items()})
