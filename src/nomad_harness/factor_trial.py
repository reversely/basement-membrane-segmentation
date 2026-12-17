"""Refit individual model factors or their registered combinations on a specified draw."""
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from . import course_weights, depth_features, encoder, example_trial, head_models, head_trial, methods, model_state
from .data import MARKED, study_field
from .metrics import calibrate
from .trial_control import digest, read, write
from .trial_measure import clean


def features_for(config,field,image,recipe):
    depth = recipe.get('depth')
    if depth:
        return depth_features.open_tokens(config,image,config['search'],field,depth,Path(config['depth_dirs'][field]))
    a,meta = encoder.open_cache(config['encoder_cache'],image,config['encoder_identity'])
    return a,meta['sha256']


def fit_weights(recipe,mask,ids,x,parent,seed):
    labels = mask.ravel()[ids]
    weights = np.ones(len(ids))
    stats = {}
    if recipe.get('painted'):
        pair = course_weights.paired_weights(mask,ids,seed)
        weights[labels] = (pair.candidate if recipe['painted']=='course' else pair.control)[labels]
        stats['painted'] = pair.summary
    if recipe.get('unmarked'):
        logits = parent.head.decision_function(parent.scaler.transform(x))
        pair,stats['unmarked'] = example_trial.paired_weights(logits,labels,seed)
        weights[~labels] = pair[recipe['unmarked']][~labels]
    if not np.isfinite(weights).all() or np.any(weights<0):
        raise ValueError('Invalid sample weights')
    for cls in (labels,~labels):
        if not np.isclose(weights[cls].sum(),cls.sum(),rtol=1e-10):
            raise ValueError('Assignment changed class mass')
    return weights,stats


def dense(config,field,recipe,state):
    if recipe.get('head'):
        return head_trial._predict(config,field,state,recipe['head'])
    image,pitch = clean(config,field)
    tokens,sha = features_for(config,field,image,recipe)
    scores = encoder.predict_from_tokens(tokens,image,pitch,state)
    if not np.isfinite(scores).all() or scores.dtype!=np.float32 or scores.shape!=image.shape or np.ptp(scores)==0:
        raise ValueError('Invalid model map')
    return scores,sha


def fit(config,search,fold,variant,offset,feature_dirs,directory,progress):
    if (config['scope']!='development' or feature_dirs or config['search']!=search
            or config['draw']!=offset):
        raise ValueError('Study does not admit this training job')
    training,validation = example_trial._partition(search,fold)
    recipe = config['recipes'][variant]
    if recipe.get('head') and len(recipe)>1:
        raise ValueError('This head has no authorization for additional factors')
    if recipe.get('unmarked') and recipe.get('depth'):
        raise ValueError('The ranking head must see the same representation')
    if recipe.get('unmarked'):
        parent,identity = example_trial._parent(config,fold)
    else:
        parent,identity = None,None
    masks,ids,features,labels,caches,weights,stats = {},{},{},{},{},{},{}
    for f in training:
        progress('Preparing '+f)
        seed = int(f[1:])+offset
        if 'depth' in recipe:
            image,masks[f],pitch = study_field(f,Path(config['data_root']))
            ids[f] = methods.sample_indices(masks[f],'study',seed)
            tokens,caches[f] = features_for(config,f,image,recipe)
            native = methods._native(image,pitch,'W')
            features[f] = np.column_stack((native.reshape(-1,native.shape[-1])[ids[f]],
                                            encoder.sample_features(tokens,image.shape,ids[f])))
            labels[f] = masks[f].ravel()[ids[f]]
            del native,tokens
        else:
            features[f],labels[f],ids[f],masks[f],caches[f] = head_trial.sample(config,f,offset)
        weights[f],stats[f] = fit_weights(recipe,masks[f],ids[f],features[f],parent,seed)
    coords = digest({f:i.tolist() for f,i in ids.items()})
    x,y = np.concatenate(list(features.values())),np.concatenate(list(labels.values()))
    path = directory/'state.npz'
    progress('Fitting '+variant)
    if 'head' in recipe:
        # A second pixel draw holds network initialization and training order fixed.
        state,info = head_models.fit(x,y,recipe['head'],config['optimizer_seed'],progress)
        np.savez_compressed(path,**state)
        model = head_models.load(path)
        info['projection_max_error'] = {}
    else:
        scaler = StandardScaler().fit(x)
        if parent and (not np.array_equal(scaler.mean_,parent.scaler.mean_) or
                       not np.array_equal(scaler.scale_,parent.scaler.scale_)):
            raise ValueError('Different features or training rows from the ranking head')
        head = LogisticRegression(C=recipe.get('C',1),solver='lbfgs',max_iter=1000,random_state=0)
        w = np.concatenate(list(weights.values())) if any(stats.values()) else None
        head.fit(scaler.transform(x),y.astype(int),sample_weight=w)
        if head.n_iter_[0]>=head.max_iter:
            raise ValueError('Logistic fit did not converge')
        model_state.save_fitted(path,methods.Fitted('W+E',scaler,head))
        model = model_state.load_fitted(path,'study')
        info = dict(iterations=int(head.n_iter_[0]),weights=stats,parent_state_hash=identity)
    del x,y
    maps = {}
    for f in training:
        progress('Calibrating '+f)
        scores,sha = dense(config,f,recipe,model)
        if caches[f]!=sha:
            raise ValueError('Training features changed during calibration')
        if 'head' in recipe:
            direct = head_models.direct(features[f],model,recipe['head'])
            projected = scores.ravel()[ids[f]]
            if not np.allclose(projected,direct,rtol=2e-5,atol=2e-5):
                raise ValueError('Projection differs from the sampled rows')
            info['projection_max_error'][f] = float(np.max(np.abs(projected-direct)))
        maps[f] = scores
    cutoff = calibrate(maps,masks,{f:MARKED[f]['group'] for f in training})
    result = dict(method='W+E',variant=variant,recipe=recipe,search=search,fold=fold,seed_offset=offset,
                  coordinate_digest=coords,feature_cache_hashes=caches,train_fields=training,
                  validation_fields=validation,fitted_state_hash=encoder.sha256(path),threshold=cutoff,**info)
    write(directory/'head.json',result)
    return result


def predict(config,field,fitted_dir,feature_dir,directory):
    r = read(fitted_dir/'head.json')
    training,validation = example_trial._partition(config['search'],r['fold'])
    path = fitted_dir/'state.npz'
    if (r['search']!=config['search'] or r['seed_offset']!=config['draw'] or
            r['train_fields']!=training or r['validation_fields']!=validation or field not in validation
            or r['recipe']!=config['recipes'][r['variant']] or r['fitted_state_hash']!=encoder.sha256(path)):
        raise ValueError('Mismatched trained model or validation job')
    state = head_models.load(path) if 'head' in r['recipe'] else model_state.load_fitted(path,'study')
    scores,h = dense(config,field,r['recipe'],state)
    np.save(directory/'score.npy',scores,allow_pickle=False)
    return dict(field=field,variant=r['variant'],fitted_state_hash=r['fitted_state_hash'],
                feature_cache_hash=h,score_hash=encoder.sha256(directory/'score.npy'))
