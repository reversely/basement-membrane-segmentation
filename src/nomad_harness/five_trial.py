"""Matched fixed tests on every acquisition group, isolated from adaptive release."""
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from . import (course_trial, course_weights, example_trial, factor_trial, five_models, five_policy, fit_trial,
               fixed_overlap, grid_evaluation, grid_features, head_models, head_trial, map_evidence, methods,
               metrics, model_state, proposals, trial_control, trial_measure)
from .comparisons import compare
from .data import GROUPS, MARKED, ROOT, study_field
from .discontinuity import archive
from .encoder import predict_from_tokens, sha256
from .provenance import verify_runtime
from .trial_control import PUBLIC, Trial, digest, read, slug, source
from .valency import write


GRIDS = ('original','overlap')


def key(arm,grid):
    return grid+'-'+arm


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d['operator']!='five-region':
        raise ValueError('Invalid fixed-score assignment')
    area = PUBLIC.parent/'cycles'/slug(d['cycle'])
    parent = slug(d['source_trial'])
    policy = read(area/'five-region.json')
    assignment = read(area/'assignments'/(parent+'.json'))
    prior = read(PUBLIC/parent/'registration.json')
    original = prior['design']
    if (digest(assignment)!=d['assignment'] or assignment['screening']!=five_policy.screen(parent)
            or not assignment['screening']['qualifies'] or assignment['decision']['action']!='evaluate'
            or assignment['policy']!=digest(dict(policy=policy,protocol=source(area/'five-region.md')))
            or d['study']!=policy['benchmark'] or d['training']!=policy['original'] or d['search']!='all'
            or d['grid_study']!=policy['feature_source'] or d['limits']!=policy['limits']
            or d['arms']!=['linear',*original['arms']] or d['parent']!=policy['reference']
            or [d['control'],d['primary']]!=original['arms'] or d['seed_offset']!=original['seed_offset']
            or d['factor']!=original['operator'] or d['area']!=original['area']):
        raise ValueError('Unapproved five-region assignment')
    if len(d['arms'])*len(GROUPS)>d['limits']['max_fits']:
        raise ValueError('The whole experiment must fit in the reservation')
    root = ROOT/'.nomad'/slug(d['study'])
    reports = ROOT/'artifacts'/'reports'
    config = read(root/'config.json')
    verify_runtime(config['runtime'])
    receipts = reports/slug(d['training'])/'receipts.json'
    benchmark = read(reports/d['study']/'comparison.json')
    if (benchmark!=read(root/'overlap/results.json') or
            benchmark['plan']!=fixed_overlap.design(root,config,receipts) or
            benchmark['plan']['method']!=d['parent']):
        raise ValueError('The reference differs from the fixed study')
    inputs = read(receipts)
    matched = {}
    for fold,fp in benchmark['plan']['folds'].items():
        saved = benchmark['outputs'][fold]
        row, = [r for r in inputs.values() if r['fold']==fold and r['method']==d['parent']]
        if (set(fp['train'])!={f for f,v in MARKED.items() if v['group']!=fold}
                or set(fp['test'])!={f for f,v in MARKED.items() if v['group']==fold}
                or set(saved['fields'])!=set(fp['test']) or saved['fold']!=fp
                or set(row['training_coordinates'])!=set(fp['train'])
                or set(saved['features'])!=set(MARKED)):
            raise ValueError('Incomplete group coverage')
        if matched and matched!=saved['features']:
            raise ValueError('Image features differed between folds')
        matched = saved['features']
        fp['coordinate_digest'] = digest(row['training_coordinates'])
        for item in saved['fields'].values():
            archive(root,item['artifact'])
    config.update(matched_features=matched,stride=benchmark['plan']['stride'],
                  grid_sources=[root/'overlap/features',ROOT/'.nomad'/d['grid_study']/'grid/features'])
    return d,root,config,benchmark,assignment


def run(name,action):
    design,root,config,benchmark,assignment = setup(name)
    files = [__file__,*(m.__file__ for m in (five_models,grid_features,head_models,head_trial,course_trial,
        example_trial,course_weights,factor_trial,grid_evaluation,map_evidence,proposals,trial_measure,fixed_overlap))]
    plan = dict(design=design,controller=source(trial_control.__file__),protocol=source(PUBLIC/name/'protocol.md'),
                assignment=digest(assignment),reference=digest(benchmark),inputs=benchmark['plan']['folds'],
                encoder=digest(config['encoder_identity']),sources={Path(f).name:source(f) for f in files})
    pipeline = Comparison(design,root,config,benchmark)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,plan).perform(action,pipeline.run)


