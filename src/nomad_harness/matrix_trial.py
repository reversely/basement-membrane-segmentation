"""Run every missing combination. Reuse only committed, exactly matched original-grid measurements."""
from pathlib import Path
import sqlite3

import numpy as np
from threadpoolctl import threadpool_limits

from . import (course_weights, depth_features, encoder, example_trial, factor_trial, fit_trial, head_models,
               head_trial, map_evidence, matrix_design, matrix_operator, metrics, proposals, score_review,
               trial_control, trial_measure)
from .data import MARKED, ROOT, study_field
from .discontinuity import archive
from .provenance import verify_runtime
from .trial_control import PUBLIC, PRIVATE, Trial, digest, read, slug, source


def committed(name,stages):
    trial = Trial(name,read(PUBLIC/name/'registration.json'))
    path = PRIVATE/name/'ledger.sqlite'
    db = sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        if db.execute('SELECT state FROM study').fetchone()[0]!='complete':
            raise ValueError('Incomplete single-arm comparison')
        return {(r['phase'],r['fold'],r['method']):trial.validated(r)
                for r in db.execute('SELECT * FROM jobs') if r['phase'] in stages}
    finally:
        db.close()


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    program = PUBLIC.parent/'cycles'/slug(d['cycle'])
    policy = read(program/'combinations.json')
    group = matrix_design.groups(read(program/'plan.json'),policy)[name]
    review = read(program/'matrices'/name/'review.json')
    if (set(d['arms'])!={k for k,parts in group['cells'].items() if len(parts)>1}
            or d['group']!=digest(group) or d['review']!=digest(review) or d['search']!=group['search']
            or d['study']!=group['study'] or d['seed_offset']!=group['offset']
            or d['limits']!=dict(policy['limits'],max_fits=group['fits'])):
        raise ValueError('The matrix must preserve every registered cell')
    root = ROOT/'.nomad'/slug(d['study'])
    config = read(root/'config.json')
    verify_runtime(config['runtime'])
    if config['scope']!='development':
        raise ValueError('The interaction matrix uses development comparisons only')
    files = [__file__,*(m.__file__ for m in (course_weights,depth_features,example_trial,factor_trial,head_models,
           head_trial,map_evidence,matrix_design,matrix_operator,proposals,trial_measure))]
    registration = dict(design=d,controller=source(trial_control.__file__),protocol=source(folder/'protocol.md'),
                        rules=source(program/'combinations.md'),policy=digest(policy),review=digest(review),
                        matrix=group,encoder=digest(config['encoder_identity']),
                        sources={Path(f).name:source(f) for f in files})
    worker = Matrix(root,config,d,group)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,registration).perform(action,worker.run)


