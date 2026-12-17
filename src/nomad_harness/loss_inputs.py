"""Reconstruct exactly the parent rows and complete training skeletons in original fold order."""
from pathlib import Path

import numpy as np
from sklearn.preprocessing import StandardScaler

from . import encoder, five_trial, geometry, head_models, matrix_trial, methods, model_state
from .data import MARKED, study_field
from .ledger import digest_bytes
from .trial_control import digest


class Inputs:
    def __init__(self,name):
        self.design,self.root,self.config,self.b,_ = five_trial.setup(name)
        self.folds = self.b['plan']['folds']
        self.head = self.design['factor']=='head'
        if self.design['factor'] not in ('head','depth'):
            raise ValueError('Unsupported objective parent')
        self.arm = self.design['primary']
        self.committed = matrix_trial.committed(name,{'fit','feature'})

    def parent(self,group):
        path,receipt = self.committed['fit',group,self.arm]
        if (encoder.sha256(path/'state.npz')!=receipt['fitted_state_hash']
                or receipt['fold']!=group or receipt['variant']!=self.arm
                or receipt['coordinate_digest']!=self.folds[group]['coordinate_digest']
                or receipt['train_fields']!=self.folds[group]['train']):
            raise ValueError('Wrong parent fit')
        return (head_models.load(path/'state.npz') if self.head else
                model_state.load_fitted(path/'state.npz','study')),receipt

    def features(self,field,image):
        if self.head:
            tokens,meta = encoder.open_cache(self.config['encoder_cache'],image,self.config['encoder_identity'])
            return tokens,meta['sha256']
        path,r = self.committed['feature',MARKED[field]['group'],field]
        tokens = np.load(path/(self.arm+'.npy'),mmap_mode='r',allow_pickle=False)
        return tokens[r['indices']],r['hashes'][self.arm]

    def drawing(self,group,field):
        if field not in self.folds[group]['train'] or MARKED[field]['group']==group:
            raise ValueError('Only a training drawing can supply loss inputs')
        image,mask,pitch = study_field(field,Path(self.config['data_root']))
        ids = methods.sample_indices(mask,'study',int(field[1:])+self.design['seed_offset'])
        skeleton = np.flatnonzero(geometry.thin(mask))
        native = methods._native(image,pitch,'W')
        tokens,key = self.features(field,image)
        def rows(idx):
            return np.column_stack((native.reshape(-1,native.shape[-1])[idx],
                                    encoder.sample_features(tokens,image.shape,idx)))
        return rows(ids),mask.ravel()[ids],ids,key,rows(skeleton),skeleton

    def logits(self):
        """Independent build checks receive only actual parent logits from a single training partition."""
        group = next(iter(sorted(self.folds)))
        model,r = self.parent(group)
        arrays = []
        for field in self.folds[group]['train']:
            _,_,_,key,x,_ = self.drawing(group,field)
            if key!=r['feature_hashes'][field]:
                raise ValueError('Changed skeleton features')
            if len(x):
                z = (head_models.direct(x,model,self.arm) if self.head else
                     model.head.decision_function(model.scaler.transform(x)))
                arrays.append(z.astype(np.float64))
            if len(arrays)==2:
                break
        if len(arrays)<2 or not all(np.isfinite(v).all() and v.size>1 for v in arrays):
            raise ValueError('Two complete nonempty training drawings required for gradient tests')
        return tuple(arrays),dict(model=r['fitted_state_hash'],fold=group,
            fields=[dict(count=len(v),sha256=digest_bytes(v.tobytes())) for v in arrays])

    def training(self,group):
        model,r = self.parent(group)
        features,labels,skeletons,coordinates,support,hashes = [],[],[],{},{},{}
        for field in self.folds[group]['train']:
            print('    Training drawing',field,flush=True)
            x,y,ids,key,sk,indices = self.drawing(group,field)
            features.append(x)
            labels.append(y)
            skeletons.append(sk)
            coordinates[field] = ids.tolist()
            hashes[field] = key
            support[field] = dict(count=len(indices),digest=digest_bytes(indices.tobytes()))
        if digest(coordinates)!=r['coordinate_digest'] or hashes!=r['feature_hashes']:
            raise ValueError('Coordinate or feature difference from parent')
        x,y = np.concatenate(features),np.concatenate(labels)
        if not np.array_equal(np.unique(y),[0,1]) or not sum(map(len,skeletons)):
            raise ValueError('Incomplete training examples')
        scaler = StandardScaler().fit(x)
        mean,scale = (model['mean'],model['scale']) if self.head else (model.scaler.mean_,model.scaler.scale_)
        if not (np.array_equal(mean,scaler.mean_) and np.array_equal(scale,scaler.scale_)):
            raise ValueError('Changed training distribution')
        dtype = np.float32 if self.head else np.float64
        batch = dict(x=scaler.transform(x).astype(dtype),y=y.astype(dtype),
                     skeleton=scaler.transform(np.concatenate(skeletons)).astype(dtype),
                     lengths=np.array(list(map(len,skeletons)),dtype=np.int64))
        if not all(np.isfinite(v).all() for v in batch.values()):
            raise ValueError('Nonfinite training rows')
        return batch,scaler,model,dict(training=support,coordinate_digest=digest(coordinates),
                feature_hashes=hashes,train_fields=r['train_fields'],validation_fields=r['validation_fields'],
                training_hashes={k:digest_bytes(v.tobytes()) for k,v in batch.items()})
