"""Geometric matching of a frozen catalogue, blind to image and drawing evidence.

The caller authenticates the pre-reveal catalogue against the registered receipt.
The first and second alternatives retain their original order throughout. Neither
route evidence nor the selection of unequal contests enters the match.
"""
from collections import Counter
from math import floor, isfinite, sqrt
from numbers import Real

import numpy as np

from nomad_harness.data import MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from . import curved_routes, directional_gaps as seals


def _catalogue(pool,mask):
    seals._verify(pool)
    field = pool['field']
    if (field not in MARKED or pool['fold']!=MARKED[field]['group']
            or pool['grid'] not in GRIDS or pool['role']!='evaluation'):
        raise ValueError('Require a frozen held field and grid')
    image = MARKED[field]['image']
    pitch = pool['pitch_nm']
    if (pool['image_sha256']!=image['sha256_uint8_c_order']
            or pitch!=image['axis_i_step_nm'] or pitch!=image['axis_j_step_nm']
            or not isinstance(mask,np.ndarray) or mask.dtype!=np.bool_
            or pool['shape']!=list(mask.shape) or tuple(MANIFEST['shape_yx'])!=mask.shape
            or seals._hash(mask)!=pool['mask_sha256']):
        raise ValueError('Different acquisition or native mask')
    tips = np.asarray(pool['tips'],dtype=np.int64).reshape(-1,2)
    if (len(tips)!=len(pool['tips']) or len(set(map(tuple,tips)))!=len(tips)
            or np.any(tips<0) or np.any(tips>=mask.shape) or not mask[tuple(tips.T)].all()):
        raise ValueError('Ambiguous or uncovered endpoints')
    return tips,pitch


def _paths(a,b,trial,mask,pitch):
    """Recover the original ordered paths. Integrity failures invalidate the packet."""
    paths = curved_routes._mirror(a,b,trial['sag_pixels'])
    left,right = paths
    # Inversion followed by traversal reversal exchanges the endpoints twice.
    # Step vectors appear in reverse order, so lengths and absolute turns match
    # vertex by vertex under index reversal, including all raster ties.
    if (not np.array_equal(left,a+b-right[::-1])
            or not np.array_equal(np.diff(left,axis=0),np.diff(right,axis=0)[::-1])):
        raise ValueError('Paths lack exact central symmetry')
    steps = np.abs(np.diff(left,axis=0))
    diagonal = int(np.count_nonzero(steps.sum(axis=1)==2))
    length_nm = (len(steps)-diagonal+sqrt(2)*diagonal)*pitch
    if (not np.all(steps.max(axis=1)==1) or length_nm!=trial['length_nm']
            or any(not np.array_equal(path[[0,-1]],[a,b]) for path in paths)):
        raise ValueError('Changed digital traversal, length or endpoint identity')
    indexes = []
    for path,recorded in zip(paths,trial['added'],strict=True):
        flat = np.ravel_multi_index(path.T,mask.shape)
        added = np.flatnonzero(~mask[tuple(path.T)])
        if (len(set(flat))!=len(path) or not len(added) or not np.all(np.diff(added)==1)
                or flat[added].tolist()!=recorded):
            raise ValueError('Different order or extent of newly covered pixels')
        indexes.append(added)
    x,y = map(len,indexes)
    shared = set(trial['added'][0]).intersection(trial['added'][1])
    if (x!=y or trial['counts']!=[x,y] or trial['area_nm2']!=x*pitch**2
            or len(shared)!=trial['shared'] or len(shared)>=x):
        raise ValueError('Inconsistent added area or shared pixels')
    return paths,indexes,shared


def _interior(path,added,recorded,shared,pitch,scale_nm):
    """Exclusive additions outside both closed endpoint discs, in traversal order."""
    pixels = path[added]
    exclusive = np.fromiter((p not in shared for p in recorded),dtype=bool,count=len(added))
    distances = [np.sum((pixels-tip)**2,axis=1) for tip in path[[0,-1]]]
    outside = np.minimum(*distances)*pitch**2 > scale_nm**2
    original = np.flatnonzero(exclusive&outside)
    index = added[original]
    if len(index) and (index[0]==0 or index[-1]==len(path)-1):
        raise ValueError('Missing predecessor or successor')
    # Neighbours are taken on the original raster. Removing a shared point
    # cannot change a tangent or introduce a secant across a discontinuity.
    secants = path[index+1]-path[index-1]
    if np.any(np.all(secants==0,axis=1)):
        raise ValueError('Undefined local traversal')
    return (path[index],secants),index.tolist(),original.tolist()


