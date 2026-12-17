"""Drawing-blind interruption proposals for the two frozen late logit grids.

The caller authenticates the original model, calibration, fold-local maps and
prerequisite assessment. The operator consumes no drawings, weights or held
outcomes. It proposes equal numbers of pixels for two score increments. It
never changes the scores, forces a connection or chooses the increment.
"""
from collections import Counter
from hashlib import sha256
from math import floor, isfinite
from statistics import median

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from nomad_harness import evidence, geometry
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest


ARMS = ('directional', 'intensity')
# Phase 4 C. The tangent radius is an upper bound on observed support.
RADIUS_NM = 175.
FLANK_NM = 100.
SMOOTH_NM = 10.


def _hash(array):
    return sha256(np.ascontiguousarray(array)).hexdigest()


def _seal(payload):
    return dict(payload, receipt=digest(payload))


def _verify(record):
    if record['receipt'] != digest({k:v for k,v in record.items() if k != 'receipt'}):
        raise ValueError('Changed interruption record')


def _scope(fold, field, grid, role):
    if (field not in MARKED or fold not in GROUPS or grid not in GRIDS
            or role not in ('training','evaluation')
            or (MARKED[field]['group'] == fold) != (role == 'evaluation')):
        raise ValueError('Incorrect field, fold, grid or role for the frozen late panel')


def _tips(mask, labels, pitch):
    """Degree-one ends in the registered chain graph. Stop each arm at its first junction."""
    paths = list(geometry.chains(geometry.thin(mask)))
    degree = Counter(tuple(p) for path in paths for p in (path[0],path[-1]))
    tips = []
    for index, path in enumerate(paths):
        for side, points in (('start',path), ('end',path[::-1])):
            if degree[tuple(points[0])] != 1:
                continue
            distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1)*pitch)]
            stop = int(np.searchsorted(distance, RADIUS_NM, side='right'))
            support = points[:stop].astype(int)
            tips.append(dict(chain=index, side=side, component=int(labels[tuple(support[0])]),
                             points=support.tolist(), distance_nm=distance[:stop].tolist()))
    return tips


def _nearest(tips, pitch):
    """All exact nearest ties between distinct fragments within two maximum windows."""
    if not tips:
        return
    points = np.array([t['points'][0] for t in tips], dtype=np.int64)
    tree = cKDTree(points)
    radius = np.nextafter(2*RADIUS_NM/pitch, np.inf)
    for tip, point in zip(tips, points, strict=True):
        nearest, best = [], None
        for j in sorted(tree.query_ball_point(point, radius)):
            if tips[j]['component'] == tip['component']:
                continue
            delta = points[j]-point
            squared = int(delta@delta)
            if best is None or squared < best:
                nearest, best = [j], squared
            elif squared == best:
                nearest.append(j)
        tip['nearest'] = nearest


def _lane(points, labels, components, image, pitch, normal, offset):
    """Require a single contiguous missing run with the same two predicted supports."""
    row = dict(offset=offset, first=points[0].tolist(), last=points[-1].tolist())
    ids = labels[tuple(points.T)]
    missing = np.flatnonzero(ids == 0)
    if not len(missing):
        return dict(row, reason='no interruption')
    i, j = int(missing[0]), int(missing[-1])+1
    if (j-i != len(missing) or np.any(ids[:i] != components[0]) or np.any(ids[j:] != components[1])):
        return dict(row, reason='additional foreground or multiple gaps')
    span = points[i-1:j+1]
    if not all(evidence.profile_fits(p,normal,pitch,image.shape,extent=FLANK_NM)
               for p in (span[0],span[-1])):
        return dict(row, reason='incomplete intensity support')
    # Each coordinate is monotone along the digital chord. Both offset
    # profiles fit at every point if they fit at its two bounding pixels.
    contrast = evidence.contrast(image, span, np.broadcast_to(normal,span.shape), pitch, FLANK_NM)
    ids = np.ravel_multi_index(span[1:-1].T, labels.shape)
    return dict(row, reason=None, bounds=[span[0].tolist(),span[-1].tolist()],
                pixels=ids.tolist(), contrast=contrast.tolist(), minimum=float(contrast.min()))


