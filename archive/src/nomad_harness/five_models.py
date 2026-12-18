"""Whole-image predictions from learned heads on the two matched five-region grids."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import encoder, grid_features, grid_inference, head_models, methods
from .ledger import canonical, digest_bytes


def grid_directory(config,image,locations,stride):
    _,spec = encoder.cache_spec(image,config['encoder_identity'])
    spec.update(translation=[0,0],stride=stride,implementation=encoder.sha256(grid_features.__file__))
    name = digest_bytes(canonical(spec).encode())+'.json'
    for folder in locations:
        if (Path(folder)/name).is_file():
            return Path(folder)
    raise ValueError('The registered overlap cache is missing '+name)


def features(config,field,image):
    original,meta = encoder.open_cache(config['encoder_cache'],image,config['encoder_identity'])
    stride = config['stride']
    folder = grid_directory(config,image,config['grid_sources'],stride)
    dense,identity = grid_inference.read_grid(config,folder,image,0,stride)
    if identity!=config['matched_features'][field]:
        raise ValueError('Mismatched overlap features on '+field)
    return original,dense,dict(original=meta['sha256'],overlap=identity)


@lru_cache(maxsize=None)
def interpolation(size):
    # Same pixel-centre coordinates as encoder.interpolate_points on a cropped token grid.
    scale = np.float32(32 / encoder.TILE)
    u = (np.arange(size,dtype=np.float32)+encoder.HALO+.5)*scale-.5-(encoder.RECIPE['token_crop'][0])
    lower = np.floor(u).astype(int)
    return lower,(u-lower)


def expand(projected,h,w):
    """Separable bilinear interpolation of all first-layer channels on one core."""
    ix,dx = interpolation(w)
    iy,dy = interpolation(h)
    horizontal = projected[:,ix,:]*(1-dx)[None,:,None]+projected[:,ix+1,:]*dx[None,:,None]
    return (horizontal[iy]*(1-dy)[:,None,None]+horizontal[iy+1]*dy[:,None,None]).astype(np.float32)


def both(image,pitch,original,dense,model,arm,stride):
    """Apply every nonlinear activation to one view before averaging coincident logits."""
    if arm not in head_models.ARMS or stride!=encoder.CORE//2:
        raise ValueError('Unregistered classifier or stride')
    locations = grid_features.origins(image.shape,0,stride)
    selected = {p:i for i,p in enumerate(encoder.tile_origins(image.shape))}
    if len(selected)!=len(original) or len(locations)!=len(dense):
        raise ValueError('Incomplete grid views')
    native = methods._native(image,pitch,'W')
    w = model['first']/model['scale'][:,None]
    bias = model['bias']-model['mean']@w
    unblended = np.full(image.shape,np.nan,dtype=np.float32)
    total = np.zeros(image.shape,dtype=np.float64)
    count = np.zeros(image.shape,dtype=np.uint8)
    with threadpool_limits(limits=1,user_api='blas'):
        for i,(y,x) in enumerate(locations):
            h = min(encoder.CORE,image.shape[0]-y)
            width = min(encoder.CORE,image.shape[1]-x)
            region = np.s_[y:y+h,x:x+width]
            projected = dense[i].transpose(1,2,0)@w[head_models.NATIVE:]
            hidden = native[region].reshape(-1,head_models.NATIVE)@w[:head_models.NATIVE]
            hidden += expand(projected,h,width).reshape(-1,head_models.WIDTH)
            hidden += bias
            values = head_models._logits(hidden,model,arm).reshape(h,width)
            if (y,x) in selected:
                if not np.array_equal(dense[i],original[selected[y,x]]):
                    raise ValueError('Matched grid positions have different tokens')
                unblended[region] = values
            total[region] += values
            count[region] += 1
    if not count.all() or not np.isfinite(unblended).all() or not np.isfinite(total).all():
        raise ValueError('Incomplete or nonfinite classifier predictions')
    return dict(original=unblended,overlap=(total/count).astype(np.float32))
