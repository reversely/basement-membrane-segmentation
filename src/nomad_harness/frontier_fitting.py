"""Train the registered head on verified paired inputs. Only numeric rows cross the fit boundary."""
from pathlib import Path
import shutil
import tempfile

import numpy as np
from sklearn.preprocessing import StandardScaler

from . import (encoder, frontier_weights, head_models, loss_fitting, loss_transport, loss_validation,
               matrix_trial, objective_fitting)
from .data import GROUPS
from .ledger import digest_bytes
from .trial_control import digest, write


WORKER = Path(__file__).with_name('frontier_worker.py')
PAIRED = ('split','reversed')


def fingerprint(arrays):
    return {k:digest_bytes(v.tobytes()) for k,v in arrays.items()}


def average(depth,original):
    if depth.shape!=original.shape or not np.array_equal(depth[:,:head_models.NATIVE],original[:,:head_models.NATIVE]):
        raise ValueError('Rows disagree on native features')
    return (depth+original)/2


def restore(path,record):
    target = path/'state.npz'
    if encoder.sha256(target)!=record['fitted_state_hash']:
        raise ValueError('Different classifier state')
    with np.load(target,allow_pickle=False) as arrays:
        state = dict(arrays)
    if fingerprint(state)!=record['parameters'] or any(not np.isfinite(x).all() for x in state.values()):
        raise ValueError('Unverified classifier parameters')
    return state


