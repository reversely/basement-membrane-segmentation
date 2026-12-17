"""Run the union of admitted joint hypotheses on the common five-region protocol."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import (course_trial, course_weights, encoder, example_trial, factor_trial, fit_trial, five_depth,
               five_models, five_trial, fixed_board, grid_features, head_models, head_trial, map_evidence,
               matrix_design, matrix_operator, matrix_trial, metrics, model_state, proposals,
               transfer_design, transfer_measure, trial_control, trial_measure)
from .data import GROUPS, MARKED, study_field
from .five_trial import GRIDS
from .trial_control import PUBLIC, Trial, digest, read, slug, source


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    program = PUBLIC.parent/'cycles'/slug(d['cycle'])
    assignment = read(program/'transfers'/slug(d['source_trial'])/'assignment.json')
    if d['proposal']!=name or d!=transfer_design.design(program,assignment):
        raise ValueError('Transfer does not match the funded assignment')
    # Re-open the same pinned reference and the exact fold specification as each single.
    first = next(iter(d['sources'].values()))['trial']
    base,_,config,benchmark,_ = five_trial.setup(first)
    folds = benchmark['plan']['folds']
    if (any(base[k]!=d[k] for k in ('parent','study','training','grid_study','search','seed_offset'))
            or digest(benchmark)!=read(PUBLIC/first/'registration.json')['reference']):
        raise ValueError('Fixed assignment does not match the reference')
    files = [__file__,*(m.__file__ for m in (course_trial,course_weights,example_trial,factor_trial,
           five_depth,five_models,five_trial,fixed_board,grid_features,head_models,head_trial,map_evidence,
           matrix_design,matrix_operator,matrix_trial,proposals,transfer_design,transfer_measure,trial_measure))]
    plan = dict(design=d,controller=source(trial_control.__file__),protocol=source(folder/'protocol.md'),
                reference=digest(benchmark),inputs=folds,encoder=digest(config['encoder_identity']),
                sources={Path(f).name:source(f) for f in files})
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,plan).perform(action,Transfer(d,config,folds).run)


class Transfer:
    def __init__(self,design,config,folds):
        self.d,self.config,self.folds = design,config,folds
        self.models = design['arms']
        self.sources = design['sources']
        self.jobs = [(g,f) for g,fp in sorted(folds.items()) for f in fp['test']]
        self.active = {p for arm in self.models for p in arm.split('-')}
        if (not self.active<=set(self.sources) or set(folds)!=set(GROUPS)
                or len(self.models)*len(folds)!=design['limits']['max_fits']):
            raise ValueError('Incomplete fixed source material or reservation')

    def load_sources(self):
        self.stored,self.releases = {},{}
        for factor,s in self.sources.items():
            phases = ['predict','refit','fit','calibrate']
            if factor=='depth' and factor in self.active:
                phases.append('feature')
            self.stored[factor] = matrix_trial.committed(s['trial'],phases)
            self.releases[factor] = read(PUBLIC/s['trial']/'results.json')['results']
            for g in self.folds:
                for arm in ('linear',s['arm']):
                    path,row = self.fitted(factor,g,arm)
                    expected = self.releases[factor]['fits'][g][arm]
                    calibration = self.stored[factor]['calibrate',g,arm][1]
                    if (dict(row,calibration=calibration)!=expected
                            or encoder.sha256(path/'state.npz')!=row['fitted_state_hash']
                            or row['coordinate_digest']!=self.folds[g]['coordinate_digest']
                            or row['train_fields']!=self.folds[g]['train'] or row['validation_fields']!=self.folds[g]['test']):
                        raise ValueError('The committed source differs from the released single')

    def fitted(self,factor,g,arm):
        # The depth worker commits the reference alongside the two layer readouts.
        phase = 'refit' if arm=='linear' and factor!='depth' else 'fit'
        return self.stored[factor][phase,g,arm]

    def depth(self,field):
        path,record = self.stored['depth']['feature',MARKED[field]['group'],field]
        arm = self.sources['depth']['arm']
        dense = np.load(path/(arm+'.npy'),mmap_mode='r',allow_pickle=False)
        return dense[record['indices']],dense,record['hashes'][arm]

    def prepare(self,g,f,directory):
        if f not in self.folds[g]['train'] or MARKED[f]['group']==g:
            raise ValueError('Cannot sample a validation field')
        x,y,ids,mask,h = head_trial.sample(self.config,f,self.d['seed_offset'])
        arrays = dict(original=x,labels=y,indices=ids)
        hashes = dict(original=h)
        if 'depth' in self.active:
            tokens,_,hashes['depth'] = self.depth(f)
            arrays['depth'] = np.column_stack((x[:,:head_models.NATIVE],encoder.sample_features(tokens,mask.shape,ids)))
        teacher = None
        if 'examples' in self.active:
            path,_ = self.fitted('examples',g,'linear')
            teacher = model_state.load_fitted(path/'state.npz','study')
        for factor in sorted(self.active):
            arm = self.sources[factor]['arm']
            ref = self.releases[factor]['fits'][g][arm]
            if ref['feature_hashes'][f]!=hashes['depth' if factor=='depth' else 'original']:
                raise ValueError('Different input tokens for '+factor)
            if factor in ('course','examples'):
                role = 'painted' if factor=='course' else 'unmarked'
                w,info = factor_trial.fit_weights({role:arm},mask,ids,x,teacher,int(f[1:])+self.d['seed_offset'])
                if digest(info)!=digest(ref['weights'][f]):
                    raise ValueError('Row assignment differs from the individual intervention')
                arrays[factor] = w
                hashes[factor] = digest(info)
        np.savez(directory/'rows.npz',**arrays)
        return hashes

    def fit(self,g,arm,directory):
        parts = arm.split('-')
        rows,labels,weights,coordinates = [],[],[],{}
        fp = self.folds[g]
        for field in fp['train']:
            with np.load(self.inputs[g,field][0]/'rows.npz',allow_pickle=False) as data:
                rows.append(data['depth' if 'depth' in parts else 'original'])
                labels.append(data['labels'])
                coordinates[field] = data['indices'].tolist()
                factors = [data[p] for p in parts if p in ('course','examples')]
                if factors:
                    weights.append(np.prod(factors,axis=0))
        if digest(coordinates)!=fp['coordinate_digest']:
            raise ValueError('Transfer changed the original sample draw')
        activation = self.sources['head']['arm'] if 'head' in parts else None
        fit = matrix_operator.fit(rows,labels,weights,activation,self.d['seed_offset'],directory,fit_trial.progress)
        if activation:
            ref = self.releases['head']['fits'][g][activation]
            if any(fit[k]!=ref[k] for k in ('seed','initialization','permutations')):
                raise ValueError('Different initialization or minibatch order')
        return dict(fit,variant=arm,fold=g,coordinate_digest=digest(coordinates),train_fields=fp['train'],
                    validation_fields=fp['test'],inputs={f:self.inputs[g,f][1] for f in fp['train']})

    def scores(self,g,arm,f,training):
        path,fit = self.fits[g,arm]
        if (fit['fold']!=g or fit['variant']!=arm or f not in fit['train_fields' if training else 'validation_fields']
                or (MARKED[f]['group']==g)==training):
            raise ValueError('Wrong model or prediction role')
        state = matrix_operator.load(path,fit)
        image,pitch = trial_measure.clean(self.config,f)
        middle = 'depth' in arm.split('-')
        if middle:
            original,dense,h = self.depth(f)
        else:
            original,dense,hashes = five_models.features(self.config,f,image)
            h = hashes['original']
        if training and h!=fit['inputs'][f]['depth' if middle else 'original']:
            raise ValueError('Changed features during calibration')
        error = None
        if fit['activation']:
            maps = five_models.both(image,pitch,original,dense,state,fit['activation'],self.config['stride'])
            if training:
                with np.load(self.inputs[g,f][0]/'rows.npz',allow_pickle=False) as data:
                    rows = data['depth' if middle else 'original']
                    expected = head_models.direct(rows,state,fit['activation'])
                    actual = maps['original'].ravel()[data['indices']]
                if not np.allclose(actual,expected,atol=2e-5,rtol=2e-5):
                    raise ValueError('Training rows and dense nonlinear scores diverged')
                error = float(np.max(abs(actual-expected)))
        else:
            maps = dict(original=encoder.predict_from_tokens(original,image,pitch,state),
                        overlap=grid_features.predict(state,image,pitch,dense,stride=self.config['stride']))
        return maps,h,error

    def calibrate(self,g,arm,directory):
        training = self.folds[g]['train']
        scores,masks,errors = {k:{} for k in GRIDS},{},{}
        for f in training:
            fit_trial.progress('Calibrating both grids on '+f)
            maps,_,errors[f] = self.scores(g,arm,f,True)
            _,masks[f],_ = study_field(f,Path(self.config['data_root']))
            for k in GRIDS:
                scores[k][f] = maps[k]
        groups = {f:MARKED[f]['group'] for f in training}
        thresholds = {k:metrics.calibrate(scores[k],masks,groups) for k in GRIDS}
        if not all(np.isfinite(x) for x in thresholds.values()):
            raise ValueError('Training cutoff is invalid')
        return dict(thresholds=thresholds,projection_errors=errors,fitted_state_hash=self.fits[g,arm][1]['fitted_state_hash'])

    def predict(self,g,task,directory):
        arm,f = task.rsplit('-',1)
        image,pitch = trial_measure.clean(self.config,f)
        maps,h,_ = self.scores(g,arm,f,False)
        for grid,values in maps.items():
            trial_measure.seal(directory,grid,image,pitch,values)
        return dict(features=h,**self.calibration[g,arm][1])

    def run(self,trial):
        self.load_sources()
        self.inputs = trial.stage('prepare',[(g,f) for g,fp in self.folds.items() for f in fp['train']],self.prepare)
        self.fits = trial.stage('fit',[(g,a) for g in self.folds for a in self.models],self.fit)
        self.calibration = trial.stage('calibrate',list(self.fits),self.calibrate)
        self.predictions = trial.stage('predict',[(g,a+'-'+f) for g,f in self.jobs for a in self.models],self.predict)
        return transfer_measure.measure(self,trial)
