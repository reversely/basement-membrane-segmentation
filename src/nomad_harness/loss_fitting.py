"""Resolve a verified fit job, train with only its own inputs and recover a committed fit after interruption."""
import json
import math
from pathlib import Path
import shutil
import tempfile

import numpy as np
from sklearn.linear_model import LogisticRegression

from . import fixed_coding, head_models, loss_validation, methods, model_state, role_dispatch, role_numeric
from .encoder import sha256
from .trial_control import Trial, digest, write


WORKER = Path(__file__).with_name('loss_fit_worker.py')


class NumericTrial(Trial):
    def cost(self):
        cpu,wall = super().cost()
        costs = self.ledger.db.execute("SELECT detail FROM events WHERE kind='isolated_cpu'")
        return cpu+sum(json.loads(r[0])['cpu'] for r in costs),wall


def recipe(d):
    if d['factor']=='head':
        return dict(seed=d['seed_offset'],width=head_models.WIDTH,epochs=head_models.EPOCHS,
                    batch=head_models.BATCH,lr=0.001,weight_decay=0.01)
    if d['factor']=='depth':
        head = LogisticRegression(C=1,solver='lbfgs',max_iter=1000,random_state=0)
        return dict(C=head.C,max_iter=head.max_iter,tol=head.tol)
    raise ValueError('Unsupported readout')


def save_model(data,group,scaler,parent,arm,output,target,n_rows):
    def array(key,shape,dtype):
        return role_numeric.array(output/(key+'.npy'),shape,dtype)
    iterations = array('iterations',(),np.int64).item()
    original = data.committed['fit',group,data.arm][1]
    if data.head:
        count = head_models.EPOCHS
        state = dict(mean=scaler.mean_,scale=scaler.scale_)
        for key,shape in head_models.SHAPES.items():
            if key not in state:
                state[key] = array(key,shape,np.float32)
        initial = array('initialization',(32,),np.uint8).tobytes().hex()
        permutations = [z.tobytes().hex() for z in array('permutations',(count,32),np.uint8)]
        if (iterations!=count*math.ceil(n_rows/head_models.BATCH) or iterations!=original['iterations']
                or initial!=original['initialization'] or permutations!=original['permutations']):
            raise ValueError('Changed training order, initialization or update count')
        main = array('training_loss',(count,),np.float64).tolist()
        extra = array('penalties',(count,),np.float64).tolist()
        if arm=='unchanged' and (any(extra) or main!=original['training_loss'] or
                                 any(not np.array_equal(v,parent[k]) for k,v in state.items())):
            raise ValueError('Zero-weight neural fit did not reproduce its parent')
        if arm=='penalty' and not any(t>0 for t in extra):
            raise ValueError('No additional training signal')
        np.savez_compressed(target,**state)
        head_models.load(target)
        return dict(iterations=iterations,initialization=initial,permutations=permutations,
                    training_loss=main,penalties=extra,seed=original['seed'])
    head = LogisticRegression(C=1,solver='lbfgs',max_iter=1000,random_state=0)
    head.coef_ = array('coefficients',(1,head_models.DIM),np.float64)
    head.intercept_ = array('intercept',(1,),np.float64)
    head.n_iter_ = np.asarray([iterations],dtype=parent.head.n_iter_.dtype)
    if not 0<iterations<head.max_iter:
        raise ValueError('Invalid logistic update count')
    if arm=='unchanged' and any(not np.array_equal(getattr(head,k),getattr(parent.head,k))
                                for k in ('coef_','intercept_','n_iter_')):
        raise ValueError('Zero-weight logistic fit did not reproduce its parent')
    model_state.save_fitted(target,methods.Fitted('W+E',scaler,head))
    model_state.load_fitted(target,'study')
    return dict(iterations=iterations,training_loss=array('loss',(),np.float64).item(),
                gradient_norm=array('gradient_norm',(),np.float64).item(),block=original['block'])


def train_one(data,d,trial,arm,group,directory,invoke,patch):
    batch,scaler,parent,details = data.training(group)
    with tempfile.TemporaryDirectory(prefix='nomad-readout-') as tmp:
        root = Path(tmp)
        bundle,inputs,output = [root/k for k in ('source','data','out')]
        inputs.mkdir()
        np.savez(inputs/'rows.npz',**batch)
        write(inputs/'recipe.json',recipe(d))
        loss_validation.bundle(bundle,WORKER,patch)
        limit = d['limits']['fit_seconds']
        usage = invoke(bundle,inputs,output,d['recipe']['activation'],limit)
        trial.ledger.event('isolated_cpu',dict(group=group,arm=arm,cpu=usage['cpu_seconds']))
        target = directory/'state.npz'
        params = save_model(data,group,scaler,parent,arm,output,target,len(batch['x']))
        return dict(variant=data.arm,objective_arm=arm,fold=group,revision=d['revision'],
                    fitted_state_hash=sha256(target),source=digest(patch),**params,**details,
                    cpu_seconds=usage['cpu_seconds'],seconds=usage['wall_seconds'])


class FitJobs:
    def __init__(self,store,assignment,trial,inputs,invoke):
        self.store,self.assignment,self.trial,self.inputs,self.invoke = store,assignment,trial,inputs,invoke
        self.key = fixed_coding.scope(assignment)
        self.alias = fixed_coding.aliases(assignment)
        self.design = trial.design

    def __call__(self,group,arm,directory):
        d = self.design
        identifier = self.key+'-objective/'+arm+'/'+self.alias[group]
        row = self.store.db.execute('SELECT * FROM fit_jobs WHERE id=?',(identifier,)).fetchone()
        if (not row or row['revision']!=d['revision'] or row['split']!=self.alias[group] or row['arm']!=arm
                or row['state']=='blocked'):
            raise ValueError('No authorized implementation job')
        patch = self.store.fit_source(identifier)
        limit = d['limits']['max_attempts']
        parts = role_dispatch.read_parts(self.store,identifier)
        if parts:
            # A fit may have committed in the scoped store just before the outer trial lost its lease.
            old = parts['model']
            path = (self.trial.root/old['location']).resolve()
            if (not path.is_relative_to(self.trial.root.resolve()) or old['revision']!=d['revision']
                    or old['source']!=digest(patch) or old['objective_arm']!=arm or old['fold']!=group
                    or sha256(path)!=old['fitted_state_hash']):
                raise ValueError('Changed objective checkpoint')
            shutil.copyfile(path,directory/'state.npz')
            if row['state']!='committed':
                attempt = self.store.db.execute('SELECT fence FROM fit_attempts WHERE job=? AND ended IS NULL',
                                                (identifier,)).fetchone()
                role_dispatch.finish(self.store,self.key,identifier,attempt['fence'],['model'],limit)
            return old
        fence = role_dispatch.lease(self.store,self.key,identifier,limit)
        if not fence:
            raise RuntimeError('Implementation fit budget exhausted')
        try:
            receipt = train_one(self.inputs,d,self.trial,arm,group,directory,self.invoke,patch)
            receipt['location'] = (directory/'state.npz').relative_to(self.trial.root).as_posix()
            role_dispatch.checkpoint(self.store,self.key,identifier,fence,'model',receipt)
        except Exception as error:
            role_dispatch.finish(self.store,self.key,identifier,fence,['model'],limit,error)
            raise
        role_dispatch.finish(self.store,self.key,identifier,fence,['model'],limit)
        return receipt
