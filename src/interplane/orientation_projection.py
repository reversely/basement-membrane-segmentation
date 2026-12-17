"""Exchange only the axes seen by the encoder. Keep every native filter and head fixed."""
from hashlib import sha256

import numpy as np

from nomad_harness import encoder, five_models, frontier_prediction, grid_features, trial_measure
from nomad_harness.data import MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest
from . import serial


def layout(shape):
    stride = encoder.CORE//2
    positions = grid_features.origins(shape,0,stride)
    index = {p:i for i,p in enumerate(positions)}
    subset = [index[p] for p in encoder.tile_origins(shape)]
    if len(index)!=len(positions) or len(set(subset))!=len(subset):
        raise ValueError('Each acquired view must have one dense origin')
    return positions,subset


def reflected(image):
    """The origin index in this padded array equals the unpadded core origin."""
    if image.dtype!=np.uint8 or image.shape!=tuple(MANIFEST['shape_yx']):
        raise ValueError('Require one complete native acquisition')
    return np.pad(image,((encoder.HALO,encoder.HALO+encoder.CORE),)*2,mode='reflect')


def views(model,padded,positions,progress):
    """One image per pass, keeping the earlier extraction batch and token crop."""
    import torch

    exchanged = np.ascontiguousarray(padded.T)
    edge = encoder.TILE
    with torch.inference_mode():
        for i,(y,x) in enumerate(positions):
            original = padded[y:y+edge,x:x+edge]
            changed = exchanged[x:x+edge,y:y+edge]
            if original.shape!=(edge,edge) or not np.array_equal(original,changed.T):
                raise ValueError('Tile support changed after exchanging axes')
            pair = serial._tokens(model,exchanged,[(x,y)])
            yield {block:tokens[0].swapaxes(-2,-1) for block,tokens in pair.items()}
            progress(i+1,len(positions))


def transform():
    return dict(transform='transpose-yx-before-encoder-and-after-token-crop',blocks=list(serial.BLOCKS),
                stride=encoder.CORE//2,recipe=encoder.RECIPE,view_batch=1,activation='tanh')


def identity(field,encoder_digest):
    shape = tuple(MANIFEST['shape_yx'])
    positions,subset = layout(shape)
    first,last = encoder.RECIPE['token_crop']
    meta = MARKED[field]['image']
    if not meta['axis_i_step_nm']==meta['axis_j_step_nm']>0:
        raise ValueError('An axis exchange requires equal lateral pixel steps')
    return dict(field=field,image=meta['sha256_uint8_c_order'],pitch=meta['axis_i_step_nm'],
                encoder=encoder_digest,transform=transform(),origins=digest(positions),
                original_indices=digest(subset),views=len(positions),original=len(subset),
                shape=[len(positions),encoder.CHANNELS,last-first,last-first])


def extract(config,frozen,model,field,out,progress):
    image,pitch = trial_measure.clean(config,field)
    record = identity(field,frozen.encoder_digest)
    if pitch!=record['pitch'] or sha256(image.tobytes()).hexdigest()!=record['image']:
        raise ValueError('The clean acquisition or sampling pitch changed')
    positions,_ = layout(image.shape)
    products = {}
    targets = {b:out/f'block-{b}.npy' for b in serial.BLOCKS}
    arrays = {b:np.lib.format.open_memmap(file,mode='w+',dtype=np.float32,shape=tuple(record['shape']))
              for b,file in targets.items()}
    for i,pair in enumerate(views(model,reflected(image),positions,progress)):
        for b in arrays:
            arrays[b][i] = pair[b]
    for b,file in targets.items():
        arrays[b].flush()
        del arrays[b]
        products[file.name] = encoder.sha256(file)
    return dict(record,products=products)


def transpose(frozen,extracted,fold,field,image,pitch):
    directory,record = extracted
    expected = identity(field,frozen.encoder_digest)
    if (any(record[k]!=v for k,v in expected.items()) or pitch!=expected['pitch']
            or image.shape!=tuple(MANIFEST['shape_yx']) or sha256(image.tobytes()).hexdigest()!=record['image']):
        raise ValueError('Unbound transformed feature bank')
    _,subset = layout(image.shape)
    heads = {}
    for b in serial.BLOCKS:
        file = directory/f'block-{b}.npy'
        if file.is_symlink() or file.name not in record['products']:
            raise ValueError('Wrong transformed token source')
        # Trial.stage verifies every product before exposing the bank to any fold.
        tokens = np.load(file,allow_pickle=False,mmap_mode='r')
        if tuple(record['shape'])!=tokens.shape or tokens.dtype!=np.float32:
            raise ValueError('Different transformed token dimensions')
        heads[b] = five_models.both(image,pitch,tokens[subset],tokens,frozen.states[b][fold],
                                    'tanh',encoder.CORE//2)
    a,b = serial.BLOCKS
    return {grid:(heads[a][grid]+heads[b][grid])/2 for grid in GRIDS}


def maps(data,frozen,extracted,fold,field,training):
    image,pitch = trial_measure.clean(data.config,field)
    if data.config['stride']!=encoder.CORE//2:
        raise ValueError('The original overlap stride changed')
    a,features,errors = frontier_prediction.both(data,fold,'late',field,training)
    t = transpose(frozen,extracted,fold,field,image,pitch)
    scores = {k:dict(acquired=a[k],transpose=t[k],mean=(a[k]+t[k])/2) for k in GRIDS}
    if any(value.dtype!=np.float32 or value.shape!=image.shape or not np.isfinite(value).all()
           for rows in scores.values() for value in rows.values()):
        raise ValueError('Each arm requires one complete native float32 map')
    return scores,features,errors
