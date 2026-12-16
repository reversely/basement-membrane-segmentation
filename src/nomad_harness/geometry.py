"""Trusted geometry ported from the frozen Phase 4 reference.

Only the six pure geometry/scoring functions are included. The historical pilot
and retired focal-edit task are deliberately absent. Routes accept an explicit
native image shape; the default preserves the audited 2048-square geometry.
"""

import numpy as np
from scipy import ndimage as ndi

def thin(mask):
    """Zhang-Suen thinning with zero exterior."""
    a = np.pad(mask.astype(np.uint8), 1)
    y, x = a.nonzero()
    offsets = [(-1,0),(-1,1),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1)]
    while True:
        n = y.size
        for stage in (0, 1):
            s = [a[y+i, x+j] for i, j in offsets]
            k = sum(s)
            transitions = sum((1-u)*v for u, v in zip(s, s[1:] + s[:1]))
            u, r, d, l = s[::2]
            keep = (u*r*d | r*d*l) if stage == 0 else (u*r*l | u*d*l)
            remove = (k>=2) & (k<=6) & (transitions==1) & (keep==0)
            a[y[remove], x[remove]] = 0
            y, x = y[~remove], x[~remove]
        if n == len(y):
            return a[1:-1,1:-1].astype(bool)


def chains(sk):
    """Maximal trails between tips or junctions, excluding isolated cycles."""
    pixels = set(map(tuple,np.argwhere(sk)))
    def neighbours(pt):
        y,x = pt
        return sorted((y+a,x+b) for a in (-1,0,1) for b in (-1,0,1)
                      if (a or b) and (y+a,x+b) in pixels and
                      not (a*b and ((y+a,x) in pixels or (y,x+b) in pixels)))
    adj = {pt:neighbours(pt) for pt in pixels}
    used = set()
    for pt in sorted(pixels):
        if len(adj[pt]) == 2:
            continue
        for q in adj[pt]:
            if (pt,q) in used:
                continue
            path = [pt,q]
            used.add((q,pt))
            while len(adj[path[-1]]) == 2:
                u,v = path[-2:]
                t = next(a for a in adj[v] if a != u)
                used.add((t,v))
                path.append(t)
            yield np.array(path,dtype=float)


def routes(paths,pitch,length=1000,phase=0,shape=(2048,2048)):
    """Reference, mirror and chord in (row, column) coordinates."""
    for path in paths:
        dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1)*pitch)]
        for j in range(int(dist[-1]/length-phase)):
            t = j+phase+np.linspace(0,1,101)
            a = np.stack([np.interp(t*length,dist,b) for b in path.T],axis=1)
            span = a[-1]-a[0]
            if np.linalg.norm(span)<1e-8:
                continue
            n = np.array([-span[1],span[0]])/np.linalg.norm(span)
            b = a-2*((a-a[0])@n)[:,None]*n
            if b.min() >= 0 and np.all(b <= np.asarray(shape) - 1):
                yield a,b,np.linspace(a[0],a[-1],len(a))


def average(m,points):
    coords = points[:,25:76,:].transpose(2,0,1)
    return ndi.map_coordinates(m,coords,order=1,output=np.float64).mean(1)


def comparison(m,triples):
    a,b,c = (average(m,points) for points in triples.transpose(1,0,2,3))
    return .5+.5*np.sign(np.round(a-b,10)), .5+.5*np.sign(np.round(a-c,10))


def whole(m,sk,q):
    k = q*m.size
    boundary = np.partition(m.ravel(),-int(np.ceil(k)))[-int(np.ceil(k))]
    tie = (k-np.sum(m>boundary))/np.sum(m==boundary)
    return np.mean((m[sk]>boundary)+tie*(m[sk]==boundary))