class Matrix:
    def __init__(self,root,config,d,group):
        self.root,self.config,self.d,self.group = root,config,d,group
        self.sources = {k:score_review.outcome(a['trial']) for k,a in group['factors'].items()}
        self.parents = next(iter(self.sources.values()))[0]['inputs']
        self.folds = {k:sorted(v['receipt']['fields']) for k,v in self.parents.items()}
        self.jobs = [(g,f) for g,valid in self.folds.items() for f in valid]
        self.versions = {k:r['arm'] for k,r in group['factors'].items()}
        if 'examples' in self.sources:
            config['parent_heads'] = {g:str(archive(root,p['receipt']['fitted_state_hash']))
                                      for g,p in self.parents.items()}

    def features(self,field,image,depth):
        if not depth:
            v,r = encoder.open_cache(self.config['encoder_cache'],image,self.config['encoder_identity'])
            return v,r['sha256']
        key = ('feature',MARKED[field]['group'],field)
        path,_ = self.stored['depth'][key]
        return depth_features.open_tokens(self.config,image,self.group['search'],field,self.versions['depth'],path)

    def prepare(self,g,f,directory):
        base = self.parents[g]['receipt']
        if f not in base['train_fields']:
            raise ValueError('Disallowed training field')
        x,y,ids,mask,h = head_trial.sample(self.config,f,self.d['seed_offset'])
        arrays = dict(original=x,labels=y,indices=ids)
        logs = dict(original=h)
        if 'depth' in self.sources:
            image,_ = trial_measure.clean(self.config,f)
            tokens,logs['depth'] = self.features(f,image,True)
            arrays['depth'] = np.column_stack((x[:,:head_models.NATIVE],encoder.sample_features(tokens,image.shape,ids)))
        teacher = example_trial._parent(self.config,g)[0] if 'examples' in self.sources else None
        for factor in self.sources:
            ref = self.sources[factor][1]['results']['fits'][g][self.versions[factor]]
            if ref['feature_cache_hashes'][f]!=logs['depth' if factor=='depth' else 'original']:
                raise ValueError('The input representation differs from a single-change arm')
            if factor in ('course','examples'):
                role = 'painted' if factor=='course' else 'unmarked'
                weights,info = factor_trial.fit_weights({role:self.versions[factor]},mask,ids,x,teacher,
                                                    int(f[1:])+self.d['seed_offset'])
                k = 'candidate_sha256' if factor=='course' else 'hard_digest'
                if info[role][k]!=ref['weights'][f][k]:
                    raise ValueError('A weight assignment differs from the original single change')
                arrays[factor] = weights
                logs[factor] = info[role][k]
        np.savez(directory/'rows.npz',**arrays)
        return logs

    def fit(self,g,arm,directory):
        parts = self.group['cells'][arm]
        training = self.parents[g]['receipt']['train_fields']
        x,y,ids,weights = {},{},{},[]
        for field in training:
            with np.load(self.inputs[g,field][0]/'rows.npz',allow_pickle=False) as data:
                x[field] = data['depth' if 'depth' in parts else 'original']
                y[field],ids[field] = data['labels'],data['indices']
                factors = [data[k] for k in parts if k in ('examples','course')]
                if factors:
                    weights.append(np.prod(factors,axis=0))
        coords = digest({f:v.tolist() for f,v in ids.items()})
        if coords!=self.parents[g]['receipt']['coordinate_digest']:
            raise ValueError('Matrix changed the original sampling')
        activation = self.versions.get('head') if 'head' in parts else None
        fit = matrix_operator.fit(list(x.values()),list(y.values()),weights,activation,
                                   self.d['seed_offset'],directory,fit_trial.progress)
        if activation:
            ref = self.sources['head'][1]['results']['fits'][g][activation]
            if any(fit[k]!=ref[k] for k in ('seed','initialization','permutations')):
                raise ValueError('Initialization or row order changed with the additional factor')
        state = matrix_operator.load(directory,fit)
        maps,masks,errors = {},{},{}
        for field in training:
            fit_trial.progress('Calibrating '+arm+' on '+field)
            image,masks[field],pitch = study_field(field,Path(self.config['data_root']))
            tokens,h = self.features(field,image,'depth' in parts)
            if h!=self.inputs[g,field][1]['depth' if 'depth' in parts else 'original']:
                raise ValueError('Calibration feature changed')
            maps[field] = matrix_operator.score(tokens,image,pitch,state,activation)
            if activation:
                actual = maps[field].ravel()[ids[field]]
                expected = head_models.direct(x[field],state,activation)
                if not np.allclose(actual,expected,atol=2e-5,rtol=2e-5):
                    raise ValueError('Dense and direct matrix logits differ')
                errors[field] = float(np.max(abs(actual-expected)))
        threshold = metrics.calibrate(maps,masks,{f:MARKED[f]['group'] for f in training})
        if not np.isfinite(threshold):
            raise ValueError('Invalid training threshold')
        return dict(fit,arm=arm,fold=g,coordinate_digest=coords,threshold=threshold,projection_errors=errors,
                    train_fields=training,validation_fields=self.folds[g])

    def predict(self,g,task,directory):
        arm,field = task.rsplit('-',1)
        path,fit = self.fits[g,arm]
        if field not in fit['validation_fields'] or field in fit['train_fields'] or fit['arm']!=arm or fit['fold']!=g:
            raise ValueError('Wrong held-out field for this cell')
        state = matrix_operator.load(path,fit)
        image,pitch = trial_measure.clean(self.config,field)
        tokens,h = self.features(field,image,'depth' in self.group['cells'][arm])
        score = matrix_operator.score(tokens,image,pitch,state,fit['activation'])
        trial_measure.seal(directory,'score',image,pitch,score)
        return dict(field=field,arm=arm,fold=g,threshold=fit['threshold'],features=h,
                    fitted_state_hash=fit['fitted_state_hash'])

    def evaluate(self,g,f,directory):
        maps,expected = {},{}
        for factor,arm in self.versions.items():
            data = self.stored[factor]
            row = self.sources[factor][1]['results']['fields'][f]
            course = factor=='course'
            if 'parent' not in maps:
                path,cutoffs = data['reference',g,f]
                k = 'original' if course else 'parent'
                maps['parent'] = path,k,cutoffs[k]
                expected['parent'] = row['metrics'][k]['whole']
            path,predicted = data['predict',g,arm+'-'+f]
            _,fit = data['fit',g,arm]
            if fit['fitted_state_hash']!=predicted['fitted_state_hash']:
                raise ValueError('Unbound source prediction')
            k = 'original-'+arm if course else arm
            maps[factor] = path,'native' if course else 'score',row['thresholds'][k]
            expected[factor] = row['metrics'][k]['whole']
        for arm in self.d['arms']:
            path,prediction = self.predictions[g,arm+'-'+f]
            maps[arm] = path,'score',prediction['threshold']
        if set(maps)!=set(self.group['cells']):
            raise ValueError('Missing factorial comparison')
        return trial_measure.evaluate(self.config,f,directory,maps,self.group['primary'],expected)

    def run(self,trial):
        self.stored = {k:committed(v['trial'],('feature','predict','fit','reference'))
                       for k,v in self.group['factors'].items()}
        jobs = [(g,f) for g,p in self.parents.items() for f in p['receipt']['train_fields']]
        self.inputs = trial.stage('prepare',jobs,self.prepare)
        self.fits = trial.stage('fit',[(g,a) for g in self.folds for a in self.d['arms']],self.fit)
        self.predictions = trial.stage('predict',[(g,a+'-'+f) for g,f in self.jobs for a in self.d['arms']],self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        primary,best = self.group['primary'],self.group['best_single']
        effects,interactions,pairs = matrix_design.contrasts(self.group['cells'],fields,self.folds,best)
        measures = trial_measure.summarize(fields,self.d['search'],primary,['parent',best])
        accepted = [k for k,v in effects.items() if len(self.group['cells'][k])>1
                    and v['best']['delta']['dice']>0 and all(c['delta']['dice']>0 for c in v['additions'].values())]
        return dict(candidate=primary,control=best,comparisons=measures,accepted=sorted(accepted),
                    effects=effects,interactions=interactions,conditional=pairs,
                    mask_gain=effects[primary]['best']['delta']['dice']>0,prediction_met=primary in accepted,
                    fields={f:trial_measure.field_report(r) for f,r in fields.items()},
                    fits={g:{a:self.fits[g,a][1] for a in self.d['arms']} for g in self.folds})
