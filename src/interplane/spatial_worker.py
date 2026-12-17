"""Fit one residual with the registered weighted rows and per-drawing centerline penalty."""
import hashlib
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    action, packages, inputs = sys.argv[1:]
    sys.path[:0] = [str(Path(__file__).resolve().parent), packages]

import numpy as np
from threadpoolctl import threadpool_limits
import torch


def peak_bytes():
    """Read this worker's native peak resident size without opening a sibling process."""
    if sys.platform=='win32':
        import ctypes as ct

        class Counters(ct.Structure):
            _fields_ = [('size',ct.c_uint32),('faults',ct.c_uint32),('peak',ct.c_size_t),
                        ('other',ct.c_size_t*7)]

        kernel = ct.WinDLL('kernel32',use_last_error=True)
        kernel.GetCurrentProcess.restype = ct.c_void_p
        query = kernel.K32GetProcessMemoryInfo
        query.argtypes = (ct.c_void_p,ct.POINTER(Counters),ct.c_uint32)
        stats = Counters()
        stats.size = ct.sizeof(stats)
        if not query(kernel.GetCurrentProcess(),ct.byref(stats),stats.size):
            raise ct.WinError(ct.get_last_error())
        return stats.peak
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)


def partition(batch):
    names = ('x', 'y', 'mass', 'sites', 'base', 'base_sites', 'lengths')
    if set(batch) != set(names):
        raise ValueError('Expected sampled residual inputs and centerline support')
    x, y, mass, sites, base, base_sites, lengths = (torch.from_numpy(batch[k]) for k in names)
    if (x.ndim != 2 or x.shape[1] != 4 or not len(x) or sites.ndim != 2 or sites.shape[1] != 4
            or not len(sites) or lengths.ndim != 1 or lengths.dtype != torch.int64
            or (lengths <= 0).any() or lengths.sum() != len(sites)
            or y.shape != (len(x),) or mass.shape != y.shape or base.shape != y.shape
            or base_sites.shape != (len(sites),) or (mass < 0).any() or ((y != 0) & (y != 1)).any()
            or any(v.dtype != torch.float32 or not torch.isfinite(v).all()
                   for v in (x, y, mass, sites, base, base_sites))):
        raise ValueError('Invalid residual training partition')
    return x, y, mass, sites, base, base_sites, lengths.tolist()


def train(batch, recipe):
    from numeric import evaluate, save

    x, y, mass, sites, base, base_sites, lengths = partition(batch)
    seed = recipe['seed']
    torch.random.default_generator.manual_seed(seed)
    model = torch.nn.Linear(x.shape[1], 1)
    with torch.no_grad():
        model.weight.zero_()
        model.bias.zero_()
    initial = hashlib.sha256(b''.join(p.detach().numpy().tobytes() for p in model.parameters())).digest()
    order = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=recipe['lr'], weight_decay=recipe['weight_decay'])
    losses, penalties, draws = [], [], []
    steps = 0
    for _ in range(recipe['epochs']):
        indices = torch.randperm(len(y), generator=order)
        draws.append(hashlib.sha256(indices.numpy().tobytes()).digest())
        total, extra = 0., 0.
        for ids in indices.split(recipe['batch']):
            opt.zero_grad(set_to_none=True)
            logits = base[ids] + model(x[ids]).flatten()
            main = torch.nn.functional.binary_cross_entropy_with_logits(logits, y[ids], weight=mass[ids])
            term = evaluate(base_sites + model(sites).flatten(), lengths)
            (main + term).backward()
            opt.step()
            steps += 1
            total += main.item() * len(ids)
            extra += term.item() * len(ids)
        losses.append(total / len(y))
        penalties.append(extra / len(y))
    save('coefficients', model.weight.detach().numpy().ravel())
    save('bias', model.bias.detach().numpy())
    save('initialization', np.frombuffer(initial, dtype=np.uint8))
    save('permutations', np.frombuffer(b''.join(draws), dtype=np.uint8).reshape(len(draws), -1))
    save('training_loss', losses)
    save('penalties', penalties)
    save('iterations', np.int64(steps))
    save('peak_bytes', np.int64(peak_bytes()))


if __name__ == '__main__':
    if action != 'residual':
        raise ValueError('Expected the residual solver')
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    path = Path(inputs)
    with np.load(path/'rows.npz', allow_pickle=False) as batch, threadpool_limits(limits=2, user_api='blas'):
        train(batch, json.loads((path/'recipe.json').read_text(encoding='utf-8')))