class Comparison:
    def __init__(self,design,root,config,benchmark):
        self.d,self.root,self.config,self.b = design,root,config,benchmark
        self.folds = benchmark['plan']['folds']
        self.arms = design['arms']
        self.kind = design['factor']
        self.primary = design['primary']
        self.control = design['control']
        if self.kind not in ('head','examples','course'):
            raise ValueError('No fixed operator registered for '+self.kind)
        self.jobs = [(g,f) for g,p in sorted(self.folds.items()) for f in p['test']]

    def model(self,arm,path):
        if arm!='linear' and self.kind=='head':
            return head_models.load(path/'state.npz')
        return model_state.load_fitted(path/'state.npz','study')

    def fit(self,group,arm,directory):
        fp = self.folds[group]
        rows,labels,coordinates,hashes,weights,stats = {},{},{},{},{},{}
        recipe = {}
        parent = None
        if arm!='linear' and self.kind=='examples':
            parent = self.model('linear',self.reference[group,'linear'][0])
            recipe['unmarked'] = arm
        if arm!='linear' and self.kind=='course':
            recipe['painted'] = arm
        for field in fp['train']:
            fit_trial.progress('Sampling '+field)
            x,y,ids,mask,h = head_trial.sample(self.config,field,self.d['seed_offset'])
            rows[field],labels[field],coordinates[field],hashes[field] = x,y,ids.tolist(),h
            if recipe:
                weights[field],stats[field] = factor_trial.fit_weights(recipe,mask,ids,x,parent,
                                                                    int(field[1:])+self.d['seed_offset'])
        if digest(coordinates)!=fp['coordinate_digest']:
            raise ValueError('Training coordinates changed')
        x,y = np.concatenate(list(rows.values())),np.concatenate(list(labels.values()))
        path = directory/'state.npz'
        if arm!='linear' and self.kind=='head':
            state,info = head_models.fit(x,y,arm,self.d['seed_offset'],fit_trial.progress)
            np.savez_compressed(path,**state)
        else:
            scaler = StandardScaler().fit(x)
            if parent and (not np.array_equal(parent.scaler.mean_,scaler.mean_)
                            or not np.array_equal(parent.scaler.scale_,scaler.scale_)):
                raise ValueError('Different unweighted scalers')
            head = LogisticRegression(C=1,solver='lbfgs',max_iter=1000,random_state=0)
            head.fit(scaler.transform(x),y.astype(int),sample_weight=np.concatenate(list(weights.values()))
                     if weights else None)
            if head.n_iter_[0]>=head.max_iter:
                raise ValueError('Unconverged five-region fit')
            model_state.save_fitted(path,methods.Fitted('W+E',scaler,head))
            info = dict(weights=stats,iterations=int(head.n_iter_[0]))
        return dict(variant=arm,fold=group,train_fields=fp['train'],validation_fields=fp['test'],
                    fitted_state_hash=sha256(path),coordinate_digest=digest(coordinates),
                    feature_hashes=hashes,**info)

    def scores(self,group,arm,field,training):
        path,receipt = self.fits[group,arm]
        if (sha256(path/'state.npz')!=receipt['fitted_state_hash'] or receipt['fold']!=group
                or receipt['variant']!=arm or field not in receipt['train_fields' if training else 'validation_fields']):
            raise ValueError('Wrong model or field role')
        model = self.model(arm,path)
        image,pitch = trial_measure.clean(self.config,field)
        original,dense,hashes = five_models.features(self.config,field,image)
        if training and receipt['feature_hashes'][field]!=hashes['original']:
            raise ValueError('Training features changed')
        if self.kind=='head' and arm!='linear':
            maps = five_models.both(image,pitch,original,dense,model,arm,self.config['stride'])
        else:
            maps = dict(original=predict_from_tokens(original,image,pitch,model),
                        overlap=grid_features.predict(model,image,pitch,dense,stride=self.config['stride']))
        return maps,hashes

    def calibrate(self,group,arm,directory):
        training = self.folds[group]['train']
        masks,hashes,errors = {},{},{}
        scores = {k:{} for k in GRIDS}
        for field in training:
            fit_trial.progress('Calibrating both grids on '+field)
            maps,hashes[field] = self.scores(group,arm,field,True)
            if self.kind=='head' and arm!='linear':
                x,_,ids,masks[field],h = head_trial.sample(self.config,field,self.d['seed_offset'])
                model = self.model(arm,self.fits[group,arm][0])
                actual = maps['original'].ravel()[ids]
                expected = head_models.direct(x,model,arm)
                if h!=hashes[field]['original'] or not np.allclose(actual,expected,atol=2e-5,rtol=2e-5):
                    raise ValueError('Different direct and dense predictions')
                errors[field] = float(np.max(np.abs(expected-actual)))
            else:
                _,masks[field],_ = study_field(field,Path(self.config['data_root']))
            for grid in GRIDS:
                scores[grid][field] = maps[grid]
        groups = {f:MARKED[f]['group'] for f in training}
        thresholds = {}
        for grid in GRIDS:
            fit_trial.progress('Selecting the training cutoff on '+grid)
            thresholds[grid] = metrics.calibrate(scores[grid],masks,groups)
            if not np.isfinite(thresholds[grid]):
                raise ValueError('Invalid training threshold')
        return dict(thresholds=thresholds,features=hashes,projection_errors=errors,
                    fitted_state_hash=self.fits[group,arm][1]['fitted_state_hash'])

    def predict(self,group,task,directory):
        arm,field = task.split('-')
        image,pitch = trial_measure.clean(self.config,field)
        if arm=='archive':
            fp,saved = self.folds[group],self.b['outputs'][group]
            for grid,h in (('original',fp['parent']),('overlap',saved['fields'][field]['artifact'])):
                with np.load(archive(self.root,h),allow_pickle=False) as maps:
                    trial_measure.seal(directory,grid,image,pitch,maps[field])
            return dict(thresholds=dict(original=fp['parent_threshold'],overlap=saved['threshold']))
        maps,hashes = self.scores(group,arm,field,False)
        for grid,values in maps.items():
            trial_measure.seal(directory,grid,image,pitch,values)
        return dict(thresholds=self.calibration[group,arm][1]['thresholds'],features=hashes,
                    fitted_state_hash=self.fits[group,arm][1]['fitted_state_hash'])

    def evaluate(self,group,field,directory):
        maps = {}
        reference = self.b['results']['fields'][field]
        for arm in ['archive',*self.arms]:
            path,r = self.predictions[group,arm+'-'+field]
            for grid in GRIDS:
                maps[key(arm,grid)] = path,grid,r['thresholds'][grid]
        expected = {'original-archive':reference['parent'],'overlap-archive':reference['changed']}
        return trial_measure.evaluate(self.config,field,directory,maps,key(self.primary,'overlap'),
                                      expected,course_trial.longest_missed)

    def run(self,trial):
        self.reference = trial.stage('refit',[(g,'linear') for g in GROUPS],self.fit)
        candidates = trial.stage('fit',[(g,a) for g in GROUPS for a in self.arms if a!='linear'],self.fit)
        self.fits = {**self.reference,**candidates}
        for g in GROUPS:
            records = [self.fits[g,a][1] for a in self.arms]
            if any(r['feature_hashes']!=records[0]['feature_hashes'] for r in records):
                raise ValueError('Features differ across controls')
            if self.kind=='head' and any(records[1][k]!=records[2][k] for k in ('initialization','permutations')):
                raise ValueError('Classifier arms differ in more than activation')
        self.calibration = trial.stage('calibrate',list(self.fits),self.calibrate)
        self.predictions = trial.stage('predict',[(g,a+'-'+f) for g,f in self.jobs
                                                for a in ['archive',*self.arms]],self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        primary = key(self.primary,'overlap')
        comparators = [k for k in next(iter(fields.values()))['scores'] if k!=primary]
        comparisons = trial_measure.summarize(fields,self.d['search'],primary,comparators)
        def masks(k):
            return {f:r['scores'][k]['whole'] for f,r in fields.items()}
        effects = {arm:compare(masks(key(arm,'original')),masks(key(arm,'overlap')),GROUPS)
                   for arm in ['archive',*self.arms]}
        interactions = {arm:effects[self.primary]['delta']['dice']-effects[arm]['delta']['dice']
                        for arm in effects if arm!=self.primary}
        gains = {arm:comparisons[key(arm,'overlap')]['estimate']['delta']['dice']
                 for arm in effects if arm!=self.primary}
        print('Five-region Dice changes',gains,flush=True)
        return dict(candidate=primary,control=key(self.control,'overlap'),comparisons=comparisons,
                    grid_effects=effects,interactions=interactions,reference='overlap-archive',
                    mask_gain=gains['archive']>0,prediction_met=min(gains.values())>0,
                    fits={g:{a:dict(self.fits[g,a][1],calibration=self.calibration[g,a][1]) for a in self.arms}
                          for g in GROUPS},fields={f:trial_measure.field_report(r) for f,r in fields.items()})
