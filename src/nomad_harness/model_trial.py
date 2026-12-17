"""Matched tests of representation, classification and training examples on original grids."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import fit_trial, grid_evaluation, map_evidence, proposals, trial_measure
from .comparisons import compare
from .data import MARKED, ROOT
from .discontinuity import archive
from .encoder import sha256
from .provenance import verify_runtime
from .trial_control import PUBLIC, Trial, bind, digest, read, slug, source


def options(kind):
    if kind=='head':
        from . import head_trial, head_models
        return head_trial, [head_models], ['identity','tanh'], None
    if kind=='depth':
        from . import depth_trial, depth_features
        return depth_trial, [depth_features], ['late','middle'], 'P'
    if kind=='examples':
        from . import example_trial
        return example_trial, [], ['permuted','hard'], 'precision'
    raise ValueError('Unknown model comparison')


def run(name,action):
    design = read(PUBLIC/slug(name)/'design.json')
    root = ROOT/'.nomad'/slug(design['study'])
    config = read(root/'config.json')
    verify_runtime(config['runtime'])
    if config['scope']!='development':
        raise ValueError('A model comparison requires development data')
    operator,methods,arms,endpoint = options(design['operator'])
    parents = fit_trial.original(root,design)
    if design['arms']!=arms or len(arms)*len(parents)>design['limits']['max_fits']:
        raise ValueError('Reserve every matched model and fold')
    if design['operator']=='examples':
        config['parent_heads'] = {g:str(archive(root,p['receipt']['fitted_state_hash']))
                                  for g,p in parents.items()}
    files = [__file__,*(m.__file__ for m in (operator,*methods,fit_trial,trial_measure,proposals,
                                              grid_evaluation,map_evidence))]
    registration = bind(name,dict(inputs=parents,encoder=digest(config['encoder_identity']),
        sources={Path(f).name:source(f) for f in files},additional_endpoint=endpoint))
    workflow = ModelComparison(config,root,design,operator,parents)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,registration).perform(action,workflow.run)


class ModelComparison(fit_trial.TrainingComparison):
    def extract(self,group,field,directory):
        if MARKED[field]['group']!=group:
            raise ValueError('Wrong group for feature extraction')
        return self.op.features(self.config,self.search,field,directory,fit_trial.progress)

    def fit(self,group,arm,directory):
        parent = self.parents[group]['receipt']
        training = parent['train_fields']
        features = {f:self.field_dirs[f] for f in training} if self.field_dirs else None
        result = self.op.fit(self.config,self.search,group,arm,self.offset,features,directory,fit_trial.progress)
        if (result['coordinate_digest']!=parent['coordinate_digest'] or result['method']!=self.design['parent']
                or result['variant']!=arm or result['search']!=self.search or result['fold']!=group
                or result['seed_offset']!=self.offset or sorted(result['train_fields'])!=sorted(training)
                or sorted(result['validation_fields'])!=self.folds[group]
                or result['fitted_state_hash']!=sha256(directory/'state.npz')
                or not np.isfinite(result['threshold'])):
            raise ValueError('Unmatched model fit '+group+' '+arm)
        return result

    def predict(self,group,task,directory):
        arm,field = task.split('-')
        fit,receipt = self.fits[group,arm]
        prediction = self.op.predict(self.config,field,fit,self.field_dirs.get(field),directory)
        if (prediction['fitted_state_hash']!=receipt['fitted_state_hash'] or prediction['field']!=field
                or prediction['variant']!=arm or prediction['score_hash']!=sha256(directory/'score.npy')):
            raise ValueError('Unmatched model prediction')
        score = np.load(directory/'score.npy',allow_pickle=False)
        image,pitch = trial_measure.clean(self.config,field)
        if (score.dtype!=np.float32 or score.shape!=image.shape
                or not np.isfinite(score).all() or np.ptp(score)==0):
            raise ValueError('Invalid validation map')
        fit_trial.write(directory/'score.proposals.json',proposals.propose(image,score,pitch))
        return prediction

    def run(self,trial):
        self.field_dirs = {}
        if hasattr(self.op,'features'):
            features = trial.stage('feature',self.jobs,self.extract)
            self.field_dirs = {f:path for (_,f),(path,_) in features.items()}
        pairs = [(g,a) for g in self.folds for a in self.design['arms']]
        self.fits = trial.stage('fit',pairs,self.fit)
        fits = {g:{a:self.fits[g,a][1] for a in self.design['arms']} for g in self.folds}
        for g,arms in fits.items():
            equal = ['coordinate_digest']
            if self.design['operator']!='depth':
                equal.append('feature_cache_hashes')
            if self.design['operator']=='head':
                equal.extend(['initialization','permutations'])
            if self.design['operator']=='examples':
                equal.extend(['weights','parent_state_hash'])
            if any(arms[self.control][k]!=arms[self.candidate][k] for k in equal):
                raise ValueError('Mismatched model controls for '+g)
        self.baselines = trial.stage('reference',self.jobs,self.baseline)
        cases = [(g,a+'-'+f) for g,f in self.jobs for a in self.design['arms']]
        self.predictions = trial.stage('predict',cases,self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        comparisons = trial_measure.summarize(fields,self.search,self.candidate,['parent',self.control])
        def masks(key):
            return {f:r['scores'][key]['whole'] for f,r in fields.items()}
        result = dict(candidate=self.candidate,control=self.control,comparisons=comparisons,fits=fits,
            control_effect=compare(masks('parent'),masks(self.control),self.folds),
            fields={f:trial_measure.field_report(r) for f,r in fields.items()})
        result.update(decide(comparisons,trial.registration['additional_endpoint']))
        for k,v in comparisons.items():
            print(self.candidate,'vs',k,v['estimate']['delta'],flush=True)
        return result


def decide(comparisons,endpoint):
    if len(comparisons)!=2 or 'parent' not in comparisons:
        raise ValueError('Both controls are required')
    dice = all(v['estimate']['delta']['dice']>0 for v in comparisons.values())
    extra = None if endpoint is None else all(v['metrics'][endpoint] is not None and v['metrics'][endpoint]>0
                                               for v in comparisons.values())
    return dict(mask_gain=dice,mechanism_gain=extra,prediction_met=dice and extra is not False)
