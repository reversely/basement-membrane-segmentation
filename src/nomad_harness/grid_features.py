"""Frozen, registered core extraction for the Phase 5 grid intervention."""
import json
from pathlib import Path
import time

import numpy as np

from .encoder import (CHANNELS, CORE, HALO, TILE, RECIPE, cache_spec, interpolate_points,
                      load_encoder, sha256)
from .ledger import canonical, digest_bytes
from .methods import _native
from .smoothing import write_record

TOKEN = TILE//32
OFFSETS = (TOKEN//2,TOKEN)


def origins(shape, offset, stride):
    if stride not in (CORE,CORE//2) or offset not in (0,*OFFSETS) or (offset and stride!=CORE):
        raise ValueError('Unregistered tiling')
    # Include the partial preceding core for a translated grid.
    start = offset-CORE if offset else 0
    return [(y,x) for y in range(start,shape[0],stride) for x in range(start,shape[1],stride)]


def seam_mask(shape):
    """Union of one-token bands around every internal boundary in the three grids."""
    mask = np.zeros(shape,bool)
    for axis,length in enumerate(shape):
        for offset in (0,*OFFSETS):
            for edge in range(offset or CORE,length,CORE):
                index = [slice(None),slice(None)]
                index[axis] = slice(max(edge-TOKEN,0),min(edge+TOKEN,length))
                mask[tuple(index)] = True
    return mask


def extract(image,model,positions,target,update):
    import torch
    # Reflection is about the original field edges, including for partially visible cores.
    pad = CORE+HALO
    padded = np.pad(image,pad,mode='reflect')
    lo,hi = RECIPE['token_crop']
    tokens = np.lib.format.open_memmap(target,mode='w+',dtype=np.float32,
                                     shape=(len(positions),CHANNELS,hi-lo,hi-lo))
    mean = torch.tensor([.485,.456,.406]).reshape(1,3,1,1)
    std = torch.tensor([.229,.224,.225]).reshape(1,3,1,1)
    with torch.inference_mode():
        for i,(y,x) in enumerate(positions):
            start_y,start_x = y+pad-HALO,x+pad-HALO
            tile = padded[start_y:start_y+TILE,start_x:start_x+TILE]
            if tile.shape!=(TILE,TILE):
                raise ValueError('Uncovered source edge')
            pixels = torch.from_numpy(tile.copy()).float()[None,None]/255
            features = model.forward_features((pixels.expand(-1,3,-1,-1)-mean)/std)['x_norm_patchtokens']
            if features.shape!=(1,1024,CHANNELS) or not torch.isfinite(features).all():
                raise ValueError('Invalid encoder tokens')
            tokens[i] = features.reshape(32,32,CHANNELS).permute(2,0,1)[:,lo:hi,lo:hi].numpy()
            if update and (i+1)%10==0:
                update(i+1,len(positions))
    tokens.flush()
    del tokens


def features(config,directory,image,models,offset=0,stride=CORE,update=None):
    spec = config['encoder_identity']
    _,inputs = cache_spec(image,spec)
    positions = origins(image.shape,offset,stride)
    inputs.update(translation=[offset,offset],stride=stride,implementation=sha256(__file__))
    key = digest_bytes(canonical(inputs).encode())
    directory.mkdir(exist_ok=True,parents=True)
    path,receipt = directory/(key+'.npy'),directory/(key+'.json')
    if not receipt.exists():
        start,cpu = time.monotonic(),time.process_time()
        if 'model' not in models:
            models['model'] = load_encoder(Path(config['encoder_checkpoint']),spec['checkpoint_sha256'])
        pending = path.with_suffix('.partial.npy')
        extract(image,models['model'],positions,pending,update)
        pending.replace(path)
        write_record(receipt,dict(inputs=inputs,sha256=sha256(path),tiles=len(positions),
                                  seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu))
    record = json.loads(receipt.read_text())
    if record['inputs']!=inputs or record['sha256']!=sha256(path):
        raise ValueError('Changed grid features')
    array = np.load(path,mmap_mode='r',allow_pickle=False)
    lo,hi = RECIPE['token_crop']
    if array.shape!=(len(positions),CHANNELS,hi-lo,hi-lo) or array.dtype!=np.float32:
        raise ValueError('Grid feature schema mismatch')
    return array,record['sha256']


def project(tokens,shape,coeff,offset=0,stride=CORE):
    positions = origins(shape,offset,stride)
    if len(tokens)!=len(positions) or coeff.shape!=(CHANNELS,):
        raise ValueError('Unexpected grid or projection size')
    sums = np.zeros(shape,np.float64)
    counts = np.zeros(shape,np.uint8)
    for i,(y,x) in enumerate(positions):
        y0,x0 = max(y,0),max(x,0)
        y1,x1 = min(y+CORE,shape[0]),min(x+CORE,shape[1])
        h,w = y1-y0,x1-x0
        ys,xs = np.indices((h,w))
        score = np.einsum('c,cyx->yx',coeff,tokens[i],optimize=False)
        values = interpolate_points(score[None],ys.ravel()+y0-y,xs.ravel()+x0-x).reshape(h,w)
        sums[y0:y1,x0:x1] += values
        counts[y0:y1,x0:x1] += 1
    if not counts.all() or not np.isfinite(sums).all():
        raise ValueError('Incomplete or invalid grid projection')
    return (sums/counts).astype(np.float32)


def predict(model,image,pitch,tokens,offset=0,stride=CORE):
    if model.method not in ('W+E','E'):
        raise ValueError('Grid probe requires a frozen encoder')
    coeff = model.head.coef_[0]/model.scaler.scale_
    result = project(tokens,image.shape,coeff[-CHANNELS:],offset,stride)
    if model.method=='W+E':
        result += np.einsum('c,yxc->yx',coeff[:-CHANNELS],_native(image,pitch,'W'),
                            optimize=False).astype(np.float32)
    result += np.float32(model.head.intercept_[0]-np.dot(coeff,model.scaler.mean_))
    return result