class Training(objective_fitting.Training):
    def __init__(self,plan,q,patch,parent):
        super().__init__(q)
        self.patch,self.plan = patch,plan
        self.parent = parent
        self.primary = self.plan['baseline']
        self.other = self.plan['alternate']
        self.committed = matrix_trial.committed(self.plan['source_trial'],{'support','fit','calibrate','predict'})
        self.support = {(g,f):self.committed['support',g,f] for g in GROUPS for f in self.folds[g]['train']}
        self.model.fits = {}
        for g in GROUPS:
            for arm in (self.primary,self.other):
                path,r = self.committed['fit',g,arm]
                c = self.committed['calibrate',g,arm][1]
                if (dict(r,calibration=c)!=self.parent['fits'][g][arm] or r['arm']!=arm
                        or c['fitted_state_hash']!=r['fitted_state_hash'] or r['fold']!=g
                        or encoder.sha256(path/'state.npz')!=r['fitted_state_hash']
                        or r['train_fields']!=self.folds[g]['train'] or r['validation_fields']!=self.folds[g]['test']
                        or r['source']!=digest(self.patch) or r['revision']!=self.plan['revision']):
                    raise ValueError('Different single-depth control')
                self.model.fits[g,r['variant']] = path,r

    def verified(self,g,arm):
        original = self.parent['fits'][g][arm]
        values,scaler,state,fit,hashes = self.rows(g,original['variant'])
        if (hashes!=original['training_hashes'] or fit['fitted_state_hash']!=original['prior']
                or any(original[k]!=fit[k] for k in ('weights','inputs','coordinate_digest','train_fields',
                        'validation_fields','seed','initialization','permutations','iterations','activation'))):
            raise ValueError('Training inputs differ from the active centerline fit')
        return values,scaler,state,fit

    def allocation(self,g,kind,directory):
        if kind!='examples':
            raise ValueError('Unregistered assignment')
        arrays,record = frontier_weights.prepare(self,g)
        np.savez(directory/'assignments.npz',**arrays)
        return record

    def early(self,g,batch):
        points,targets = [],[]
        for f in self.folds[g]['train']:
            with np.load(self.model.inputs[g,f][0]/'rows.npz',allow_pickle=False) as a:
                points.append(average(a['depth'],a['original']))
            with np.load(self.support[g,f][0]/'sites.npz',allow_pickle=False) as a:
                targets.append(average(a['depth'],a['original']))
        x = np.concatenate(points)
        scaler = StandardScaler().fit(x)
        batch.update(x=scaler.transform(x).astype(np.float32),
                     sites=scaler.transform(np.concatenate(targets)).astype(np.float32))
        return scaler

    def batch(self,g,spec):
        routing = spec['routing']
        inputs,scaler,original,fit = self.verified(g,self.primary)
        secondary = {}
        if routing in (*PAIRED,'early'):
            other,second,_,ref = self.verified(g,self.other)
            if (any(not np.array_equal(inputs[k],other[k]) for k in ('y','lengths','mass'))
                    or any(not np.array_equal(inputs[k][:,:head_models.NATIVE],other[k][:,:head_models.NATIVE])
                           for k in ('x','sites'))
                    or any(ref[k]!=fit[k] for k in ('inputs','weights','coordinate_digest','initialization',
                                                    'permutations','iterations','activation','seed'))):
                raise ValueError('Unpaired initializations, support or training masses')
            if routing=='early':
                scaler = self.early(g,inputs)
            else:
                inputs.update(x_other=other['x'],sites_other=other['sites'])
                secondary.update(mean_other=second.mean_,scale_other=second.scale_)
        elif routing!='single':
            raise ValueError('Unregistered training inputs')
        allocation = spec['assignment']
        weight_hash = fit['weights']
        if allocation!='parent':
            directory,record = self.allocations[g,'examples']
            with np.load(directory/'assignments.npz',allow_pickle=False) as values:
                weights = values[allocation]
            weight_hash = digest_bytes(weights.astype('<f8').tobytes())
            if (not record['passed'] or record['fold']!=g or record['coordinate_digest']!=fit['coordinate_digest']
                    or record['weights']['parent']!=fit['weights'] or record['weights'][allocation]!=weight_hash
                    or not np.array_equal(np.sort(weights.astype(np.float32)),np.sort(inputs['mass']))
                    or not np.array_equal(weights.astype(np.float32)[inputs['y']==1],
                                           inputs['mass'][inputs['y']==1])):
                raise ValueError('Different spatial allocation or class mass')
            inputs['mass'] = weights.astype(np.float32)
        return inputs,scaler,secondary,original,fit,weight_hash

    def fit(self,g,arm,directory):
        spec = self.plan['models'][arm]
        rows,scaler,secondary,original,fit,weight_hash = self.batch(g,spec)
        routing = spec['routing']
        recipe = dict(loss_fitting.recipe(self.plan),weighted=True,routing=routing if routing in PAIRED else 'single')
        with tempfile.TemporaryDirectory(prefix='nomad-readout-') as tmp:
            bundle,inputs,output = [Path(tmp)/k for k in ('source','data','out')]
            inputs.mkdir()
            np.savez(inputs/'rows.npz',**rows)
            write(inputs/'recipe.json',recipe)
            loss_validation.bundle(bundle,WORKER,self.patch)
            shutil.copyfile(loss_fitting.WORKER,bundle/'numeric.py')
            usage = self.invoke(bundle,inputs,output,fit['activation'],self.plan['limits']['fit_seconds'])
            self.active.ledger.event('isolated_cpu',dict(group=g,arm=arm,cpu=usage['cpu_seconds']))
            wire = directory/'wire.npz'
            info = loss_fitting.save_model(self.base,g,scaler,original,'penalty',output,wire,len(rows['x']))
        state = dict(loss_transport.decode(head_models.load(wire),original),**secondary)
        target = directory/'state.npz'
        np.savez_compressed(target,**state)
        record = dict(**info,fold=g,arm=arm,model=spec,usage=usage,revision=self.plan['revision'],
                      training_hashes=fingerprint(rows),inputs=fit['inputs'],coordinate_digest=fit['coordinate_digest'],
                      train_fields=fit['train_fields'],validation_fields=fit['validation_fields'],
                      source=digest(self.patch),prior=self.parent['fits'][g][self.primary]['fitted_state_hash'],
                      weights=weight_hash,wire=encoder.sha256(wire),parameters=fingerprint(state),
                      fitted_state_hash=encoder.sha256(target))
        reloaded = restore(directory,record)
        if any(state[k].strides!=v.strides or state[k].dtype!=v.dtype for k,v in reloaded.items()):
            raise ValueError('Parameter layout changed while saving the trained head')
        return record
