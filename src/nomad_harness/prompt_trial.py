"""Blind native predictions from a three-image support set, with staged release of all arms."""
from pathlib import Path
import subprocess
import tempfile
import time

import numpy as np
from threadpoolctl import threadpool_limits

from . import (course_trial, five_trial, grid_evaluation, loss_fitting, map_evidence, matrix_trial,
               metrics, prompt_design, prompt_measure, proposals, trial_control, trial_measure)
from .data import GROUPS, MARKED, ROOT, study_field
from .encoder import sha256
from .ledger import digest_bytes
from .trial_control import PUBLIC, digest, read, slug, source, write


STUDY = prompt_design.STUDY


def registration(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    if d['proposal']!=name or d!=prompt_design.design(root):
        raise ValueError('Unbound CoFi transfer')
    parent = PUBLIC/d['source_trial']
    base = read(parent/'registration.json')
    outcome = read(parent/'results.json')
    if (digest(base)!=outcome['registration'] or outcome['result_digest']!=d['motivation']['result']
            or digest(outcome['results'])!=outcome['result_digest']):
        raise ValueError('Incorrect fixed parent evidence')
    files = [__file__,*(m.__file__ for m in (prompt_measure,prompt_design,grid_evaluation,loss_fitting,
                     trial_measure,course_trial,metrics,map_evidence,matrix_trial,proposals))]
    return dict(design=d,protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
                reference=digest(base),inputs=digest(MARKED),controls=['overlap-archive',d['motivation']['arm'],
                d['raw_parent'],*d['safeguards']],sources={Path(f).name:source(f) for f in files},
                worker={n:source(STUDY/n) for n in ('model_worker.py','upstream.py','uv.lock','pyproject.toml',
                                                    'checkpoints.py','reference.json','checkpoints.json')})


def run(name,action):
    reg = registration(name)
    d = reg['design']
    def execute(trial):
        return Study(trial).run()
    if action!='register':
        for asset in d['checkpoints'].values():
            path = ROOT/'.nomad/references/torch/checkpoints'/asset['file']
            if (not path.is_file() or path.is_symlink() or path.stat().st_size!=asset['bytes']
                    or sha256(path)!=asset['sha256']):
                raise ValueError('Verify official pretrained models with the headed CoFi preparation command')
    with threadpool_limits(limits=2,user_api='blas'):
        loss_fitting.NumericTrial(name,reg).perform(action,execute)


class Study:
    def __init__(self,trial):
        self.trial,self.d = trial,trial.design
        self.parent,_,self.config,_,_ = five_trial.setup(self.d['source_trial'])
        self.prior = matrix_trial.committed(self.d['source_trial'],{'predict'})
        self.released = read(PUBLIC/self.d['source_trial']/'results.json')['results']
        self.jobs = [(g,f) for g,fp in self.d['folds'].items() for f in fp['test']]
        if set(self.jobs)!={(m['group'],f) for f,m in MARKED.items()}:
            raise ValueError('Missing held-out group')

    def invoke(self,action,inputs,out,seed,**kwargs):
        d = self.d
        spec = {k:d[k] for k in ('training','filters','decoder','checkpoints','threads')}
        spec.update(action=action,seed=seed,**kwargs)
        write(inputs/'input.json',spec)
        start = time.monotonic()
        subprocess.run(['uv','run','--directory',str(STUDY),'--locked','python','-X','utf8','-u',
                        'model_worker.py',str(inputs),str(out)],check=True,timeout=d['limits'][action+'_seconds'])
        result = read(out/'model.json')
        elapsed = time.monotonic()-start
        if (result['action']!=action or result['seed']!=seed or not 0<result['cpu_seconds']
                or result['cpu_seconds']>elapsed*max(self.d['threads']+2,8)):
            raise ValueError('Inconsistent worker identity or resource receipt')
        self.trial.ledger.event('isolated_cpu',dict(action=action,cpu=result['cpu_seconds']))
        return dict(result,worker_seconds=elapsed)

    def fit(self,group,arm,out):
        if arm!=self.d['raw_parent']:
            raise ValueError('Every decoder must share the same fitted coarse model')
        fold = self.d['folds'][group]
        rows = {}
        for f in fold['train']:
            if MARKED[f]['group']==group:
                raise ValueError('Leaked validation support')
            image,mask,_ = study_field(f,Path(self.config['data_root']))
            rows[f+'-image'],rows[f+'-mask'] = image,mask
        with tempfile.TemporaryDirectory(prefix='nomad-three-') as tmp:
            inputs = Path(tmp)
            np.savez(inputs/'support.npz',**rows)
            result = self.invoke('fit',inputs,out,fold['fit_seed'],train=fold['train'])
        n = self.d['training']['epochs']
        if (result['train']!=fold['train'] or len(result['epochs'])!=n or result['updates']!=len(fold['train'])*n
                or any(not np.isfinite(v) for epoch in result['epochs'] for v in epoch.values())
                or sha256(out/'trained.pth')!=result['fitted_state_hash']):
            raise ValueError('Changed support, training budget or state')
        return dict(result,group=group,held_out=fold['test'])

    def predict(self,group,field,out):
        fold = self.d['folds'][group]
        model,fit = self.fits[group,self.d['raw_parent']]
        if (field not in fit['held_out'] or field in fit['train'] or fit['group']!=group
                or fit['train']!=fold['train'] or fit['held_out']!=fold['test']):
            raise ValueError('Wrong support model')
        image,pitch = trial_measure.clean(self.config,field)
        with tempfile.TemporaryDirectory(prefix='nomad-clean-') as tmp:
            inputs = Path(tmp)
            np.save(inputs/'field.npy',image,allow_pickle=False)
            result = self.invoke('predict',inputs,out,fold['point_seeds'][field],weights=str(model/'trained.pth'),
                                 image_hash=digest_bytes(image.tobytes()),state_hash=fit['fitted_state_hash'])
        if (result['image_hash']!=MARKED[field]['image']['sha256_uint8_c_order']
                or result['state_hash']!=fit['fitted_state_hash'] or result['mask_threshold']!=0
                or set(result['prompts'])!={'source','unpruned','protected'}):
            raise ValueError('Different native input or incomplete prompt arms')
        cutoffs = {}
        for arm in self.d['arms']:
            z = np.load(out/(arm+'.npy'),allow_pickle=False)
            decoder = arm in result['prompts']
            if z.dtype!=np.float32 or z.shape!=image.shape or not np.isfinite(z).all():
                raise ValueError('Invalid native map')
            cutoff = result['mask_threshold'] if decoder else self.d['filters'][
                     'extent_threshold' if arm=='extent' else 'threshold']
            if decoder:
                recorded = np.load(out/(arm+'-mask.npy'),allow_pickle=False)
                if recorded.dtype!=bool or not np.array_equal(z>cutoff,recorded):
                    raise ValueError('Mismatch between native logits and binary mask')
                item = result['prompts'][arm]
                points,labels = item['points'],item['labels']
                if (len(points)!=len(labels) or any(t not in (0,1) for t in labels)
                        or any(labels.count(t)>self.d['decoder']['count'] for t in (0,1))
                        or any(not (0<=x<image.shape[1] and 0<=y<image.shape[0]) for x,y in points)):
                    raise ValueError('Invalid signed prompt set')
            rankable = bool(np.ptp(z)>0) and arm not in ('area','extent')
            if rankable and decoder:
                write(out/(arm+'.proposals.json'),proposals.propose(image,z,pitch))
            cutoffs[arm] = dict(above=cutoff,rankable=rankable)
        return dict(result,fold=group,field=field,cutoffs=cutoffs)

    def evaluate(self,group,field,out):
        arm = self.d['motivation']['arm']
        prediction = self.predictions[group,field]
        if prediction[1]['field']!=field or prediction[1]['fold']!=group:
            raise ValueError('Unpaired native evaluation')
        baseline = {k:self.prior['predict',group,k.removeprefix('overlap-')+'-'+field]
                    for k in ('overlap-archive',arm)}
        return prompt_measure.evaluate(self.config,field,out,prediction,self.released['fields'][field],baseline,arm)

    def run(self):
        self.fits = self.trial.stage('fit',[(g,self.d['raw_parent']) for g in GROUPS],self.fit)
        self.predictions = self.trial.stage('predict',self.jobs,self.predict)
        measured = self.trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:v for (_,f),(_,v) in measured.items()}
        result = prompt_measure.summarize(self.d,fields)
        result['fits'] = {g:r for (g,_),(_,r) in self.fits.items()}
        print('Paired native Dice', {a:v['candidate']['dice'] for a,v in result['stage_scores'].items()},flush=True)
        return result
