"""Read out two frozen depths with one native-width tanh classifier on both grids."""
import numpy as np
from threadpoolctl import threadpool_limits

from . import encoder, five_models, grid_features, head_models, methods


ROUTINGS = ('single','original','early','split','reversed')
_NATIVE = head_models.NATIVE


def _assignment(model,routing):
    """Return the columns reading block 12. All other columns use the primary scaler."""
    if routing not in ROUTINGS:
        raise ValueError('Unregistered depth routing')
    shapes = head_models.SHAPES.copy()
    paired = routing in ('split','reversed')
    if paired:
        shapes.update(mean_other=shapes['mean'],scale_other=shapes['scale'])
    if (set(model)!=set(shapes)
            or any(a.shape!=shapes[k] or a.dtype.kind!='f' or not np.isfinite(a).all()
                   for k,a in model.items())
            or np.any(model['scale']<=0)):
        raise ValueError('Invalid classifier parameters or scalers')
    if not paired:
        return None
    if (head_models.WIDTH%2 or np.any(model['scale_other']<=0)
            or any(not np.array_equal(model[k][:_NATIVE],model[k+'_other'][:_NATIVE])
                   for k in ('mean','scale'))):
        raise ValueError('The two branches must use identical native W scaling and equal widths')
    half = head_models.WIDTH//2
    return slice(half,None) if routing=='split' else slice(None,half)


def logits(model,routing,x,x_other=None):
    """Direct raw sampled-row check. For early fusion the caller supplies one pre-averaged row set."""
    other = _assignment(model,routing)
    if (x.ndim!=2 or x.shape[1]!=head_models.DIM or not np.isfinite(x).all()
            or (other is None)!=(x_other is None)):
        raise ValueError('Wrong sampled rows for depth routing')
    if other is None:
        return head_models.direct(x,model,'tanh')
    if (x_other.shape!=x.shape or not np.isfinite(x_other).all()
            or not np.array_equal(x[:,:_NATIVE],x_other[:,:_NATIVE])):
        raise ValueError('Unpaired native W rows')
    primary = (x-model['mean'])/model['scale']
    secondary = (x_other-model['mean_other'])/model['scale_other']
    hidden = primary@model['first']
    hidden[:,other] = secondary@model['first'][:,other]
    return head_models._logits(hidden+model['bias'],model,'tanh')


def _projection(model,other):
    """Fold the appropriate scaler into each affine projection before interpolation."""
    first = model['first']
    weight = first/model['scale'][:,None]
    bias = model['bias']-model['mean']@weight
    if other is not None:
        weight[:,other] = first[:,other]/model['scale_other'][:,None]
        bias[other] = model['bias'][other]-model['mean_other']@weight[:,other]
    return weight,bias


def _project(middle,final,weight,routing):
    """Use the arithmetic mean of raw tokens only for the early-combination control."""
    a,b = middle.transpose(1,2,0),final.transpose(1,2,0)
    if routing=='early':
        return ((a+b)/2)@weight
    if routing=='reversed':
        a,b = b,a
    half = head_models.WIDTH//2
    return np.concatenate((a@weight[:,:half],b@weight[:,half:]),axis=2)


def both(image,pitch,source,depth,model,routing,stride):
    """Score the original and overlapping views. Source is block 12 and depth is block 6.

    Each input is an (original, dense) token pair. The primary scaler for
    both split orders belongs to block 6. Every view has its own tanh and
    final readout before coincident logits are averaged.
    """
    other = _assignment(model,routing)
    if routing in ('original','single'):
        tokens = source if routing=='original' else depth
        return five_models.both(image,pitch,*tokens,model,'tanh',stride)
    if stride!=encoder.CORE//2:
        raise ValueError('Expected half-core overlap')
    locations = grid_features.origins(image.shape,0,stride)
    selected = {p:i for i,p in enumerate(encoder.tile_origins(image.shape))}
    start,end = encoder.RECIPE['token_crop']
    shape = (encoder.CHANNELS,end-start,end-start)
    for pair in (source,depth):
        if (pair is None or len(pair)!=2
                or any(t.shape!=(n,*shape) or t.dtype!=np.float32
                       for t,n in zip(pair,(len(selected),len(locations))))):
            raise ValueError('Incomplete original or overlapping token grids')
    native = methods._native(image,pitch,'W')
    weight,bias = _projection(model,other)
    original = np.full(image.shape,np.nan,dtype=np.float32)
    total = np.zeros(image.shape,dtype=np.float64)
    count = np.zeros(image.shape,dtype=np.uint8)
    with threadpool_limits(limits=1,user_api='blas'):
        for i,origin in enumerate(locations):
            y,x = origin
            h,w = min(encoder.CORE,image.shape[0]-y),min(encoder.CORE,image.shape[1]-x)
            region = np.s_[y:y+h,x:x+w]
            if origin in selected and any(not np.array_equal(pair[1][i],pair[0][selected[origin]])
                                          for pair in (source,depth)):
                raise ValueError('Matched grid positions have different tokens')
            projected = _project(depth[1][i],source[1][i],weight[_NATIVE:],routing)
            hidden = native[region].reshape(-1,_NATIVE)@weight[:_NATIVE]
            hidden += five_models.expand(projected,h,w).reshape(-1,head_models.WIDTH)
            hidden += bias
            values = head_models._logits(hidden,model,'tanh').reshape(h,w)
            if origin in selected:
                original[region] = values
            total[region] += values
            count[region] += 1
    if not count.all() or not np.isfinite(original).all() or not np.isfinite(total).all():
        raise ValueError('Incomplete or nonfinite classifier predictions')
    return dict(original=original,overlap=(total/count).astype(np.float32))
