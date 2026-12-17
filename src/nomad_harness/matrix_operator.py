"""Cross frozen readout, classifier and disjoint sample weights without changing their definitions."""
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from . import encoder, head_models, methods, model_state
from .ledger import digest_bytes


def network(x,y,weights,arm,seed,progress):
    """Use the same initialization, order, epochs and AdamW recipe as the single classifier arm."""
    import torch
    if arm not in head_models.ARMS:
        raise ValueError('Unknown head activation')
    if weights is None:
        return head_models.fit(x,y,arm,seed,progress)
    scaler = StandardScaler().fit(x)
    rows = torch.from_numpy(scaler.transform(x).astype(np.float32))
    labels = torch.from_numpy(y.astype(np.float32))
    mass = torch.from_numpy(weights.astype(np.float32))
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model = torch.nn.Sequential(torch.nn.Linear(head_models.DIM,head_models.WIDTH),
                   torch.nn.Tanh() if arm=='tanh' else torch.nn.Identity(),torch.nn.Linear(head_models.WIDTH,1))
        initial = digest_bytes(b''.join(p.detach().numpy().tobytes() for p in model.parameters()))
        order = torch.Generator().manual_seed(seed)
        optimizer = torch.optim.AdamW(model.parameters(),lr=0.001,weight_decay=0.01)
        losses,draws = [],[]
        for epoch in range(head_models.EPOCHS):
            ids = torch.randperm(len(labels),generator=order)
            draws.append(digest_bytes(ids.numpy().tobytes()))
            total = 0.
            for batch in ids.split(head_models.BATCH):
                optimizer.zero_grad(set_to_none=True)
                loss = torch.nn.functional.binary_cross_entropy_with_logits(
                    model(rows[batch]).flatten(),labels[batch],weight=mass[batch])
                loss.backward()
                optimizer.step()
                total += loss.item()*len(batch)
            losses.append(total/len(labels))
            if not np.isfinite(losses[-1]):
                raise ValueError('Nonfinite weighted training loss')
            progress(f'{arm} epoch {epoch+1}/{head_models.EPOCHS}, training loss {losses[-1]:.6f}')
        first,last = model[0],model[2]
        state = dict(mean=scaler.mean_,scale=scaler.scale_,first=first.weight.detach().numpy().T,
                     bias=first.bias.detach().numpy(),last=last.weight.detach().numpy().ravel(),
                     intercept=last.bias.detach().numpy())
    return state,dict(iterations=head_models.EPOCHS*((len(y)+head_models.BATCH-1)//head_models.BATCH),
                      initialization=initial,permutations=draws,seed=seed,training_loss=losses)


def fit(rows,labels,weights,activation,seed,directory,progress):
    path = directory/'state.npz'
    x,y = np.concatenate(rows),np.concatenate(labels)
    if x.shape!=(len(y),head_models.DIM) or y.dtype!=bool or not np.isfinite(x).all():
        raise ValueError('Invalid rows for the matrix')
    w = np.concatenate(weights) if weights else None
    if w is not None and (w.shape!=y.shape or not np.isfinite(w).all() or np.any(w<0) or
            any(not np.isclose(w[s].sum(),s.sum(),rtol=1e-10) for s in (y,~y))):
        raise ValueError('Changed class mass or invalid weights')
    if activation:
        state,report = network(x,y,w,activation,seed,progress)
        np.savez_compressed(path,**state)
    else:
        scaler = StandardScaler().fit(x)
        head = LogisticRegression(C=1,solver='lbfgs',max_iter=1000,random_state=0)
        head.fit(scaler.transform(x),y.astype(int),sample_weight=w)
        if head.n_iter_[0]>=head.max_iter:
            raise ValueError('Logistic factor combination did not converge')
        model_state.save_fitted(path,methods.Fitted('W+E',scaler,head))
        report = dict(iterations=int(head.n_iter_[0]))
    return dict(report,activation=activation,fitted_state_hash=encoder.sha256(path),
                weights=digest_bytes(w.astype('<f8').tobytes()) if w is not None else None)


def load(directory,fit):
    path = directory/'state.npz'
    if encoder.sha256(path)!=fit['fitted_state_hash']:
        raise ValueError('The sealed matrix state has changed')
    return head_models.load(path) if fit['activation'] else model_state.load_fitted(path,'study')


def score(tokens,image,pitch,state,activation):
    if activation:
        with threadpool_limits(limits=1,user_api='blas'):
            values = head_models.score(tokens,image,pitch,state,activation)
    else:
        values = encoder.predict_from_tokens(tokens,image,pitch,state)
    if (values.shape!=image.shape or values.dtype!=np.float32
            or not np.isfinite(values).all() or np.ptp(values)==0):
        raise ValueError('Incomplete training or prediction map')
    return values
