"""Find the closest achievable training rate without breaking any ties in a score map."""
from collections import Counter

import numpy as np

from .comparisons import compare
from .metrics import binary_metrics


def at_cutoff(scores,masks,groups,cutoff):
    rows = {f:binary_metrics(values>=cutoff,masks[f]) for f,values in scores.items()}
    return compare(rows,rows,set(groups.values()))['candidate']


def increments(score,truth,objective,weight):
    if (truth.dtype!=bool or score.shape!=truth.shape or not truth.any()
            or not np.isfinite(score).all() or objective not in ('recall','precision')):
        raise ValueError('Invalid calibrated field')
    values,inverse = np.unique(score.ravel(),return_inverse=True)
    n = np.cumsum(np.bincount(inverse)[::-1])
    hits = np.cumsum(np.bincount(inverse,weights=truth.ravel())[::-1])
    painted = int(truth.sum())
    rate = hits/(n if objective=='precision' else painted)
    dice = 2*hits/(n+painted)
    return values[::-1],np.diff(np.r_[0.,rate])*weight,np.diff(np.r_[0.,dice])*weight


def choose(scores,masks,groups,objective,target):
    if (not 0<=target<=1 or not scores or set(scores)!=set(masks) or set(scores)!=set(groups)):
        raise ValueError('Invalid training target or unequal field sets')
    counts = Counter(groups.values())
    parts = [increments(v,masks[f],objective,1/(len(counts)*counts[groups[f]])) for f,v in scores.items()]
    levels = np.concatenate([p[0] for p in parts])
    order = np.argsort(-levels,kind='stable')
    sorted_values = levels[order]
    del levels
    start = np.r_[0,np.flatnonzero(sorted_values[1:]!=sorted_values[:-1])+1]
    cutoffs = sorted_values[start]
    del sorted_values
    def totals(index):
        values = np.concatenate([p[index] for p in parts])
        return np.cumsum(np.add.reduceat(values[order],start))
    rates = totals(1)
    error = np.abs(rates-target)
    # Precision is undefined until every field has at least one selected pixel.
    if objective=='precision':
        error[cutoffs>min(p[0][0] for p in parts)] = np.inf
    tied = np.flatnonzero(error<=error.min()+1e-12)
    dice = totals(2)[tied]
    position = np.flatnonzero(dice>=dice.max()-1e-12)[0]
    best = tied[position]
    threshold = float(cutoffs[best])
    actual = at_cutoff(scores,masks,groups,threshold)
    if abs(actual[objective]-rates[best])>1e-10 or abs(actual['dice']-dice[position])>1e-10:
        raise ValueError('Grouped sweep disagrees with binary training masks')
    return dict(threshold=threshold,actual=actual,target=target,residual=actual[objective]-target,
                thresholds=int(len(cutoffs)),equidistant=int(len(tied)))
