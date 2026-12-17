"""Expose matched contributors from the registered frozen overlap projection."""
from statistics import mean

import numpy as np

from .encoder import CORE, CHANNELS, HALO, interpolate_points
from .grid_features import origins
from .methods import _native


STRIDE = CORE//2
AXES = ('y','x')
CLASSES = ('marked','unmarked')
SCOPE = ('all','contained','reflected')
SIDES = ('both','earlier','later')


def project(image, pitch, tokens, model):
    """One unclipped logit contribution for each pixel a tile actually covers."""
    if model.method!='W+E':
        raise ValueError('The contributor comparison is registered for W+E')
    coef = model.head.coef_[0]/model.scaler.scale_
    result = dict(native=np.einsum('c,yxc->yx',coef[:-CHANNELS],_native(image,pitch,'W'),
                                    optimize=False).astype(np.float32),
                  intercept=np.float32(model.head.intercept_[0]-np.dot(coef,model.scaler.mean_)))
    for (y,x),tile in zip(origins(image.shape,0,STRIDE),tokens,strict=True):
        h,w = min(CORE,image.shape[0]-y),min(CORE,image.shape[1]-x)
        ys,xs = np.indices((h,w))
        projected = np.einsum('c,cyx->yx',coef[-CHANNELS:],tile,optimize=False)
        view = interpolate_points(projected[None],ys.ravel(),xs.ravel()).reshape(h,w)
        if not np.isfinite(view).all():
            raise ValueError('Non-finite contributor')
        result[f'{y}_{x}'] = view
    return result


def window(length, mode):
    if mode=='uniform':
        return np.ones(length)
    if mode not in ('central','reversed'):
        raise ValueError('Unknown overlap weighting')
    offsets = np.arange(length)+(STRIDE if mode=='reversed' else 0)
    # Swap the two covered positions before normalization. A singly covered pixel retains full weight.
    return np.square(np.sin(np.pi*((offsets%CORE)+.5)/CORE))


def blend(views, mode):
    native = views['native']
    accum = np.zeros_like(native,dtype=np.float64)
    mass = np.zeros_like(accum)
    for y,x in origins(native.shape,0,STRIDE):
        piece = views[f'{y}_{x}']
        h,w = piece.shape
        region = np.s_[y:y+h,x:x+w]
        weight = window(h,mode)[:,None]*window(w,mode)[None,:]
        accum[region] += piece*weight
        mass[region] += weight
    if np.any(mass<=0) or not np.isfinite(accum).all():
        raise ValueError('Missing or invalid tile contribution')
    score = (accum/mass).astype(np.float32)
    score += native
    score += views['intercept']
    return score


def contained(y,x,shape):
    return (y>=HALO and x>=HALO and y+CORE+HALO<=shape[0] and x+CORE+HALO<=shape[1])


