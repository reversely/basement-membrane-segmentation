"""Compare a signed two-depth spatial stencil with pointwise and fixed filters.

All operations are on the native logit lattice after each depth's tile assembly.
A training field is always projected by the parent of its own held partition.
"""
from pathlib import Path

import numpy as np
from scipy import ndimage

from nomad_harness import frontier_prediction, geometry, trial_measure
from nomad_harness.data import MARKED, MANIFEST, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.ledger import digest_bytes
from nomad_harness.trial_control import digest, sha256
from . import paired_scoring, spatial_fit


DEPTHS = ('depth','original')
SMOOTHING = {'gaussian50':50,'gaussian100':100}
OFFSET_NM = 50


def spacing(field):
    spec = MARKED[field]['image']
    pitch = spec['axis_i_step_nm']
    if pitch!=spec['axis_j_step_nm'] or not np.isfinite(pitch) or pitch<=0:
        raise ValueError('Spatial comparisons require recorded square pixels')
    r = round(OFFSET_NM/pitch)
    if r<1 or r>=min(MANIFEST['shape_yx']):
        raise ValueError('Unresolvable native neighborhood')
    return dict(pitch_nm=pitch,radius=r,actual_nm=r*pitch)


def _axial(z,r):
    """Same number and order of additions at every point, including true field edges."""
    p = np.pad(z,r,mode='symmetric')
    return (p[:-2*r,r:-r]+p[2*r:,r:-r]+p[r:-r,:-2*r]+p[r:-r,2*r:])


def columns(pair,r,arm,indices=None):
    """Dense and sparse implementations have independent boundary indexing."""
    if arm not in spatial_fit.ARMS or len(pair)!=2 or r<1:
        raise ValueError('Expected two depth maps and a registered readout')
    if indices is None:
        if arm=='spatial':
            extra = [_axial(z,r)/4-z for z in pair]
        else:
            extra = [np.tanh(z) for z in pair]
        return (*pair,*extra)
    y,x = np.unravel_index(indices,pair[0].shape)
    center = [z[y,x] for z in pair]
    if arm=='pointwise':
        extra = [np.tanh(z) for z in center]
    else:
        def reflect(index,size):
            return np.where(index<0,-1-index,np.where(index>=size,2*size-index-1,index))
        h,w = pair[0].shape
        up,down,left,right = reflect(y-r,h),reflect(y+r,h),reflect(x-r,w),reflect(x+r,w)
        extra = [(z[up,x]+z[down,x]+z[y,left]+z[y,right])/4-v
                 for z,v in zip(pair,center,strict=True)]
    return np.column_stack((*center,*extra))


def residual(features,state):
    """Express fitted coefficients back in native units once, after standardization."""
    a,b,*_ = features
    value = ((a+b)/2).astype(np.float64)
    value += state['intercept']
    for z,w in zip(features,state['weights'],strict=True):
        value += np.multiply(z,w,dtype=np.float64)
    return value.astype(np.float32)


def score(pair,field,arm,states):
    s = spacing(field)
    if arm in spatial_fit.ARMS:
        result = residual(columns(pair,s['radius'],arm),states[arm])
    else:
        result = (pair[0]+pair[1])/2
        if arm=='uniform':
            result = (result+_axial(result,s['radius']))/5
        elif arm in SMOOTHING:
            result = ndimage.gaussian_filter(result,SMOOTHING[arm]/s['pitch_nm'])
        elif arm!='late':
            raise ValueError('Unknown fixed readout')
    if result.dtype!=np.float32 or not np.isfinite(result).all():
        raise ValueError('Invalid spatial response')
    return result


def parent(data,previous,g,f,training):
    """Bind both states and the specific field role before opening any map."""
    partition = data.folds[g]
    identity = frontier_prediction.late_state(data,g)
    if ((MARKED[f]['group']==g)==training or f not in partition['train' if training else 'test']
            or digest(identity)!=previous['calibration'][g]['late']['fitted_state_hash']):
        raise ValueError('Foreign field or frozen parent for this fold')
    for name in (data.primary,data.other):
        ref = data.parent['fits'][g][name]
        if (ref['arm']!=name or ref['fold']!=g or ref['validation_fields']!=partition['test']
                or ref['train_fields']!=partition['train']):
            raise ValueError('Mixed parent partitions')
    return identity