def match(pool,mask,*,scale_nm):
    """Return private contest rows in catalogue order and a sealed aggregate.

    For chord L and height h the two offsets are ±4ht(1−t). Their curvatures
    have equal magnitude at every t, peaking at 8h/L². At either fixed tip
    the two signed transverse slopes differ by 8h/L. Project each tangent
    one registered gradient scale along the chord. The transverse separation
    must be at most one native pitch, i.e. 8*sag_pixels*scale_nm <= L_nm.

    Private indices are zero-based. index counts accepted catalogue contests,
    pair_index and trial_index refer to the unfiltered lists, positions index
    the full raster and added_positions the archived newly added pixels.
    parts holds two (row-column pixels, directed secants) pairs for eligible
    contests only. No route gets truncated to make the support counts agree.
    """
    if (not isinstance(scale_nm,Real) or isinstance(scale_nm,bool)
            or not isfinite(scale_nm) or scale_nm<=0):
        raise ValueError('Expected the registered gradient scale in nm')
    scale_nm = float(scale_nm)
    tips,pitch = _catalogue(pool,mask)
    rows,unique,seen = [],set(),set()
    excluded = Counter(endpoint_tangent=0,empty_support=0,unequal_support=0)
    added = shared_count = endpoint = filtered = locations = eligible = 0
    for pair_index,pair in enumerate(pool['pairs']):
        i,j = pair['ends']
        if not 0<=i<j<len(tips) or (i,j) in seen:
            raise ValueError('Ambiguous tip pair or traversal order')
        seen.add((i,j))
        a,b = tips[i],tips[j]
        chord = float(np.linalg.norm(b-a)*pitch)
        limit = floor(min(curved_routes.CORRIDOR,chord**2/(8*curved_routes.MIN_RADIUS))/pitch)
        if chord!=pair['chord_nm'] or (pair['trials'] and
                (chord>curved_routes.MAX_CHORD or len(pair['trials'])!=limit)):
            raise ValueError('Changed chord or curvature range')
        for trial_index,trial in enumerate(pair['trials']):
            sag = trial['sag_pixels']
            if type(sag) is not int or sag!=trial_index+1:
                raise ValueError('Changed bend order')
            if trial['reason']:
                continue
            paths,indexes,shared = _paths(a,b,trial,mask,pitch)
            parts,positions,original = [],[],[]
            for path,index,recorded in zip(paths,indexes,trial['added'],strict=True):
                part,at,source = _interior(path,index,recorded,shared,pitch,scale_nm)
                parts.append(part)
                positions.append(at)
                original.append(source)
                added += len(index)
                shared_count += len(shared)
                endpoint += len(index)-len(shared)-len(at)
            support = list(map(len,positions))
            reason = None
            if 8*sag*scale_nm>chord:
                reason = 'endpoint_tangent'
            elif not min(support):
                reason = 'empty_support'
            elif support[0]!=support[1]:
                reason = 'unequal_support'
            if reason:
                excluded[reason]+=1
                filtered += sum(support)
            else:
                eligible+=1
                locations+=sum(support)
                for pixels,_ in parts:
                    unique.update(np.ravel_multi_index(pixels.T,mask.shape).tolist())
            rows.append(dict(index=len(rows),pair_index=pair_index,trial_index=trial_index,
                             ends=[i,j],sag_pixels=sag,positions=positions,added_positions=original,
                             reason=reason,support=support,parts=None if reason else parts))
    if (len(rows)!=pool['competing'] or eligible+sum(excluded.values())!=len(rows)
            or shared_count+endpoint+filtered+locations!=added):
        raise ValueError('Incomplete matched catalogue')
    summary = seals._seal(dict(field=pool['field'],fold=pool['fold'],grid=pool['grid'],
        geometry=pool['receipt'],scale_nm=scale_nm,competing=len(rows),eligible=eligible,
        excluded=dict(excluded),added_locations=added,shared_locations=shared_count,
        endpoint_locations=endpoint,filtered_locations=filtered,
        locations=locations,unique_locations=len(unique)))
    return rows,summary