def _pair(i, j, tips, labels, image, pitch):
    a, b = (np.asarray(tips[t]['points'][0]) for t in (i,j))
    delta = b-a
    length = np.linalg.norm(delta)
    normal = np.array([-delta[1], delta[0]])/length
    chord = np.rint(np.linspace(a,b,int(np.max(np.abs(delta)))+1)).astype(int)
    components = (tips[i]['component'],tips[j]['component'])
    lanes = [_lane(chord,labels,components,image,pitch,normal,0)]
    # The shared cross-section must remain inside the two original fragments,
    # measured independently in both directions along the chord normal.
    seen = {(0,0)}
    if lanes[0]['reason'] is None:
        for side in (-1,1):
            for step in range(1,floor(FLANK_NM/pitch)+1):
                offset = side*step
                shift = np.rint(offset*normal).astype(int)
                if tuple(shift) in seen:
                    continue
                seen.add(tuple(shift))
                ends = np.stack((a,b))+shift
                if (np.any(ends < 0) or np.any(ends >= labels.shape)
                        or tuple(labels[tuple(ends.T)]) != components):
                    break
                lanes.append(_lane(chord+shift,labels,components,image,pitch,normal,offset))
    return dict(ends=[i,j], length_nm=float(length*pitch), lanes=lanes)


def _observe(field, grid, image, score, pitch, threshold, fold, role):
    _scope(fold, field, grid, role)
    source = MARKED[field]['image']
    if (image.dtype != np.uint8 or image.shape != tuple(MANIFEST['shape_yx'])
            or _hash(image) != source['sha256_uint8_c_order'] or pitch != source['axis_i_step_nm']
            or pitch != source['axis_j_step_nm'] or not 0 < pitch <= FLANK_NM
            or score.dtype != np.float32 or score.shape != image.shape or not np.isfinite(score).all()
            or np.ptp(score) == 0 or isinstance(threshold,(bool,np.bool_)) or not isfinite(threshold)):
        raise ValueError('Expected the registered clean image, pitch and calibrated native logits')
    mask = score >= threshold
    labels, count = ndi.label(mask, np.ones((3,3),dtype=bool))
    tips = _tips(mask, labels, pitch)
    _nearest(tips, pitch)
    smooth = ndi.gaussian_filter(image.astype(np.float64), SMOOTH_NM/pitch, mode='reflect')
    pairs = []
    for i, tip in enumerate(tips):
        if len(tip['nearest']) != 1:
            continue
        j, = tip['nearest']
        if i < j and tips[j]['nearest'] == [i]:
            pairs.append(_pair(i,j,tips,labels,smooth,pitch))
    return _seal(dict(fold=fold, field=field, role=role, grid=grid, pitch_nm=float(pitch),
                      threshold=float(threshold), image_sha256=source['sha256_uint8_c_order'],
                      score_sha256=_hash(score), mask_sha256=_hash(mask),
                      components=int(count), tips=tips, pairs=pairs))


def observe(field, grid, image, score, pitch, threshold, *, fold, role='training'):
    """Produce a local training witness. Neither drawings nor gap-inventory spans enter it."""
    if role != 'training':
        raise ValueError('Only training projections can supply interruption witnesses')
    return _observe(field,grid,image,score,pitch,threshold,fold,role)


def _tangent(tip, pitch, window):
    stop = int(np.searchsorted(tip['distance_nm'], window, side='right'))
    points = np.asarray(tip['points'][:stop], dtype=float)
    normal = evidence.tangent_normal(points, points[0], pitch)
    if normal is None:
        return None
    axis = np.array([-normal[1],normal[0]])
    sign = np.sign(axis @ (points[0]-points.mean(axis=0)))
    return axis*sign if sign else None


def _alignment(tips, pair, pitch, window):
    a, b = (tips[index] for index in pair['ends'])
    direction = np.subtract(b['points'][0],a['points'][0])
    direction = direction/np.linalg.norm(direction)
    axes = (_tangent(a,pitch,window), _tangent(b,pitch,window))
    dots = [float(axis @ chord) if axis is not None else None
            for axis,chord in zip(axes,(direction,-direction),strict=True)]
    normal = np.array([-direction[1],direction[0]])
    transverse = [abs(float(axis @ normal)) if axis is not None else None for axis in axes]
    mutual = float(axes[0] @ axes[1]) if None not in dots else None
    # The signed forward projection must exceed the transverse projection.
    aligned = mutual is not None and mutual < 0 and all(x > y for x,y in zip(dots,transverse,strict=True))
    return dict(tangents=[a.tolist() if a is not None else None for a in axes],
                forward=dots, transverse=transverse, opposing=mutual, aligned=aligned)


