"""Extract normalized ViT-S/14 blocks in a single pass on the original grid."""
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import encoder
from .trial_control import digest, read, write


BLOCKS = {'middle': 6, 'late': 9}
FINAL = 12


@lru_cache(maxsize=1)
def _load(checkpoint, expected):
    model = encoder.load_encoder(Path(checkpoint), expected)
    if len(model.blocks) != FINAL or model.training:
        raise ValueError('Expected the frozen twelve-block ViT-S/14')
    return model


def identity(config, image, search, field):
    spec = config['encoder_identity']
    if spec['recipe'] != encoder.RECIPE:
        raise ValueError('Changed reference grid')
    key, _ = encoder.cache_spec(image, spec)
    return dict(search=search, field=field, image_cache=key, encoder=digest(spec),
                blocks=BLOCKS, reference=FINAL, normalization='final LayerNorm on each block')


def extract(config, image, search, field, directory, progress):
    import torch

    inputs = identity(config, image, search, field)
    spec = config['encoder_identity']
    checkpoint = Path(config['encoder_checkpoint'])
    if encoder.identity(checkpoint, spec['checkpoint_sha256']) != spec:
        raise ValueError('Changed encoder runtime or checkpoint')
    parent, meta = encoder.open_cache(config['encoder_cache'], image, spec)
    model = _load(str(checkpoint), spec['checkpoint_sha256'])
    halo, core, tile = encoder.HALO, encoder.CORE, encoder.TILE
    padded = np.pad(image, ((halo, halo+core), (halo, halo+core)), mode='reflect')
    positions = encoder.tile_origins(image.shape)
    start, stop = encoder.RECIPE['token_crop']
    width = tile // model.patch_size
    directory.mkdir(parents=True, exist_ok=True)
    views = {arm: np.lib.format.open_memmap(directory/(arm+'.npy'), mode='w+',
                                            shape=parent.shape, dtype=parent.dtype)
             for arm in BLOCKS}
    mean = torch.tensor([.485, .456, .406]).reshape(1, 3, 1, 1)
    std = torch.tensor([.229, .224, .225]).reshape(1, 3, 1, 1)
    indices = [block-1 for block in (*BLOCKS.values(), FINAL)]
    with torch.inference_mode():
        for i, (y, x) in enumerate(positions):
            pixels = torch.from_numpy(padded[y:y+tile, x:x+tile].copy()).float()[None, None] / 255
            rgb = (pixels.expand(-1, 3, -1, -1) - mean) / std
            blocks = model.get_intermediate_layers(rgb, n=indices, norm=True)
            for name, array in zip((*BLOCKS, 'final'), blocks, strict=True):
                if array.shape != (1, width**2, encoder.CHANNELS) or not torch.isfinite(array).all():
                    raise ValueError('Invalid transformer readout')
                patch = array.reshape(width, width, encoder.CHANNELS).permute(2, 0, 1)
                crop = patch[:, start:stop, start:stop].numpy()
                if name == 'final':
                    if not np.array_equal(crop, parent[i]):
                        raise ValueError(f'Final block differs from the original cache on {field}, tile {i}')
                else:
                    views[name][i] = crop
            if (i+1) % 10 == 0 or i+1 == len(positions):
                progress(f'{field} blocks 6, 9 and 12 · tile {i+1}/{len(positions)}')
    for view in views.values():
        view.flush()
    del views, view
    hashes = {arm: encoder.sha256(directory/(arm+'.npy')) for arm in BLOCKS}
    if len({meta['sha256'], *hashes.values()}) != len(BLOCKS)+1:
        raise ValueError('Indistinguishable feature sets')
    result = dict(inputs=inputs, hashes=hashes, tiles=len(positions), final_cache=meta['sha256'])
    write(directory/'feature.json', result)
    return result


def open_tokens(config, image, search, field, variant, directory):
    record = read(directory/'feature.json')
    if variant not in BLOCKS or record['inputs'] != identity(config, image, search, field):
        raise ValueError('Feature set belongs to another field, search or encoder')
    path = directory/(variant+'.npy')
    if encoder.sha256(path) != record['hashes'][variant]:
        raise ValueError('Depth feature content changed')
    values = np.load(path, mmap_mode='r', allow_pickle=False)
    size = encoder.RECIPE['token_crop'][1]-encoder.RECIPE['token_crop'][0]
    if (values.shape != (len(encoder.tile_origins(image.shape)), encoder.CHANNELS, size, size)
            or values.dtype != np.float32 or not np.isfinite(values).all()):
        raise ValueError('Invalid depth feature grid')
    return values, record['hashes'][variant]
