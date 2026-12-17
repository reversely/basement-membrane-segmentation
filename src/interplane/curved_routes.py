"""Frozen prediction geometry first, independent marked-chain coverage after sealing.

The caller authenticates the native late projection, calibration and original
gap inventory. No drawing, clean image, orientation or rank enters geometry.
"""
from collections import Counter
from math import ceil, floor, hypot, isfinite, sqrt

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from nomad_harness.data import MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from . import directional_gaps as prior


MAX_CHORD = 2*prior.RADIUS_NM
CORRIDOR = MIN_RADIUS = prior.FLANK_NM


def _mirror(a, b, sag):
    """Sample a parabola at most half a pixel apart, then invert on the lattice."""
    delta = b-a
    length = np.linalg.norm(delta)
    normal = np.array([-delta[1],delta[0]])/length
    t = np.linspace(0.,1.,2*ceil(hypot(length,4*sag))+1)[:,None]
    points = np.rint(a+t*delta+4*t*(1-t)*sag*normal).astype(np.int64)
    path = points[np.r_[True,np.any(np.diff(points,axis=0),axis=1)]]
    return path, a+b-path[::-1]


def _clip(path, labels, components, margin):
    if (path.min()<margin or np.any(path.max(axis=0)>=np.asarray(labels.shape)-margin)):
        return None, 'profile boundary'
    ids = labels[tuple(path.T)]
    pixels = np.ravel_multi_index(path.T,labels.shape)
    added = pixels[ids==0].tolist()
    if len(set(pixels))!=len(path):
        return None, 'revisited pixel'
    if not added:
        return added, 'no exit'
    lo = int(np.argmax(ids==0))
    hi = len(ids)-int(np.argmax(ids[::-1]==0))
    if (hi-lo!=len(added) or np.any(ids[:lo]!=components[0]) or np.any(ids[hi:]!=components[1])):
        return added, 'multiple runs or other foreground'
    return added, None


def _compare(a,b,sag,labels,components,pitch):
    paths = _mirror(a,b,sag)
    (left,x),(right,y) = [_clip(p,labels,components,ceil(prior.FLANK_NM/pitch)) for p in paths]
    counts = [len(v) if v is not None else None for v in (left,right)]
    reason = x or y
    if not reason:
        if counts[0]!=counts[1]:
            reason = 'unequal additions'
        elif set(left)==set(right):
            reason = 'identical additions'
    trial = dict(sag_pixels=sag,counts=counts,reason=reason)
    if reason:
        return trial
    steps = np.abs(np.diff(paths[0],axis=0))
    diagonal = int(np.count_nonzero(steps.sum(axis=1)==2))
    trial.update(length_nm=float((len(steps)-diagonal+sqrt(2)*diagonal)*pitch),
                 area_nm2=float(len(left)*pitch**2),shared=len(set(left)&set(right)),
                 added=[left,right])
    return trial


def geometry(score, threshold, pitch, *, field, fold, grid, role='evaluation'):
    """Exhaust all within-radius tip pairs and admissible integer sagittae."""
    prior._scope(fold,field,grid,role)
    image = MARKED[field]['image']
    if (pitch!=image['axis_i_step_nm'] or pitch!=image['axis_j_step_nm']
            or isinstance(threshold,(bool,np.bool_)) or not isfinite(threshold)
            or score.dtype!=np.float32 or score.shape!=tuple(MANIFEST['shape_yx'])
            or not np.isfinite(score).all() or np.ptp(score)==0):
        raise ValueError('Require calibrated frozen native scores and isotropic pitch')
    mask = score>=threshold
    labels,count = ndi.label(mask,np.ones((3,3),dtype=bool))
    tips = prior._tips(mask,labels,pitch)
    points = np.asarray([v['points'][0] for v in tips],dtype=np.int64).reshape(-1,2)
    search = cKDTree(points).query_pairs(np.nextafter(MAX_CHORD/pitch,np.inf))
    rejected, pairs, accepted = Counter(),[],0
    for i,j in sorted(search):
        a,b = points[i],points[j]
        length = float(np.linalg.norm(b-a)*pitch)
        pair = dict(ends=[i,j],chord_nm=length,trials=[])
        pairs.append(pair)
        components = (tips[i]['component'],tips[j]['component'])
        limit = floor(min(CORRIDOR,length**2/(8*MIN_RADIUS))/pitch)
        if components[0]==components[1] or not limit or length>MAX_CHORD:
            pair['reason'] = ('same component' if components[0]==components[1] else
                              'chord limit' if length>MAX_CHORD else 'subpixel bend')
            rejected[pair['reason']]+=1
            continue
        for sag in range(1,limit+1):
            trial = _compare(a,b,sag,labels,components,pitch)
            pair['trials'].append(trial)
            if trial['reason']:
                rejected[trial['reason']]+=1
            else:
                accepted+=1
    return prior._seal(dict(field=field,fold=fold,grid=grid,role=role,pitch_nm=float(pitch),
                      image_sha256=image['sha256_uint8_c_order'],threshold=float(threshold),
                      score_sha256=prior._hash(score),mask_sha256=prior._hash(mask),
                      shape=list(mask.shape),components=int(count),tips=points.tolist(),pairs=pairs,
                      outside=len(tips)*(len(tips)-1)//2-len(pairs),rejected=dict(rejected),
                      competing=accepted))


