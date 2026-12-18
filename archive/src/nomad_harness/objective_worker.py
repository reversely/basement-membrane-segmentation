"""One isolated weighted classifier. The signed objective sees only logits, grouped by drawing."""
import hashlib
import json
from pathlib import Path
import sys

action,packages,inputs = sys.argv[1:]
sys.path[:0] = [str(Path(__file__).resolve().parent),packages]
import numpy as np
import torch
from threadpoolctl import threadpool_limits

from numeric import evaluate, save


def train(data,recipe):
    if action!='tanh':
        raise ValueError('Only the trained nonlinear head may receive the objective')
    x,y,weights,sites = [torch.from_numpy(data[k]) for k in ('x','y','mass','sites')]
    lengths = data['lengths'].tolist()
    if weights.shape!=y.shape or len(sites)!=sum(lengths) or len(y)!=len(x) or not len(sites):
        raise ValueError('Invalid training partition')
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
            logits = model(x[ids]).flatten()
            if recipe['weighted']:
                baseline = torch.nn.functional.binary_cross_entropy_with_logits(logits,y[ids],weight=weights[ids])
            else:
                baseline = torch.nn.functional.binary_cross_entropy_with_logits(logits,y[ids])
            term = evaluate(model(sites).flatten(),lengths)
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
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    path = Path(inputs)
    with np.load(path/'rows.npz',allow_pickle=False) as data,threadpool_limits(limits=2,user_api='blas'):
        train(data,json.loads((path/'recipe.json').read_text(encoding='utf-8')))
