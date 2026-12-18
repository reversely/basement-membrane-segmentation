"""Recompute the two registered overlap readouts on one physically censored TEM raster."""
from hashlib import sha256

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import encoder, grid_features, head_models

from . import serial


def _head(state):
    if (set(state)!=set(head_models.SHAPES) or np.any(state['scale']<=0)
            or any(a.shape!=head_models.SHAPES[k] or a.dtype.kind!='f' or not np.isfinite(a).all()
                   for k,a in state.items())):
        raise ValueError('Invalid training scaler or readout')
    weight = state['first']/state['scale'][:,None]
    return weight,state['bias']-state['mean']@weight,state


def held(frozen,request):
    """Only return states learned without any field from this tissue group."""
    from nomad_harness.data import MARKED, MANIFEST
    g = request['fold']
    field = request['field']
    proof = frozen.identity['folds'][g]
    train = sorted(f for f in MARKED if MARKED[f]['group']!=g)
    if (MANIFEST['fields'][field]['group']!=g or proof['train']!=train or field in train
            or sorted(set(MARKED)-set(train))!=proof['test']):
        raise ValueError('A held group entered fitting or the requested acquisition changed')
    return {b:frozen.states[b][g] for b in serial.BLOCKS}


def project(image,record,model,states,*,batch,progress):
    """No activation cache is eligible. Reflect and normalize the protected image first."""
    import torch

    req = record['request']
    if (image.dtype!=np.uint8 or image.flags.writeable or list(image.shape)!=req['shape']
            or sha256(image).hexdigest()!=record['footprint']['censored']
            or set(states)!=set(serial.BLOCKS) or type(batch)!=int or batch<1):
        raise ValueError('Expected the two held readouts and the exact censored image')
    if (model.training or len(model.blocks)!=serial.BLOCKS[-1] or model.patch_size!=encoder.TILE//32
            or any(p.requires_grad or p.device.type!='cpu' or p.dtype!=torch.float32
                   for p in model.parameters())):
        raise ValueError('Expected a frozen CPU encoder')
    heads = {b:_head(state) for b,state in states.items()}
    pitch = serial._pitch_nm(req['pitch'])
    positions = grid_features.origins(image.shape,0,encoder.CORE//2)
    totals = {b:np.zeros(image.shape,np.float64) for b in heads}
    count = np.zeros(image.shape,np.uint8)
    padded = np.pad(image,((encoder.HALO,encoder.HALO+encoder.CORE),)*2,mode='reflect')
    start = None
    with torch.inference_mode(),threadpool_limits(limits=1,user_api='blas'):
        for index in range(0,len(positions),batch):
            views = positions[index:index+batch]
            tokens = serial._tokens(model,padded,views)
            for j,(y,x) in enumerate(views):
                if start!=y:
                    native = serial._native_band(image,pitch,y,encoder.CORE)
                    start = y
                features = native[:,x:x+encoder.CORE]
                rows,cols = slice(y,y+features.shape[0]),slice(x,x+features.shape[1])
                for b,head in heads.items():
                    totals[b][rows,cols] += serial._view(features,tokens[b][j],head)
                count[rows,cols] += 1
            progress(index+len(views),len(positions))
    if not count.all() or any(not np.isfinite(s).all() for s in totals.values()):
        raise ValueError('Incomplete censored view grid')
    m,f = ((totals[b]/count).astype(np.float32) for b in serial.BLOCKS)
    return dict(middle=m,final=f,late=(m+f)/2)
