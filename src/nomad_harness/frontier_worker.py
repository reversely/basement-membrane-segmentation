"""Isolated training with one shared centerline objective and fixed depth routing."""
import hashlib
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    action, packages, inputs = sys.argv[1:]
    sys.path[:0] = [str(Path(__file__).resolve().parent),packages]

import numpy as np
import torch
from threadpoolctl import threadpool_limits


def forward(model, routing, x, other=None):
    """Route one initialized matrix, with the same unit order for both loss terms."""
    if routing=='single' and other is None:
        return model(x).flatten()
    if routing not in ('split','reversed') or other is None or x.shape!=other.shape:
        raise ValueError('Expected both aligned depth inputs for a split head')
    first,activation,last = model
    if first.out_features%2:
        raise ValueError('Unequal hidden widths')
    half = first.out_features//2
    a,b = (x,other) if routing=='split' else (other,x)
    left = torch.nn.functional.linear(a,first.weight[:half],first.bias[:half])
    right = torch.nn.functional.linear(b,first.weight[half:],first.bias[half:])
    return last(activation(torch.cat((left,right),dim=1))).flatten()


def partition(data,routing):
    keys = {'x','sites','y','lengths','mass'}
    paired = routing in ('split','reversed')
    if paired:
        keys.update(('x_other','sites_other'))
    if (not paired and routing!='single') or set(data)!=keys:
        raise ValueError('Wrong training inputs for the registered depth routing')
    values = {k:torch.from_numpy(data[k]) for k in keys}
    x,y,weights,sites = (values[k] for k in ('x','y','mass','sites'))
    lengths = values['lengths']
    if (x.ndim!=2 or y.shape!=(len(x),) or weights.shape!=y.shape or not len(y)
            or sites.ndim!=2 or sites.shape[1]!=x.shape[1] or not len(sites)
            or lengths.ndim!=1 or lengths.dtype!=torch.int64 or (lengths<=0).any()
            or lengths.sum()!=len(sites) or (weights<0).any() or ((y!=0)&(y!=1)).any()
            or any(v.dtype!=torch.float32 or not torch.isfinite(v).all()
                   for k,v in values.items() if k!='lengths')
            or paired and (values['x_other'].shape!=x.shape or values['sites_other'].shape!=sites.shape)):
        raise ValueError('Invalid training partition')
    return x,y,weights,sites,lengths.tolist(),values.get('x_other'),values.get('sites_other')


def train(data,recipe):
    from numeric import evaluate, save

    routing = recipe['routing']
    x,y,weights,sites,lengths,other,sites_other = partition(data,routing)
    seed,width = recipe['seed'],recipe['width']
    torch.random.default_generator.manual_seed(seed)
    model = torch.nn.Sequential(torch.nn.Linear(x.shape[1],width),torch.nn.Tanh(),torch.nn.Linear(width,1))
    initial = hashlib.sha256(b''.join(p.detach().numpy().tobytes() for p in model.parameters())).digest()
    order = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(),lr=recipe['lr'],weight_decay=recipe['weight_decay'])
    losses,penalties,draws = [],[],[]
    for _ in range(recipe['epochs']):
        indices = torch.randperm(len(y),generator=order)
        draws.append(hashlib.sha256(indices.numpy().tobytes()).digest())
        total,extra = 0.,0.
        for ids in indices.split(recipe['batch']):
            opt.zero_grad(set_to_none=True)
            logits = forward(model,routing,x[ids],None if other is None else other[ids])
            mass = weights[ids] if recipe['weighted'] else None
            baseline = torch.nn.functional.binary_cross_entropy_with_logits(logits,y[ids],weight=mass)
            term = evaluate(forward(model,routing,sites,sites_other),lengths)
            (baseline+term).backward()
            opt.step()
            total += baseline.item()*len(ids)
            extra += term.item()*len(ids)
        losses.append(total/len(y))
        penalties.append(extra/len(y))
    save('first',model[0].weight.detach().numpy().T)
    save('last',model[2].weight.detach().numpy().ravel())
    save('bias',model[0].bias.detach().numpy())
    save('intercept',model[2].bias.detach().numpy())
    save('initialization',np.frombuffer(initial,dtype=np.uint8))
    save('permutations',np.frombuffer(b''.join(draws),dtype=np.uint8).reshape(len(draws),-1))
    save('training_loss',losses)
    save('penalties',penalties)
    save('iterations',np.int64(recipe['epochs']*((len(x)+recipe['batch']-1)//recipe['batch'])))


if __name__=='__main__':
    if action!='tanh':
        raise ValueError('Expected the registered nonlinear head')
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    path = Path(inputs)
    with np.load(path/'rows.npz',allow_pickle=False) as data,threadpool_limits(limits=2,user_api='blas'):
        train(data,json.loads((path/'recipe.json').read_text(encoding='utf-8')))