def _pools(witness, policy):
    """The two pools differ only by the opposing-tangent gate. Reject contested routes symmetrically."""
    checks, choices, owner, overlaps = [], {}, {}, set()
    for index, pair in enumerate(witness['pairs']):
        central = pair['lanes'][0]
        check = dict(pair=index, reason=central['reason'], offsets=[])
        checks.append(check)
        if check['reason']:
            continue
        if pair['length_nm'] > policy['gap_nm']:
            check['reason'] = 'longer than the training limit'
            continue
        if central['minimum'] < policy['contrast']:
            check['reason'] = 'unsupported central intensity profile'
            continue
        angular = _alignment(witness['tips'], pair, witness['pitch_nm'], policy['tangent_nm'])
        check.update(angular)
        blocked = set()
        pixels = {}
        for lane in pair['lanes']:
            side = np.sign(lane['offset'])
            if side in blocked or lane['reason'] or lane['minimum'] < policy['contrast']:
                blocked.add(side)
                continue
            check['offsets'].append(lane['offset'])
            for pixel, contrast in zip(lane['pixels'], lane['contrast'][1:-1], strict=True):
                rank = (lane['minimum'], contrast)
                if pixel not in pixels or rank > pixels[pixel]:
                    pixels[pixel] = rank
                other = owner.setdefault(pixel, index)
                if other != index:
                    overlaps.update((index,other))
        choices[index] = pixels
    intensity, directional = {}, {}
    for index, pixels in choices.items():
        check = checks[index]
        if index in overlaps:
            check['reason'] = 'overlapping endpoint pairs'
            continue
        intensity.update(pixels)
        if check['aligned']:
            directional.update(pixels)
    return dict(directional=directional, intensity=intensity), checks


