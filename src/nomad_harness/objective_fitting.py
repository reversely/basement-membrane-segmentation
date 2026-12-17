"""Recover exact native sampling, per-row weights and penalty inputs from verified training receipts."""
from pathlib import Path
import shutil
import tempfile

import numpy as np
from sklearn.preprocessing import StandardScaler

from . import (encoder, geometry, head_models, loss_fitting, loss_inputs, loss_transport, loss_validation,
               matrix_operator, matrix_trial, methods, specificity_trial, transfer_trial)
from .data import MARKED, study_field
from .ledger import digest_bytes
from .trial_control import PUBLIC, digest, read, write


WORKER = Path(__file__).with_name('objective_worker.py')


class Training:
    def __init__(self,question):
        self.d = question
        self.base = loss_inputs.Inputs(question['implementation'])
        self.folds = self.base.folds
        self.config = self.base.config
        source = question['base']
        self.joint = read(PUBLIC/source/'results.json')['results']
        self.objective = read(PUBLIC/question['objective']/'results.json')['results']
        self.model = transfer_trial.Transfer(read(PUBLIC/source/'design.json'),self.config,self.folds)
        self.model.load_sources()
        self.stored = matrix_trial.committed(source,{'prepare','fit','calibrate','predict'})
        self.model.inputs = {(g,f):self.stored['prepare',g,f] for g,fp in self.folds.items() for f in fp['train']}
        self.objective_maps = matrix_trial.committed(question['objective'],{'predict'})
        self.sampled = (matrix_trial.committed(question['objective'],{'sample'}) if question['sites']=='foreground' else {})

    def site_receipt(self,g):
        fit = self.objective['fits'][g]
        return fit['penalty'] if self.d['sites']=='centerline' else fit

    def prepare(self,g,f,directory):
        if f not in self.folds[g]['train'] or g==MARKED[f]['group']:
            raise ValueError('Validation fields cannot supply objective rows')
        image,mask,pitch = study_field(f,Path(self.config['data_root']))
        indices = np.flatnonzero(geometry.thin(mask))
        if self.d['sites']=='foreground':
            path,sample = self.sampled['sample',g,f]
            indices = np.load(path/'positions.npy',allow_pickle=False)
            expected,ref = specificity_trial.support(f,mask,self.model.d['seed_offset'])
            if sample!=ref or not np.array_equal(indices,expected):
                raise ValueError('Previously registered support changed')
        site = dict(count=len(indices),digest=digest_bytes(indices.tobytes()))
        if not len(indices) or self.site_receipt(g)['training'][f]!=site or not mask.ravel()[indices].all():
            raise ValueError('Objective positions changed')
        raw,h = self.base.features(f,image)
        middle,_,mid = self.model.depth(f)
        stored = self.model.inputs[g,f][1]
        if stored['original']!=h or stored['depth']!=mid:
            raise ValueError('Different frozen training features')
        native = methods._native(image,pitch,'W').reshape(-1,head_models.NATIVE)[indices]
        arrays = {k:np.column_stack((native,encoder.sample_features(tokens,image.shape,indices)))
                  for k,tokens in [('original',raw),('depth',middle)]}
        np.savez(directory/'sites.npz',**arrays)
        return dict(training=site,features=dict(original=h,depth=mid),fold=g,field=f)

    def rows(self,g,parent):
        path,fit = self.stored['fit',g,parent]
        cal = self.stored['calibrate',g,parent][1]
        fp = self.folds[g]
        if (fit['activation']!=self.base.arm or fit['variant']!=parent or fit['fold']!=g
                or fit['train_fields']!=fp['train'] or fit['validation_fields']!=fp['test']
                or dict(fit,calibration=cal)!=self.joint['fits'][g][parent]):
            raise ValueError('Unverified parent classifier')
        original = matrix_operator.load(path,fit)
        parts = parent.split('-')
        features = 'depth' if 'depth' in parts else 'original'
        columns = [k for k in parts if k in ('course','examples')]
        rows,labels,weights,sites,coords = [],[],[],[],{}
        for f in fp['train']:
            prev,hashes = self.model.inputs[g,f]
            folder,record = self.support[g,f]
            if (f in fp['test'] or MARKED[f]['group']==g or fit['inputs'][f]!=hashes
                    or record['field']!=f or record['fold']!=g or record['features'][features]!=hashes[features]
                    or record['training']!=self.site_receipt(g)['training'][f]):
                raise ValueError('Foreign training inputs')
            with np.load(prev/'rows.npz',allow_pickle=False) as a,np.load(folder/'sites.npz',allow_pickle=False) as b:
                x,y = a[features],a['labels']
                coords[f] = a['indices'].tolist()
                rows.append(x)
                labels.append(y)
                if columns:
                    weights.append(np.prod([a[k] for k in columns],axis=0))
                sites.append(b[features])
        x,y,b = np.concatenate(rows),np.concatenate(labels),np.concatenate(sites)
        w = np.concatenate(weights) if columns else np.ones(len(y),dtype=np.float64)
        h = digest_bytes(w.astype('<f8').tobytes()) if columns else None
        if (y.dtype!=bool or w.shape!=y.shape or h!=fit['weights'] or np.any(w<0)
                or any(not np.isclose(w[s].sum(),s.sum(),rtol=1e-10) for s in (y,~y))
                or digest(coords)!=fp['coordinate_digest'] or fit['coordinate_digest']!=digest(coords)):
            raise ValueError('Changed training coordinates, weights or class totals')
        scaler = StandardScaler().fit(x)
        if not np.array_equal(scaler.mean_,original['mean']) or not np.array_equal(scaler.scale_,original['scale']):
            raise ValueError('Rescaled rows differ from untreated parent')
        a = dict(x=scaler.transform(x).astype(np.float32),y=y.astype(np.float32),mass=w.astype(np.float32),
                 sites=scaler.transform(b).astype(np.float32),lengths=np.array(list(map(len,sites)),dtype=np.int64))
        hashes = {k:digest_bytes(v.tobytes()) for k,v in a.items()}
        expected = self.site_receipt(g)['training_hashes']
        if (not all(np.isfinite(z).all() for z in a.values()) or hashes['lengths']!=expected['lengths']
                or hashes['y']!=expected['y'] or (features=='original' and
                   (hashes['sites']!=expected['skeleton'] or hashes['x']!=expected['x']))):
            raise ValueError('Disagreement with the reviewed training partition')
        return a,scaler,original,fit,hashes

    def fit(self,g,arm,directory):
        design = self.active.design
        parent = design['parents'][arm]
        batch,scaler,original,fit,hashes = self.rows(g,parent)
        with tempfile.TemporaryDirectory(prefix='nomad-objective-') as tmp:
            bundle,inputs,output = [Path(tmp)/k for k in ('source','data','out')]
            inputs.mkdir()
            np.savez(inputs/'rows.npz',**batch)
            write(inputs/'recipe.json',dict(loss_fitting.recipe(design),weighted=fit['weights'] is not None))
            loss_validation.bundle(bundle,WORKER,self.patch)
            shutil.copyfile(loss_fitting.WORKER,bundle/'numeric.py')
            usage = self.invoke(bundle,inputs,output,fit['activation'],design['limits']['fit_seconds'])
            self.active.ledger.event('isolated_cpu',dict(group=g,arm=arm,cpu=usage['cpu_seconds']))
            wire = directory/'wire.npz'
            params = loss_fitting.save_model(self.base,g,scaler,original,'penalty',output,wire,len(batch['x']))
        if any(fit[k]!=params[k] for k in ('iterations','seed','initialization','permutations')):
            raise ValueError('Different update sequence')
        target = directory/'state.npz'
        model = loss_transport.decode(head_models.load(wire),original)
        np.savez_compressed(target,**model)
        actual = head_models.load(target)
        if any(v.tobytes()!=actual[k].tobytes() or v.strides!=actual[k].strides for k,v in model.items()):
            raise ValueError('Invalid decoded classifier')
        return dict(**params,variant=parent,arm=arm,fold=g,inputs=fit['inputs'],activation=fit['activation'],
                    weights=fit['weights'],coordinate_digest=fit['coordinate_digest'],training_hashes=hashes,
                    train_fields=fit['train_fields'],validation_fields=fit['validation_fields'],usage=usage,
                    source=digest(self.patch),revision=self.d['revision'],wire=encoder.sha256(wire),
                    fitted_state_hash=encoder.sha256(target),prior=fit['fitted_state_hash'])
