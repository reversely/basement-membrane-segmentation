"""Region-excluded linear preference models on paired native stations."""
import numpy as np

from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import digest
from .route_features import REPS

ARMS = ('contrast','native',*(f'shuffled-{i}' for i in range(REPS)))


def statistics(matrix,weights):
    """Sufficient statistics for all one- and two-column least squares objectives.

    No target or route labels are required. Every target margin is one. Normalizing
    here assigns equal mass to stations with one or two available comparisons.
    """
    if (matrix.shape!=(len(weights),len(ARMS)) or not np.isfinite(matrix).all()
            or not np.isfinite(weights).all() or np.any(weights<=0)
            or len(weights) and not np.isclose(weights.sum(),1,rtol=0,atol=1e-12)):
        raise ValueError('Expected the complete finite field and unit station mass')
    def moments(v):
        return np.sum(weights[:,None]*v,axis=0).tolist()
    return dict(rows=len(weights),mean=moments(matrix),square=moments(matrix**2),
                cross=moments(matrix*matrix[:,:1]))


def sources(held):
    if held not in GROUPS:
        raise ValueError('Unknown exclusion group')
    return sorted(f for f,m in MARKED.items() if m['group']!=held)


def _solve(gram,rhs):
    """Small convex NNLS. A boundary optimum in two dimensions lies on an axis."""
    eigenvalues,axes = np.linalg.eigh(gram)
    tol = np.finfo(float).eps*len(gram)*eigenvalues[-1]
    use = eigenvalues>tol
    if np.any(eigenvalues < -tol):
        raise ValueError('Inconsistent paired moments')
    active = axes[:,use]
    minimum = active@((active.T@rhs)/eigenvalues[use])
    if (minimum>=0).all():
        return minimum,int(use.sum())
    # Each scaled nonzero column has squared norm one. On its nonnegative
    # ray the best objective decrease is max(0, rhs_j)^2.
    best = int(np.argmax(rhs))
    boundary = np.zeros(len(rhs))
    boundary[best] = max(0.,rhs[best])
    return boundary,int(use.sum())


def fit(held,panels):
    """Only the four allowed groups' isolated summaries enter this call."""
    if sorted(panels)!=sources(held):
        raise ValueError('Foreign or incomplete training panel')
    groups = {g:sorted(f for f,r in panels.items() if MARKED[f]['group']==g and r['rows']>0)
              for g in GROUPS if g!=held}
    missing = [g for g,v in groups.items() if not v]
    info = dict(fold=held,inputs={f:digest(s) for f,s in panels.items()},groups=groups,missing=missing,
                support=sum(s['rows'] for s in panels.values()))
    if missing:
        return dict(**info,models=[])
    def balance(k):
        result = np.mean([np.mean([panels[f][k] for f in fs],axis=0) for fs in groups.values()],axis=0)
        if result.shape!=(len(ARMS),) or not np.isfinite(result).all():
            raise ValueError('Incomplete training moments')
        return result
    mean,square,cross = map(balance,('mean','square','cross'))
    if np.any(square<0) or cross[0]!=square[0]:
        raise ValueError('Invalid paired second moments')
    models = []
    for i,arm in enumerate(ARMS):
        indices = [0,i] if i else [0]
        rms = np.sqrt(square[indices])
        keep = rms>0
        beta = np.zeros(len(indices))
        rank = 0
        loss = 1.
        if keep.any():
            gram = np.eye(int(keep.sum()))
            if len(gram)>1:
                gram[0,1] = gram[1,0] = cross[i]/(rms[0]*rms[1])
            rhs = mean[indices][keep]/rms[keep]
            beta[keep],rank = _solve(gram,rhs)
            loss += float(beta[keep]@(gram@beta[keep]-2*rhs))
        raw = np.divide(beta,rms,out=np.zeros_like(beta),where=keep)
        if not np.isfinite(raw).all() or loss < -1e-12 or loss>1+1e-12:
            raise ValueError('Unbounded fitted path score')
        models.append(dict(arm=arm,rms=rms.tolist(),beta=beta.tolist(),coefficients=raw.tolist(),
                           rank=rank,zero_columns=np.flatnonzero(~keep).tolist(),loss=max(0.,loss)))
    return dict(**info,models=models)
