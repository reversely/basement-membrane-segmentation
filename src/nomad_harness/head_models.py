"""Matched shallow pixel classifiers on native and frozen encoder features."""
import math

import numpy as np
from sklearn.preprocessing import StandardScaler

from . import encoder, methods
from .ledger import digest_bytes


ARMS = ('identity', 'tanh')
WIDTH, EPOCHS, BATCH = 16, 12, 1024
NATIVE = methods.features_dim('W', 'study')
DIM = NATIVE + encoder.CHANNELS
SHAPES = dict(mean=(DIM,), scale=(DIM,), first=(DIM, WIDTH), bias=(WIDTH,),
              last=(WIDTH,), intercept=(1,))


def fit(x, labels, arm, seed, progress):
    import torch
    if (arm not in ARMS or x.shape != (len(labels), DIM) or not np.isfinite(x).all()
            or not np.array_equal(np.unique(labels), [0, 1])):
        raise ValueError('Expected a registered arm and finite two-class W+E rows')
    scaler = StandardScaler().fit(x)
    rows = torch.from_numpy(scaler.transform(x).astype(np.float32, copy=False))
    targets = torch.from_numpy(labels.astype(np.float32))
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model = torch.nn.Sequential(torch.nn.Linear(DIM, WIDTH),
            torch.nn.Tanh() if arm == 'tanh' else torch.nn.Identity(), torch.nn.Linear(WIDTH, 1))
        initial = digest_bytes(b''.join(p.detach().numpy().tobytes() for p in model.parameters()))
        order = torch.Generator().manual_seed(seed)
        optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
        loss_fn = torch.nn.BCEWithLogitsLoss()
        losses, draws = [], []
        for epoch in range(EPOCHS):
            indices = torch.randperm(len(labels), generator=order)
            draws.append(digest_bytes(indices.numpy().tobytes()))
            total = 0.
            for batch in indices.split(BATCH):
                optimizer.zero_grad(set_to_none=True)
                loss = loss_fn(model(rows[batch]).flatten(), targets[batch])
                loss.backward()
                optimizer.step()
                total += loss.item() * len(batch)
            losses.append(total / len(labels))
            if not np.isfinite(losses[-1]):
                raise ValueError('Nonfinite training loss')
            progress(f'{arm} epoch {epoch + 1}/{EPOCHS}, training loss {losses[-1]:.6f}')
        first, last = model[0], model[2]
        state = dict(mean=scaler.mean_, scale=scaler.scale_, first=first.weight.detach().numpy().T,
                     bias=first.bias.detach().numpy(), last=last.weight.detach().numpy().ravel(),
                     intercept=last.bias.detach().numpy())
    return state, dict(iterations=EPOCHS * math.ceil(len(labels) / BATCH), training_loss=losses,
                       initialization=initial, permutations=draws, seed=seed)


def load(path):
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(SHAPES):
            raise ValueError('Unexpected classifier state')
        state = {k: data[k] for k in SHAPES}
    if (any(a.shape != SHAPES[k] or a.dtype.kind != 'f' or not np.isfinite(a).all()
            for k, a in state.items()) or np.any(state['scale'] <= 0)):
        raise ValueError('Invalid classifier parameters')
    return state


def _logits(hidden, state, arm):
    if arm not in ARMS:
        raise ValueError('Unknown activation')
    if arm == 'tanh':
        np.tanh(hidden, out=hidden)
    return (hidden @ state['last'] + state['intercept']).astype(np.float32)


def direct(x, state, arm):
    """Independent dense feature path for checking projection on sampled training rows."""
    standardized = (x - state['mean']) / state['scale']
    return _logits(standardized @ state['first'] + state['bias'], state, arm)


def score(tokens, image, pitch, state, arm):
    """Only the first affine projection commutes with token interpolation."""
    native = methods._native(image, pitch, 'W')
    weight = state['first'] / state['scale'][:, None]
    bias = state['bias'] - state['mean'] @ weight
    out = np.empty(image.shape, dtype=np.float32)
    for i, (y, x) in enumerate(encoder.tile_origins(image.shape)):
        h, w = min(encoder.CORE, image.shape[0]-y), min(encoder.CORE, image.shape[1]-x)
        projected = np.einsum('cd,cyx->dyx', weight[NATIVE:], tokens[i], optimize=False)
        yy, xx = np.indices((h, w))
        learned = encoder.interpolate_points(projected, yy.ravel(), xx.ravel())
        hidden = native[y:y+h, x:x+w].reshape(-1, NATIVE) @ weight[:NATIVE]
        hidden += learned
        hidden += bias
        out[y:y+h, x:x+w] = _logits(hidden, state, arm).reshape(h, w)
    if not np.isfinite(out).all() or np.ptp(out) == 0:
        raise ValueError('Invalid pixel logits')
    return out