def project(data,previous,g,f,out):
    identity = parent(data,previous,g,f,True)
    features,errors,files = {},{},{}
    for k,arm in zip(DEPTHS,(data.primary,data.other),strict=True):
        maps,features[k],errors[k] = frontier_prediction.source(data,g,arm,f,True)
        if errors[k]!=previous['calibration'][g]['late']['projection_errors'][f][k]:
            raise ValueError('Different training projection')
        for grid in GRIDS:
            name = key(k,grid)+'.npy'
            z = maps[grid]
            if z.dtype!=np.float32 or z.shape!=tuple(MANIFEST['shape_yx']) or not np.isfinite(z).all():
                raise ValueError('Invalid training field')
            np.save(out/name,z,allow_pickle=False)
            files[name] = sha256(out/name)
    return dict(fold=g,field=f,parents=identity,features=features,errors=errors,files=files,spacing=spacing(f))


def reopen(data,previous,g,f,projected,grid):
    folder,record = projected[g,f]
    identity = parent(data,previous,g,f,True)
    if (record['parents']!=identity or record['field']!=f or record['fold']!=g
            or record['spacing']!=spacing(f) or grid not in GRIDS
            or record['errors']!=previous['calibration'][g]['late']['projection_errors'][f]):
        raise ValueError('Changed training projection')
    # Trial.validated verifies the product hashes on each restore.
    return tuple(np.load(folder/(key(k,grid)+'.npy'),mmap_mode='r',allow_pickle=False) for k in DEPTHS)


def rows(data,previous,g,arm,projected):
    batches,sites,coords = [],[],{}
    if data.d['sites']!='centerline':
        raise ValueError('Expected the original centerline penalty')
    for f in data.folds[g]['train']:
        pair = reopen(data,previous,g,f,projected,'original')
        _,mask,_ = study_field(f,Path(data.config['data_root']))
        with np.load(data.model.inputs[g,f][0]/'rows.npz',allow_pickle=False) as batch:
            ids = batch['indices']
            if not np.array_equal(mask.ravel()[ids],batch['labels']):
                raise ValueError('Rows differ from their source drawing')
        coords[f] = ids.tolist()
        skeleton = np.flatnonzero(geometry.thin(mask))
        proof = dict(count=len(skeleton),digest=digest_bytes(skeleton.tobytes()))
        if proof!=data.site_receipt(g)['training'][f] or proof!=data.support[g,f][1]['training']:
            raise ValueError('Changed centerline positions')
        r = spacing(f)['radius']
        batches.append(columns(pair,r,arm,ids))
        sites.append(columns(pair,r,arm,skeleton))
    if digest(coords)!=data.folds[g]['coordinate_digest']:
        raise ValueError('Different training sample or order')
    x,s = np.concatenate(batches),np.concatenate(sites)
    return x,s,(x[:,0]+x[:,1])/2,(s[:,0]+s[:,1])/2


def calibrate(data,previous,g,grid,arm,projected,states):
    ref = previous['calibration'][g]['late']
    scores,masks,groups = {},{},{}
    for f in data.folds[g]['train']:
        pair = reopen(data,previous,g,f,projected,grid)
        scores[f] = score(pair,f,arm,states)
        _,masks[f],_ = study_field(f,Path(data.config['data_root']))
        groups[f] = MARKED[f]['group']
    threshold,training,matched = paired_scoring._sweep(scores,masks,groups,ref['training'][grid]['recall'])
    if arm=='late' and (threshold!=ref['thresholds'][grid] or training!=ref['training'][grid]
                        or matched['threshold']!=threshold):
        raise ValueError('Training cutoffs no longer reproduce the late control')
    return dict(threshold=threshold,training=training,matched=matched,
                logits={f:digest_bytes(z.tobytes()) for f,z in scores.items()})


def predict(data,previous,g,f,trained,states,archive,arms,out):
    identity = parent(data,previous,g,f,False)
    folder,old = archive['predict',g,'late-'+f]
    maps,features = {},{}
    for k,name in zip(DEPTHS,(data.primary,data.other),strict=True):
        maps[k],features[k],_ = frontier_prediction.source(data,g,name,f,False)
    if features!=old['features'] or digest(identity)!=old['fitted_state_hash'] or trained['fold']!=g:
        raise ValueError('Different held late inputs')
    image,pitch = trial_measure.clean(data.config,f)
    products = {}
    for grid in GRIDS:
        pair = tuple(maps[k][grid] for k in DEPTHS)
        products[grid] = {}
        for arm in arms:
            label = key(arm,grid)
            z = score(pair,f,arm,states)
            trial_measure.seal(out,label,image,pitch,z)
            h = sha256(out/(label+'.npy'))
            if arm=='late' and (h!=sha256(folder/(grid+'.npy'))
                                or old['thresholds'][grid]!=trained['policies'][grid][arm]['threshold']):
                raise ValueError('Held late pixels or cutoff failed exact replay')
            products[grid][arm] = dict(map=h,proposals=sha256(out/(label+'.proposals.json')))
    return dict(field=f,fold=g,training=digest(trained),parents=identity,spacing=spacing(f),
                features=features,products=products)