def votes(views,threshold,axis):
    """Accumulate unique comparisons by pixel, reflection status and closer origin."""
    native = views['native']
    pos = origins(native.shape,0,STRIDE)
    # Compare corresponding pixels along one axis. The orthogonal origin is identical.
    decisions = {}
    for y,x in pos:
        tile = views[f'{y}_{x}']
        h,w = tile.shape
        score = tile+native[y:y+h,x:x+w]
        score += views['intercept']
        decisions[y,x] = score>=threshold
    counts = np.zeros((2,2,3,*native.shape),dtype=np.uint8)
    for y,x in pos:
        ny,nx = (y+STRIDE,x) if axis==0 else (y,x+STRIDE)
        if (ny,nx) not in decisions:
            continue
        a,b = decisions[y,x],decisions[ny,nx]
        h,w = min(y+a.shape[0]-ny,b.shape[0]),min(x+a.shape[1]-nx,b.shape[1])
        earlier = a[ny-y:ny-y+h,nx-x:nx-x+w]
        later = b[:h,:w]
        boundary = int(not (contained(y,x,native.shape) and contained(ny,nx,native.shape)))
        # The two full core centers are half a core apart even on clipped edge tiles.
        for side,(lo,hi) in enumerate(((0,STRIDE//2),(STRIDE//2,STRIDE))):
            cut = np.s_[lo:hi,:] if axis==0 else np.s_[:,lo:hi]
            near,far = (earlier[cut],later[cut]) if side==0 else (later[cut],earlier[cut])
            area = counts[boundary,side,:,ny:ny+h,nx:nx+w]
            area[0][cut] += 1
            area[1][cut] += near & ~far
            area[2][cut] += far & ~near
    return counts


def rates(cells, truth):
    n,center,edge = cells
    if n.max()>2 or np.any(center+edge>n):
        raise ValueError('Impossible contributor pair counts')
    values = {}
    for key,mask in zip(CLASSES,(truth,~truth)):
        selected = (n!=0)&mask
        count = int(selected.sum())
        if not count:
            values[key] = dict(pixels=0,pairs=0,center_only=0,edge_only=0,gain=None)
            continue
        pairs = n[selected]
        c,e = center[selected],edge[selected]
        c_weight = float(np.sum(c/pairs,dtype=np.float64))
        e_weight = float(np.sum(e/pairs,dtype=np.float64))
        gain = (c_weight-e_weight)/count
        values[key] = dict(pixels=count,pairs=int(pairs.sum()),center_only=int(c.sum()),
                           edge_only=int(e.sum()),center_weight=c_weight,edge_weight=e_weight,
                           gain=gain if key=='marked' else -gain)
    return values


def compare(views, threshold, truth):
    if truth.dtype!=bool or truth.shape!=views['native'].shape or not np.isfinite(threshold):
        raise ValueError('A paired field and a frozen training cutoff are required')
    result = {}
    for i,axis in enumerate(AXES):
        counts = votes(views,threshold,i)
        rows = {}
        for scope,pool in zip(SCOPE,(counts.sum(axis=0,dtype=np.uint8),counts[0],counts[1])):
            rows[scope] = {}
            for name,cells in zip(SIDES,(pool.sum(axis=0,dtype=np.uint8),pool[0],pool[1])):
                rows[scope][name] = rates(cells,truth)
        unavailable = np.moveaxis(truth,i,0)[:STRIDE]
        rows['unpaired'] = dict(marked=int(unavailable.sum()),unmarked=int((~unavailable).sum()))
        if sum(rows['unpaired'].values())+sum(v['pixels'] for v in rows['all']['both'].values())!=truth.size:
            raise ValueError('Unaccounted single coverage')
        result[axis] = rows
    return result


def aggregate(rows):
    rows = list(rows)
    def value(k):
        xs = [r[k] for r in rows]
        return mean(xs) if xs and None not in xs else None
    return {k:value(k) for k in CLASSES}


def outcome(gains):
    if None in gains.values():
        return 'unavailable'
    if min(gains.values())>=0 and max(gains.values())>0:
        return 'center'
    if max(gains.values())<=0 and min(gains.values())<0:
        return 'edge'
    return 'tie' if not any(gains.values()) else 'trade-off'


def summarize(rows,folds):
    expected = [field for fields in folds.values() for field in fields]
    if len(set(expected))!=len(expected) or set(rows)!=set(expected):
        raise ValueError('Incomplete contributor comparison')
    def pooled(axes,scope,side):
        fields = {f:aggregate({k:row[axis][scope][side][k]['gain'] for k in CLASSES} for axis in axes)
                  for f,row in rows.items()}
        groups = {g:aggregate(fields[f] for f in ids) for g,ids in folds.items()}
        avg = aggregate(groups.values())
        return dict(fields=fields,regions=groups,mean=avg,decision=outcome(avg),
                    signs={g:outcome(r) for g,r in groups.items()})
    scope_results = {s:pooled(AXES,s,'both') for s in SCOPE}
    directions = {axis+'-'+side:pooled([axis],'contained',side) for axis in AXES for side in SIDES}
    main = [scope_results[s] for s in ('all','contained')]
    supported = all(r['decision']=='center' and list(r['signs'].values()).count('center')>=2
                    and set(r['signs'].values())<={'center','tie'} for r in main)
    stable = all(r['decision'] in ('center','tie') for r in directions.values())
    return dict(scopes=scope_results,directions=directions,consistent_directions=stable,
                recurring_advantage=supported,release_weighting=stable and supported)