def _summarize(training, extract, *, lower_quarter=False):
    """Estimate from eligible observations, giving each represented region one median."""
    fields, summary = {}, {}
    for field, rows in sorted(training.items()):
        stats = {}
        for grid, row in sorted(rows.items()):
            values = sorted(extract(row))
            point = None
            if values:
                point = values[(len(values)-1)//4] if lower_quarter else median(values)
            stats[grid] = dict(count=len(values), estimate=point,
                               minimum=values[0] if values else None, maximum=values[-1] if values else None)
        observed = [s['estimate'] for s in stats.values() if s['count']]
        fields[field] = dict(grids=stats, estimate=median(observed) if observed else None)
    for group in sorted({MARKED[f]['group'] for f in training}):
        observed = [s['estimate'] for f,s in fields.items()
                    if MARKED[f]['group'] == group and s['estimate'] is not None]
        summary[group] = median(observed) if observed else None
    observed = [x for x in summary.values() if x is not None]
    return dict(fields=fields, regions=summary, estimate=median(observed) if observed else None)


def _authorize(authorization):
    """The controller verifies the prerequisite packet against its study before calling derive."""
    decision = authorization.get('assessment', {})
    if (decision.get('action') != 'investigate' or decision.get('source') != 'verified'
            or authorization.get('response_digest') != digest(decision)
            or not all(authorization.get(k) for k in ('packet','result','turn'))):
        raise PermissionError('A verified positive omission-check assessment is required')


def derive(fold, training, authorization):
    """Freeze one common physical rule per fold from both training grids and every eligible field."""
    _authorize(authorization)
    if (fold not in GROUPS or set(training) != {f for f,v in MARKED.items() if v['group'] != fold}
            or any(set(v) != set(GRIDS) for v in training.values())):
        raise ValueError('Require both grids of exactly the training fields for this fold')
    thresholds, witnesses = {}, {}
    for field, rows in training.items():
        witnesses[field] = {}
        for grid, row in rows.items():
            _verify(row)
            if (row['field'] != field or row['grid'] != grid or row['fold'] != fold or row['role'] != 'training'
                    or row['image_sha256'] != MARKED[field]['image']['sha256_uint8_c_order']
                    or row['pitch_nm'] != MARKED[field]['image']['axis_i_step_nm']
                    or thresholds.setdefault(grid, row['threshold']) != row['threshold']):
                raise ValueError('Unpaired calibration or foreign training witness')
            witnesses[field][grid] = row['receipt']

    trace = {}
    policy = dict(fold=fold, authorization=digest(authorization), inventory=authorization['result'],
                  witnesses=witnesses, thresholds=thresholds, trace=trace, budget_pixels=0,
                  tangent_nm=None, gap_nm=None, contrast=None)

    def abstain(reason):
        return _seal(dict(policy, status='abstain', reason=reason))

    def windows(row):
        return [tip['distance_nm'][-1] for tip in row['tips']
                if _tangent(tip, row['pitch_nm'], RADIUS_NM) is not None]

    trace['tangent_nm'] = _summarize(training, windows)
    window = policy['tangent_nm'] = trace['tangent_nm']['estimate']
    if window is None:
        return abstain('no measurable endpoint tangents in training')
    trace['length_nm'] = _summarize(training, lambda w: [
        p['length_nm'] for p in w['pairs'] if p['lanes'][0]['reason'] is None])
    length = trace['length_nm']['estimate']
    if length is None:
        return abstain('no bounded predicted interruptions in training')
    policy['gap_nm'] = min(length, 2*window)

    def positive_profiles(row):
        return [p['lanes'][0]['minimum'] for p in row['pairs'] if p['length_nm'] <= policy['gap_nm']
                and p['lanes'][0]['reason'] is None and p['lanes'][0]['minimum'] > 0]

    trace['contrast'] = _summarize(training, positive_profiles, lower_quarter=True)
    policy['contrast'] = trace['contrast']['estimate']
    if policy['contrast'] is None:
        return abstain('no continuously dark short profiles in training')

    trace['support'] = {}
    def support(row):
        pools, checks = _pools(row, policy)
        counts = {a:len(v) for a,v in pools.items()}
        trace['support'].setdefault(row['field'], {})[row['grid']] = dict(counts=counts, checks=digest(checks))
        return [counts['directional']] if counts['directional'] else []

    trace['budget_pixels'] = _summarize(training, support)
    budget = trace['budget_pixels']['estimate']
    if budget is None:
        return abstain('no clean, unambiguous opposing endpoints in training')
    return _seal(dict(policy, status='ready', reason=None, budget_pixels=floor(budget)))


def propose(image, score, pitch, threshold, policy, *, field, grid, role):
    """Return two budget-matched boolean selections and an auditable local trace."""
    witness = _observe(field,grid,image,score,pitch,threshold,policy['fold'],role)
    return select(score,witness,policy)


def select(score, witness, policy):
    """Apply a frozen rule to this projection's verified tip and intensity evidence."""
    _verify(policy)
    _verify(witness)
    field, grid, role, threshold = (witness[k] for k in ('field','grid','role','threshold'))
    fold = policy['fold']
    _scope(fold, field, grid, role)
    if (witness['fold'] != fold or score.dtype != np.float32 or score.shape != tuple(MANIFEST['shape_yx'])
            or _hash(score) != witness['score_sha256'] or _hash(score >= threshold) != witness['mask_sha256']
            or threshold != policy['thresholds'][grid] or policy['status'] not in ('abstain','ready')):
        raise ValueError('Different projection, late calibration or unknown policy')
    if role == 'training' and policy['witnesses'][field][grid] != witness['receipt']:
        raise ValueError('Training image, mask or logits differ from the frozen witness')
    if policy['status'] == 'ready':
        pools, checks = _pools(witness, policy)
    else:
        pools, checks = {a:{} for a in ARMS}, []
    available = {a:len(v) for a,v in pools.items()}
    count = min(policy['budget_pixels'], *available.values())
    selected, masks = {}, {}
    for arm, pool in pools.items():
        # Both arms use exactly the same ranking, including pixel-level ties.
        selected[arm] = sorted(pool, key=lambda i:(-pool[i][0], -pool[i][1], i))[:count]
        mask = np.zeros(score.shape, dtype=bool)
        mask.ravel()[selected[arm]] = True
        if int(mask.sum()) != count or np.any(score[mask] >= threshold):
            raise ValueError('Interrupted pixels must be unique and absent from the original prediction')
        mask.flags.writeable = False
        masks[arm] = mask
    reason = policy['reason']
    if not count and reason is None:
        reason = ('no opposing tangents with admissible intensity' if available['intensity']
                  else 'no unambiguous short route with continuous intensity')
    trace = dict(policy=policy['receipt'], witness=witness, checks=checks, available=available,
                 budget_pixels=policy['budget_pixels'], status='ready' if count else 'abstain',
                 reason=reason, selected=selected, counts={a:count for a in masks},
                 hashes={a:_hash(m) for a,m in masks.items()},
                 shared_pixels=int(np.count_nonzero(masks['directional'] & masks['intensity'])))
    return masks, _seal(trace)
