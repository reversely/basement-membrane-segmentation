"""Audit NOMAD 1.12 endpoints on the 16 December 2026 export.

Run: python nomad_design_checks.py /path/to/extracted/project output_directory
Requires numpy, pandas, scipy, pillow, scikit-learn. Output must be a new directory.
These exploratory measures concern annotations and image cues, not diagnoses.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

GROUPS = [(5, 11, 17), (26,), (28,), (38, 39), (44, 46)]
FIELDS = sum(GROUPS, ())
# Pitch in nm from NeXus. Translations in pixels from the Phase 2 registration pilot.
PITCH = {i: (15.6100340973353 if i == 5 else
             5.51034327145317 if i in (11, 28, 38, 39) else
             3.37704955200024) for i in FIELDS}
PAIRS = {26: (25, 1075, -119), 44: (45, 48, 1107),
         11: (13, 1044, -735), 17: (18, -319, 1286)}
COUNTS = dict(zip(FIELDS, (61658,63571,45318,136871,168338,36682,55943,174224,103547)))


def read(root, field, marked=False):
    """The first 2,048 rows and colour mask match the audited NeXus arrays."""
    paths = root / 'TEM_TIF_files'
    stem = f'Os80_IIb_{field:02d}'
    if marked:
        path, = paths.glob(stem + '_Bas*.tif')
    else:
        path = paths / (stem + '.TIF')
    with Image.open(path) as img:
        a = np.asarray(img)[:2048]
    if marked:
        a = np.ptp(a[:, :, :3], axis=2) > 30
        if a.sum() != COUNTS[field]:
            raise ValueError(f'Mask count differs in {path}')
    if a.shape != (2048, 2048):
        raise ValueError(f'Unexpected dimensions in {path}')
    return a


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


def old_check(image, mask, sk, pitch):
    """Recreate the original site rules and test the intensity-only shortcut."""
    coords = np.argwhere(sk)
    ids = ndi.label(mask, np.ones((3,3)))[0][sk]
    paint = np.argwhere(mask)
    points, offsets = [], []
    for i, a in enumerate(coords):
        if min(*a, *(2047-a))*pitch < 700:
            continue
        if points and np.linalg.norm(np.array(points)[:,0]-a,axis=1).min()*pitch < 1600:
            continue
        d = np.linalg.norm(coords-a,axis=1)*pitch
        same = ids == ids[i]
        near = coords[(d<=175) & same]
        if len(near) < 7:
            continue
        w, v = np.linalg.eigh(np.cov(near.T))
        if w[1] <= 4*w[0]:
            continue
        others = coords[(d>=400) & (d<=550) & same]
        side = (others-a) @ v[:,1]
        if not (np.any(side>0) and np.any(side<0)):
            continue
        triplet = [a]
        for sign in (-1,1):
            f = others[sign*side>0]
            triplet.append(f[np.argmin(np.linalg.norm((f-a)*pitch-sign*475*v[:,1],axis=1))])
        points.append(triplet)
        candidates = sorted(tuple(a + sign*400*v[:,0]/pitch) for sign in (-1,1))
        clearance = [np.linalg.norm((paint-c)*pitch,axis=1).min() for c in candidates]
        offsets.append(candidates[np.argmax(clearance)] if max(clearance)>=300 else None)

    pos = np.asarray(points)
    native = image[tuple(pos.transpose(2,0,1))].astype(float)/255
    def score(centres):
        weight = np.zeros_like(native)
        for c in centres:
            if c is None:
                continue
            dist = np.linalg.norm(pos-c,axis=2)*pitch
            weight += (1+np.cos(np.pi*np.clip((dist-180)/120,0,1)))/2
        values = native + weight*(.25-.5*native)
        return contrast(values)
    def contrast(values):
        scores = 2*np.abs(values-.5)
        return scores[:,1:].mean(1)-scores[:,0]
    focal = score(pos[:,0])
    global_ = contrast(.5*native+.25)
    subset = np.array([c is not None for c in offsets])
    return dict(n=len(pos), wins=int((focal>global_).sum()), off_n=int(subset.sum()),
                off_wins=int((focal[subset]>score(offsets)[subset]).sum()))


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


def routes(paths,pitch,length=1000,phase=0):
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
            if b.min()>=0 and b.max()<=2047:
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


def features(image,p):
    x = image.astype('f')/255.
    out = [x]
    for r in (50,100,250,500):
        width = 2*round(r/p)+1
        mu = ndi.uniform_filter(x,width)
        out.extend([mu,np.sqrt(np.maximum(ndi.uniform_filter(x*x,width)-mu*mu,0))])
    return np.stack(out,-1).reshape(-1,9)


def experiment(root,dest):
    dest.mkdir(parents=True,exist_ok=False)
    old, counts, records, field, repeat = [], [], [], [], []
    train = {}
    for i in FIELDS:
        m = read(root,i,True).ravel()
        rng = np.random.default_rng(i)
        ix = np.concatenate([rng.choice(np.flatnonzero(c),4096,replace=False)
                             for c in (m,~m)])
        train[i] = np.column_stack([features(read(root,i),PITCH[i])[ix],m[ix]])
    for group in GROUPS:
        data = np.concatenate([train[i] for i in FIELDS if i not in group])
        models = {}
        for k in (5,9):
            model = make_pipeline(StandardScaler(), LogisticRegression(C=1,max_iter=1000))
            models[k] = model.fit(data[:,:k], data[:,9])
        for i in group:
            print(f'Checking T{i:02d}', flush=True)
            p = PITCH[i]
            image, mask = read(root,i), read(root,i,True)
            sk = thin(mask)
            old.append(dict(i=i,**old_check(image,mask,sk,p)))
            paths = list(chains(sk))
            batches = {}
            for L,phase in [(500,0),(1000,0),(2000,0),(1000,.5)]:
                batch = np.array(list(routes(paths,p,L,phase)))
                batches[L,phase] = batch
                counts.append(dict(i=i,L=L,phase=phase,n=len(batch),
                    chord=average(mask,batch[:,2]).mean(), mirror=average(mask,batch[:,1]).mean()))
            X = features(image,p)
            x = image.astype('f')/255.
            y0,x0 = np.ogrid[-1023.5:1024.5,-1023.5:1024.5]
            maps = dict(shortcut=2*abs(x-.5), intensity=x, periphery=y0**2+x0**2,
                        flatness=-ndi.gaussian_gradient_magnitude(x,20/p),
                        band=ndi.gaussian_filter(x,20/p)-ndi.gaussian_filter(x,90/p))
            for k,model in models.items():
                maps[f'linear{k}'] = model.decision_function(X[:,:k]).reshape(sk.shape)
            del X
            for name,m in maps.items():
                row = dict(group=group[0],i=i,model=name)
                field.append(dict(**row,**{f'R{q}':whole(m,sk,q/100) for q in (1,2,4)}))
                for (L,phase),batch in batches.items():
                    a,c = comparison(m,batch)
                    mir = average(mask,batch[:,1])
                    records.extend(dict(**row,L=L,phase=phase,arc=j,win=u,chord_win=v,
                                        mirror_paint=h) for j,(u,v,h) in enumerate(zip(a,c,mir)))
                field[-1]['rolled'] = comparison(np.roll(m,(1024,1024),(0,1)),batches[1000,0])[0].mean()
            if i in PAIRS:
                j,dy,dx = PAIRS[i]
                batch = batches[1000,0]
                other = batch + [dy,dx]
                good = (other.min(axis=(1,2,3))>=0) & (other.max(axis=(1,2,3))<=2047)
                Y = features(read(root,j),p)
                for k,model in models.items():
                    z = model.decision_function(Y[:,:k]).reshape(sk.shape)
                    u = comparison(maps[f'linear{k}'],batch[good])[0]
                    v = comparison(z,other[good])[0]
                    repeat.extend(dict(i=i,other=j,model=k,arc=n,first=r,second=s)
                                  for n,r,s in zip(np.where(good)[0],u,v))
                del Y
    for label,rows in [('shortcut',old),('geometry',counts),('routes',records),
                        ('fields',field),('pairs',repeat)]:
        pd.DataFrame(rows).to_csv(dest/(label+'.csv'),index=False)
    print(pd.DataFrame(old).sum().drop('i'))
    f = pd.DataFrame(field)
    r = pd.DataFrame(records).query('L == 1000 and phase == 0')
    f = f.merge(r.groupby(['i','model'],as_index=False).win.mean())
    grouped = f.groupby(['model','group']).mean().drop(columns='i')
    print(grouped.groupby(level=0).mean().round(5))
    grouped.to_csv(dest/'groups.csv')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('project',type=Path)
    args.add_argument('output',type=Path)
    opts = args.parse_args()
    experiment(opts.project,opts.output)
