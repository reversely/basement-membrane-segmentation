"""Frozen DINOv2 tokens, with label-free content-addressed native-grid caching.

Only the 18x18 tokens that influence a 224-pixel core are retained. Bilinear
sampling uses the original 32-to-448 grid, never a resized 18-token grid.
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
VENDOR = ROOT / 'third_party/dinov2'
CORE, HALO, TILE, CHANNELS = 224, 112, 448, 384
RECIPE = {'model': 'dinov2_vits14', 'tile': TILE, 'halo': HALO, 'core': CORE,
          'origin': [0, 0], 'stride': CORE, 'tokens': 'x_norm_patchtokens',
          'normalization': 'ImageNet RGB; replicated uint8 grayscale / 255',
          'padding': 'numpy reflect', 'interpolation': 'bilinear align_corners=False',
          'token_crop': [7, 25], 'dtype': 'float32'}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def identity(weights, expected_digest):
    import torch
    if sha256(weights) != expected_digest:
        raise ValueError('Encoder checkpoint digest mismatch')
    source = json.loads((VENDOR / 'SOURCE.json').read_text())
    for name, digest in source['files'].items():
        if sha256(VENDOR / name) != digest:
            raise ValueError(f'Encoder source digest mismatch: {name}')
    return {'checkpoint_sha256': expected_digest, 'source': source,
            'adapter_sha256': sha256(__file__), 'torch': torch.__version__,
            'numpy': np.__version__, 'device': 'cpu', 'threads': 4, 'recipe': RECIPE}


def load_encoder(weights, expected_digest):
    import torch
    identity(weights, expected_digest)
    os.environ['XFORMERS_DISABLED'] = '1'
    sys.path.insert(0, str(VENDOR))
    from dinov2.models.vision_transformer import vit_small
    torch.set_num_threads(4)
    torch.manual_seed(0)
    torch.use_deterministic_algorithms(True)
    model = vit_small(img_size=518, patch_size=14, init_values=1.0, block_chunks=0)
    model.load_state_dict(torch.load(weights, map_location='cpu', weights_only=True), strict=True)
    return model.eval().requires_grad_(False)


def tile_origins(shape):
    return [(y, x) for y in range(0, shape[0], CORE) for x in range(0, shape[1], CORE)]


def cache_spec(image, encoder_identity):
    if image.dtype != np.uint8 or image.ndim != 2:
        raise ValueError('Encoder input must be native uint8 grayscale')
    spec = {'image_sha256': hashlib.sha256(image.tobytes()).hexdigest(),
            'shape': list(image.shape), 'encoder': encoder_identity}
    key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    return key, spec


def open_cache(directory, image, encoder_identity):
    key, spec = cache_spec(image, encoder_identity)
    directory = Path(directory)
    metadata = json.loads((directory / (key + '.json')).read_text())
    path = directory / (key + '.npy')
    if metadata['inputs'] != spec or sha256(path) != metadata['sha256']:
        raise ValueError('Frozen feature cache integrity failure')
    tokens = np.load(path, mmap_mode='r', allow_pickle=False)
    if tokens.shape != (len(tile_origins(image.shape)), CHANNELS, 18, 18) or tokens.dtype != np.float32:
        raise ValueError('Frozen feature cache shape or dtype mismatch')
    return tokens, metadata


def extract_cache(directory, image, encoder_identity, model, progress=None):
    import torch
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    key, spec = cache_spec(image, encoder_identity)
    if (directory / (key + '.json')).exists():
        return open_cache(directory, image, encoder_identity)[1]
    origins = tile_origins(image.shape)
    padded = np.pad(image, ((HALO, HALO + CORE), (HALO, HALO + CORE)), mode='reflect')
    temporary = directory / (key + '.partial.npy')
    tokens = np.lib.format.open_memmap(temporary, mode='w+', dtype=np.float32,
                                     shape=(len(origins), CHANNELS, 18, 18))
    mean = torch.tensor([.485, .456, .406]).reshape(1, 3, 1, 1)
    std = torch.tensor([.229, .224, .225]).reshape(1, 3, 1, 1)
    started = time.monotonic()
    with torch.inference_mode():
        for index, (y, x) in enumerate(origins):
            tile = torch.from_numpy(padded[y:y+TILE, x:x+TILE].copy()).float()[None, None] / 255
            features = model.forward_features((tile.expand(-1, 3, -1, -1) - mean) / std)['x_norm_patchtokens']
            if features.shape != (1, 1024, CHANNELS) or not torch.isfinite(features).all():
                raise ValueError('Invalid frozen encoder tokens')
            tokens[index] = features.reshape(32, 32, CHANNELS).permute(2, 0, 1)[:, 7:25, 7:25].numpy()
            if progress:
                progress(index + 1, len(origins), time.monotonic() - started)
    tokens.flush()
    del tokens
    path = directory / (key + '.npy')
    temporary.replace(path)
    metadata = {'inputs': spec, 'sha256': sha256(path), 'tiles': len(origins),
                'wall_seconds': time.monotonic() - started, 'bytes': path.stat().st_size}
    pending = directory / (key + '.partial.json')
    pending.write_text(json.dumps(metadata, indent=2) + '\n')
    pending.replace(directory / (key + '.json'))
    return metadata


def interpolate_points(tokens, y, x):
    """Sample cropped tokens at native core pixel centres, returning N x C."""
    scale = np.float32(32 / TILE)
    fy = (np.asarray(y, dtype=np.float32) + HALO + .5) * scale - .5 - 7
    fx = (np.asarray(x, dtype=np.float32) + HALO + .5) * scale - .5 - 7
    iy, ix = np.floor(fy).astype(int), np.floor(fx).astype(int)
    wy, wx = fy - iy, fx - ix
    return ((tokens[:, iy, ix] * (1-wx) + tokens[:, iy, ix+1] * wx) * (1-wy)
            + (tokens[:, iy+1, ix] * (1-wx) + tokens[:, iy+1, ix+1] * wx) * wy).T.astype(np.float32)


def sample_features(tokens, shape, indices):
    ys, xs = np.unravel_index(indices, shape)
    result = np.empty((len(indices), CHANNELS), dtype=np.float32)
    for index, (y, x) in enumerate(tile_origins(shape)):
        select = (ys >= y) & (ys < y+CORE) & (xs >= x) & (xs < x+CORE)
        if select.any():
            result[select] = interpolate_points(tokens[index], ys[select]-y, xs[select]-x)
    return result


def predict_from_tokens(tokens, image, pitch, fitted):
    """Project tokens before interpolation; linear heads commute with interpolation."""
    from .methods import _native
    coeff = fitted.head.coef_[0] / fitted.scaler.scale_
    intercept = float(fitted.head.intercept_[0] - np.dot(coeff, fitted.scaler.mean_))
    native_dimension = 9 if fitted.method == 'W+E' else 0
    if fitted.method not in ('E', 'W+E') or len(coeff) != CHANNELS + native_dimension:
        raise ValueError('Encoder head dimensions mismatch')
    result = np.empty(image.shape, dtype=np.float32)
    for index, (y, x) in enumerate(tile_origins(image.shape)):
        h, w = min(CORE, image.shape[0]-y), min(CORE, image.shape[1]-x)
        token_scores = np.einsum('c,cyx->yx', coeff[native_dimension:], tokens[index], optimize=False)
        ys, xs = np.indices((h, w))
        result[y:y+h, x:x+w] = interpolate_points(token_scores[None], ys.ravel(), xs.ravel()).reshape(h, w)
    if native_dimension:
        native = _native(image, pitch, 'W')
        result += np.einsum('c,yxc->yx', coeff[:native_dimension], native, optimize=False).astype(np.float32)
    result += np.float32(intercept)
    if not np.isfinite(result).all():
        raise ValueError('Nonfinite encoder predictions')
    return result
