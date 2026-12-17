"""Fold-local spatial operating points with a shuffled band and an equally calibrated linear head."""
from collections import Counter

import numpy as np
from scipy import ndimage as ndi

from . import encoder, metrics
from .data import MARKED
from .ledger import digest_bytes


def shuffled(values,field):
    if field not in MARKED:
        raise ValueError('Expected a registered field')
    rng = np.random.Generator(np.random.PCG64(int(field[1:])))
    return rng.permutation(values.ravel()).reshape(values.shape)


def band(scores,threshold):
    selected = scores>=threshold
    contour = selected & ~ndi.binary_erosion(selected,structure=ndi.generate_binary_structure(2,2))
    if not contour.any():
        return contour
    return ndi.distance_transform_edt(~contour)<=encoder.TILE//32


def grid(scores,cutoff,recipe):
    steps = recipe['steps_per_logit']
    n = steps*recipe['span_logits']
    if not (steps>0 and n>0 and scores and np.isfinite(cutoff)):
        raise ValueError('Invalid threshold grid')
    low = min(float(v.min()) for v in scores.values())
    high = np.nextafter(np.float32(max(v.max() for v in scores.values())),np.float32(np.inf))
    values = np.unique(np.r_[low,cutoff+np.arange(-n,n+1)/steps,high].astype(np.float32))
    if not np.isfinite(values).all() or cutoff not in values:
        raise ValueError('Missing original cutoff or invalid training endpoints')
    return values


def counts(values,levels):
    # Bin once at native precision. Equality selects the entire tied score.
    n = np.bincount(np.searchsorted(levels,values,side='right'),minlength=len(levels)+1)
    return np.cumsum(n[:0:-1])[::-1]


def measure(scores,truth,levels,inside):
    if (inside.dtype!=bool or scores.shape!=inside.shape or scores.dtype!=np.float32
            or not np.isfinite(scores).all() or truth.dtype!=bool or truth.shape!=inside.shape or not truth.any()):
        raise ValueError('Mismatched field, band or drawing')
    def pairs(mask):
        # Rows index the outside threshold. Columns index the inside threshold.
        a = counts(scores[mask & ~inside],levels)
        b = counts(scores[mask & inside],levels)
        return a[:,None]+b[None,:]
    hit = pairs(truth)
    total = pairs(np.ones_like(truth))
    return 2*hit/(total+int(truth.sum())),hit/int(truth.sum())


def select(dice,recall,levels,target,local):
    permitted = np.tri(len(levels),dtype=bool) if local else np.eye(len(levels),dtype=bool)
    valid = permitted & (recall>=target-1e-12)
    if not valid.any():
        raise ValueError('Training recall target was not reachable')
    # The last entry in row-major order prioritizes higher outer then higher inner threshold.
    best = np.flatnonzero(valid & (dice>=dice[valid].max()-1e-12))[-1]
    outer,inner = np.unravel_index(best,dice.shape)
    return dict(outer=float(levels[outer]),inner=float(levels[inner]),dice=float(dice[outer,inner]),
                recall=float(recall[outer,inner]),eligible=int(valid.sum()))


def margin(scores,inside,rule):
    if rule['inner']>rule['outer']:
        raise ValueError('A band can only lower the local threshold')
    if rule['inner']==rule['outer']:
        return scores,rule['outer']
    cutoff = np.where(inside,np.float32(rule['inner']),np.float32(rule['outer']))
    values = scores-cutoff
    if not np.array_equal(values>=0,scores>=cutoff):
        raise ValueError('A spatial decision changed during projection')
    return values,0.


def calibrate(scores,masks,cutoff,recipe,target=None):
    if not scores or set(scores)!=set(masks):
        raise ValueError('Incomplete training fields')
    groups = Counter(MARKED[f]['group'] for f in scores)
    weights = {f:1/(len(groups)*groups[MARKED[f]['group']]) for f in scores}
    levels = grid(scores,cutoff,recipe)
    i = int(np.searchsorted(levels,cutoff))
    curves = {k:np.zeros((2,len(levels),len(levels))) for k in ('contour','shuffled')}
    bands = {}
    for f,values in scores.items():
        inside = band(values,cutoff)
        bands[f] = dict(area=int(inside.sum()),sha256=digest_bytes(inside.tobytes()))
        for k,mask in [('contour',inside),('shuffled',shuffled(inside,f))]:
            if int(mask.sum())!=bands[f]['area']:
                raise ValueError('Control changed band coverage')
            curves[k] += weights[f]*np.asarray(measure(values,masks[f],levels,mask))
    main,control = curves.values()
    if not np.array_equal(main.diagonal(axis1=1,axis2=2),control.diagonal(axis1=1,axis2=2)):
        raise ValueError('Global threshold sweep depends on the spatial partition')
    original = dict(outer=cutoff,inner=cutoff,dice=float(main[0,i,i]),recall=float(main[1,i,i]))
    if target is None:
        target = original['recall']
    rules = dict(original=original)
    for k,v in [('global',main),*curves.items()]:
        rules[k] = select(*v,levels,target,k!='global')
    # Check every decision against full pixel masks, independently of the histogram sweep.
    actual = {k:{'dice':0.,'recall':0.} for k in rules}
    for f,values in scores.items():
        area = band(values,cutoff)
        for k,r in rules.items():
            projected,t = margin(values,shuffled(area,f) if k=='shuffled' else area,r)
            stats = metrics.binary_metrics(projected>=t,masks[f])
            for m in actual[k]:
                actual[k][m] += stats[m]*weights[f]
    if any(abs(v-rules[k][m])>1e-12 for k,row in actual.items() for m,v in row.items()):
        raise ValueError('Threshold sweep disagrees with direct native decisions')
    return dict(rules=rules,target=target,training=list(scores),bands=bands,levels=len(levels),
                first=float(levels[0]),last=float(levels[-1]),sha256=digest_bytes(levels.tobytes()))


def decisions(scores,calibration,field):
    rules = calibration['rules']
    inside = band(scores,rules['original']['outer'])
    control = shuffled(inside,field)
    if int(inside.sum())!=int(control.sum()):
        raise ValueError('Unpaired validation band')
    return ({k:margin(scores,control if k=='shuffled' else inside,v) for k,v in rules.items()},
            dict(area=int(inside.sum()),band=digest_bytes(inside.tobytes()),control=digest_bytes(control.tobytes())))