def _hits(reference, inventory):
    """Index actual missing samples, keeping distinct chain spans at junctions."""
    shape = reference.truth.shape
    spans = {}
    for i,((coords,_),chain) in enumerate(zip(reference.paths,inventory['chains'],strict=True)):
        if i!=chain['index'] or prior._hash(coords)!=chain['coordinates_sha256']:
            raise ValueError('Different reference chain')
        for s in chain['spans']:
            if s['kind']=='internal':
                points = coords[s['start']:s['stop']]
                spans[s['span_id']] = set(np.ravel_multi_index(points.T,shape).tolist())
    if len(spans)!=inventory['distinct_bounded_spans']:
        raise ValueError('Different bounded span inventory')
    return spans


def coverage(routes, reference, inventory):
    """Count feasible contacts, never use marked sites to choose a route."""
    for row in (routes,inventory):
        prior._verify(row)
    keys = ('field','fold','grid','role','shape','threshold','pitch_nm','mask_sha256','score_sha256','image_sha256')
    if (any(routes[k]!=inventory[k] for k in keys) or reference.field!=routes['field']
            or reference.pitch_nm!=routes['pitch_nm'] or prior._hash(reference.truth)!=inventory['truth_sha256']
            or prior._hash(reference.skeleton)!=inventory['skeleton_sha256']):
        raise ValueError('Different frozen grid or reference')
    spans = _hits(reference,inventory)
    internal = set().union(*spans.values())
    union, reached, different = set(),set(),set()
    contacts, budgets = [],Counter()
    for pair in routes['pairs']:
        for trial in pair['trials']:
            if trial['reason']:
                continue
            left,right = map(set,trial['added'])
            union.update(left,right)
            budgets[len(left)]+=1
            a,b = left&internal,right&internal
            if a or b:
                contacts.append(dict(ends=pair['ends'],sag_pixels=trial['sag_pixels'],
                                     hits=[len(a),len(b)],different=len(a^b)))
                reached.update(a,b)
                different.update(a^b)
    if sum(budgets.values())!=routes['competing']:
        raise ValueError('Different route pair count')
    return prior._seal(dict(**{k:routes[k] for k in ('field','fold','grid','role')},
                      geometry=routes['receipt'],inventory=inventory['receipt'],
                      tips=len(routes['tips']),nearby=len(routes['pairs']),outside=routes['outside'],
                      rejected=routes['rejected'],competing=routes['competing'],
                      budgets={str(k):n for k,n in sorted(budgets.items())},
                      max_added=max(budgets,default=0),unique_pixels=len(union),
                      missed=inventory['counts'],internal_sites=len(internal),
                      reached_sites=len(reached),differential_sites=len(different),
                      spans=len(spans),reached_spans=sum(bool(v&reached) for v in spans.values()),
                      differential_spans=sum(bool(v&different) for v in spans.values()),
                      contacts=contacts))


def summarize(rows):
    """Only the complete held panel can settle the two-grid prerequisite."""
    if set(rows)!=set(MARKED) or any(set(v)!=set(GRIDS) for v in rows.values()):
        raise ValueError('Require every marked field on both grids')
    grids = {}
    for grid in GRIDS:
        fields = {f:r[grid] for f,r in rows.items()}
        for f,row in fields.items():
            prior._verify(row)
            if (row['field'],row['fold'],row['grid'],row['role'])!=(f,MARKED[f]['group'],grid,'evaluation'):
                raise ValueError('Different field, partition or grid')
        contributing = sorted(f for f,r in fields.items() if r['differential_sites'])
        totals = {k:sum(v[k] for v in fields.values()) for k in
                  ('competing','spans','reached_spans','differential_spans','internal_sites',
                   'reached_sites','differential_sites')}
        grids[grid] = dict(**totals,fields=contributing,regions=sorted({MARKED[f]['group'] for f in contributing}),
                           receipts={f:r['receipt'] for f,r in fields.items()})
    eligible = all(v['differential_sites'] for v in grids.values())
    return prior._seal(dict(grids=grids,eligible=eligible,
                       reason=None if eligible else 'No competing internal-miss coverage on one or both grids'))
