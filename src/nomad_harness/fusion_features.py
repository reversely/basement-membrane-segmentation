"""Local feature contrast at native pixel centres, and equal-width training-only fusion."""
from collections import Counter
from functools import lru_cache

import numpy as np
from scipy import sparse

from . import contour_decisions, encoder, grid_features, metrics
from .data import MARKED


def alignment(size,stride):
    """Integer bilinear weights avoid mistaking rounding on affine patches for local structure."""
    core,pitch = encoder.CORE,grid_features.TOKEN
    if stride not in (core,core//2) or size<2:
        raise ValueError('Unregistered field grid')
    lo,hi = encoder.RECIPE['token_crop']
    copies = core//stride
    denom = 2*pitch
    rows,cols,values = [],[],[]
    for i,start in enumerate(range(0,size,stride)):
        pixels = np.arange(start,min(start+core,size))
        count = np.minimum(pixels//stride+1,copies)
        lower,rem = np.divmod((pixels-start+encoder.HALO)*2+1-pitch-denom*lo,denom)
        if lower.min()<0 or lower.max()+1>=hi-lo:
            raise ValueError('Interpolation exceeds the archived token crop')
        for offset,weights in enumerate((denom-rem,rem)):
            rows.append(pixels)
            cols.append(i*(hi-lo)+lower+offset)
            values.append(weights*(copies//count))
    matrix = sparse.csr_matrix((np.concatenate(values).astype(np.int32),
                               (np.concatenate(rows),np.concatenate(cols))),
                              shape=(size,len(range(0,size,stride))*(hi-lo)))
    if not np.all(matrix.sum(axis=1)==denom*copies):
        raise ValueError('Incomplete spatial alignment')
    return matrix,denom*copies


def neighborhood(matrix):
    ids = np.pad(np.arange(matrix.shape[0]),1,mode='reflect')
    return matrix[ids[:-2]]+matrix+matrix[ids[2:]]


@lru_cache(maxsize=1)
def stencil(shape,stride):
    """9 times the centre minus the 3 by 3 sum equals 8 times centre minus mean of eight."""
    y,dy = alignment(shape[0],stride)
    x,dx = alignment(shape[1],stride)
    yy,xx = neighborhood(y),neighborhood(x)
    # 9 y*x - yy*xx = 3 y*(3 x-xx) + (3 y-yy)*xx. Skip identically zero rows.
    a,b = 3*y-yy,3*x-xx
    rows = np.flatnonzero((np.diff(a.indptr)[:,None]!=0)|(np.diff(b.indptr)[None,:]!=0))
    weights = 3*sparse.kron(y,b,format='csr')+sparse.kron(a,xx,format='csr')
    weights = weights[rows]
    if np.any(weights.sum(axis=1)):
        raise ValueError('Nonzero mass in contrast filter')
    return rows,weights.astype(np.float64),8*dx*dy


def contrast(tokens,shape,stride=encoder.CORE):
    rows,weights,scale = stencil(tuple(shape),stride)
    width = encoder.RECIPE['token_crop'][1]-encoder.RECIPE['token_crop'][0]
    ny,nx = (len(range(0,n,stride)) for n in shape)
    if tokens.shape!=(ny*nx,encoder.CHANNELS,width,width) or tokens.dtype!=np.float32:
        raise ValueError('Unexpected frozen token grid')
    grid = tokens.reshape(ny,nx,encoder.CHANNELS,width,width)
    vectors = grid.transpose(0,3,1,4,2).reshape(-1,encoder.CHANNELS).astype(np.float64)
    values = np.zeros(shape,np.float64)
    batch = 8192
    for start in range(0,len(rows),batch):
        span = slice(start,start+batch)
        delta = weights[span]@vectors
        values.ravel()[rows[span]] = np.sqrt(np.einsum('ij,ij->i',delta,delta))/scale
    if not np.isfinite(values).all() or not values.any():
        raise ValueError('No usable local feature contrast')
    return values


def ranks(values,distribution):
    if (distribution.ndim!=1 or not len(distribution) or (np.diff(distribution)<0).any()
            or not np.isfinite(distribution).all() or not np.isfinite(values).all()):
        raise ValueError('Invalid training contrast distribution')
    left = np.searchsorted(distribution,values,'left')
    right = np.searchsorted(distribution,values,'right')
    return (left+right)/(2.*len(distribution))


def gate(first,other,distributions,block):
    a = ranks(first,distributions['middle'])
    b = ranks(other,distributions[block])
    total = a+b
    return np.divide(b,total,out=np.full_like(total,.5),where=total>0)


def weighting(arm,field,contrasts,distributions):
    if arm=='uniform':
        return .5
    if arm not in ('gate','adjacent','shuffled'):
        raise ValueError('Unknown gate')
    block = 'late' if arm=='adjacent' else 'final'
    w = gate(contrasts['middle'],contrasts[block],distributions,block)
    return contour_decisions.shuffled(w,field) if arm=='shuffled' else w


def fuse(a,b,weight):
    if a.shape!=b.shape or np.any(weight<0) or np.any(weight>1):
        raise ValueError('Invalid aligned features or weights')
    return ((1.-weight)*a+weight*b).astype(np.float32)


def sweep(scores,masks,target=None):
    """All painted-score events, with exact counts of selected unmarked area at each cutoff."""
    if (not scores or set(scores)!=set(masks) or any(a.dtype!=np.float32 or a.shape!=masks[f].shape
            or masks[f].dtype!=bool or not masks[f].any() or not np.isfinite(a).all() for f,a in scores.items())):
        raise ValueError('Incomplete training maps')
    groups = Counter(MARKED[f]['group'] for f in scores)
    levels = np.unique(np.concatenate([a[masks[f]] for f,a in scores.items()]))
    levels = np.append(levels,np.nextafter(levels[-1],np.float32(np.inf)))
    recall = np.zeros(len(levels))
    dice = np.zeros_like(recall)
    for f,a in scores.items():
        hit = contour_decisions.counts(a[masks[f]],levels)
        selected = contour_decisions.counts(a.ravel(),levels)
        scale = 1/(len(groups)*groups[MARKED[f]['group']])
        n = int(masks[f].sum())
        dice += scale*2*hit/(selected+n)
        recall += scale*hit/n
    i = np.flatnonzero(dice>=dice.max()-1e-12)[-1]
    if target is None:
        target = float(recall[i])
    distance = np.abs(recall-target)
    tied = np.flatnonzero(distance<=distance.min()+1e-12)
    j = tied[np.flatnonzero(dice[tied]>=dice[tied].max()-1e-12)[-1]]
    def result(index):
        t = float(levels[index])
        actual = {f:metrics.binary_metrics(a>=t,masks[f]) for f,a in scores.items()}
        for metric,expected in [('dice',dice[index]),('recall',recall[index])]:
            measured = sum(v[metric]/(len(groups)*groups[MARKED[f]['group']]) for f,v in actual.items())
            if abs(measured-expected)>1e-12:
                raise ValueError('Calibration does not reproduce from full masks')
        return dict(threshold=t,recall=float(recall[index]),dice=float(dice[index]))
    return dict(original=result(i),matched=result(j),target=target,residual=float(recall[j])-target,
                training=list(scores),cutoffs=len(levels))
