"""One capability-free fit. The submitted function receives training skeleton logits only."""
import hashlib
import json
from pathlib import Path
import sys

ACTION,PACKAGES,INPUTS = sys.argv[1:]
sys.path[:0] = [str(Path(__file__).resolve().parent),PACKAGES]
import numpy as np
from threadpoolctl import threadpool_limits
import torch
from penalty import penalty


def save(key,value):
    v = np.asarray(value)
    if not np.isfinite(v).all():
        raise ValueError('Nonfinite state for '+key)
    np.save(key+'.npy',v.copy(order='C'),allow_pickle=False)


def evaluate(z,lengths):
    term = penalty(z.split(lengths))
    if term.shape!=() or term.dtype!=z.dtype or not torch.isfinite(term):
        raise ValueError('Invalid objective')
    return term


def logistic(batch,recipe):
    from scipy.optimize import minimize
    from sklearn._loss.loss import HalfBinomialLoss
    from sklearn.linear_model._linear_loss import LinearModelLoss

    loss = LinearModelLoss(base_loss=HalfBinomialLoss(),fit_intercept=True)
    x,y,b = batch['x'],batch['y'],batch['skeleton']
    sizes = batch['lengths'].tolist()
    strength = 1/(recipe['C']*len(y))
    def objective(w):
        baseline,grad = loss.loss_gradient(w,x,y,None,strength,1)
        z = torch.from_numpy(b@w[:-1]+w[-1]).requires_grad_(True)
        term = evaluate(z,sizes)
        (g,) = torch.autograd.grad(term,z)
        h = g.numpy()
        grad[:-1] += b.T@h
        grad[-1] += h.sum()
        return baseline+term.item(),grad
    params = np.zeros(x.shape[1]+1,dtype=np.float64)
    result = minimize(objective,params,method='L-BFGS-B',jac=True,
                      options=dict(maxiter=recipe['max_iter'],maxls=50,gtol=recipe['tol'],
                                   ftol=64*np.finfo(float).eps))
    if not result.success or result.nit>=recipe['max_iter']:
        raise ValueError('Unconverged regularized logistic objective: '+str(result.message))
    save('coefficients',result.x[None,:-1])
    save('intercept',result.x[-1:])
    save('iterations',np.int64(result.nit))
    save('loss',np.float64(result.fun))
    save('gradient_norm',np.float64(np.abs(result.jac).max()))


def classifier(batch,recipe):
    x,y,b = [torch.from_numpy(batch[k]) for k in ('x','y','skeleton')]
    sizes = batch['lengths'].tolist()
    seed,width = recipe['seed'],recipe['width']
    torch.random.default_generator.manual_seed(seed)
    model = torch.nn.Sequential(torch.nn.Linear(x.shape[1],width),torch.nn.Tanh(),torch.nn.Linear(width,1))
    initial = hashlib.sha256(b''.join(p.detach().numpy().tobytes() for p in model.parameters())).digest()
    order = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(),lr=recipe['lr'],weight_decay=recipe['weight_decay'])
    main = torch.nn.BCEWithLogitsLoss()
    losses,penalties,draws = [],[],[]
    for _ in range(recipe['epochs']):
        indices = torch.randperm(len(y),generator=order)
        draws.append(hashlib.sha256(indices.numpy().tobytes()).digest())
        total,extra = 0.,0.
        for ids in indices.split(recipe['batch']):
            opt.zero_grad(set_to_none=True)
            baseline = main(model(x[ids]).flatten(),y[ids])
            term = evaluate(model(b).flatten(),sizes)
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
    path = Path(INPUTS)
    recipe = json.loads((path/'recipe.json').read_text(encoding='utf-8'))
    with np.load(path/'rows.npz',allow_pickle=False) as batch,threadpool_limits(limits=2,user_api='blas'):
        if ACTION=='tanh':
            classifier(batch,recipe)
        elif ACTION=='logistic':
            logistic(batch,recipe)
        else:
            raise ValueError('Unknown readout')
