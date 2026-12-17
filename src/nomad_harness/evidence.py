"""Trusted Phase 4 explanatory endpoints on unchanged native score maps.

Reference sites and strata depend only on the clean image and drawing. Route
and site records retain stable IDs and denominators, including empty subsets.
"""

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

from .geometry import thin, chains, routes, average


def area_cutoff(score, fraction):
    if not 0 < fraction <= 1 or score.ndim != 2 or not np.isfinite(score).all():
        raise ValueError('Invalid equal-area input')
    count = fraction * score.size
    rank = int(np.ceil(count))
    cutoff = float(np.partition(score.ravel(), score.size-rank)[score.size-rank])
    ties = int(np.count_nonzero(score == cutoff))
    weight = (count-int(np.count_nonzero(score > cutoff))) / ties
    return cutoff, float(weight)


def selection_weights(score, cutoff, tie):
    return (score > cutoff).astype(np.float32) + np.float32(tie)*(score == cutoff)


def tangent_normal(points, centre, pitch):
    near = points[np.linalg.norm(points-centre, axis=1)*pitch <= 175]
    if len(near) < 7:
        return None
    values, vectors = np.linalg.eigh(np.cov(near.T))
    if values[1] <= 4*values[0] or values[1] <= 0:
        return None
    normal = np.array([-vectors[1, 1], vectors[0, 1]])
    if normal[0] < 0 or (normal[0] == 0 and normal[1] < 0):
        normal = -normal
    return normal


def profile_fits(centre, normal, pitch, shape, extent=250):
    endpoints = centre + np.array([-1, 1])[:, None]*normal*(extent/pitch)
    return bool(np.all(endpoints >= 0) and np.all(endpoints <= np.asarray(shape)-1))


def contrast(smoothed, centres, normals, pitch, radius=100):
    centres, normals = np.asarray(centres), np.asarray(normals)
    if not len(centres):
        return np.empty(0)
    def sample(points):
        return ndi.map_coordinates(smoothed, points.T, order=1, mode='nearest', output=np.float64)
    return (sample(centres-normals*radius/pitch)+sample(centres+normals*radius/pitch))/2-sample(centres)


def reference(image, truth, pitch):
    skeleton = thin(truth)
    paths = list(chains(skeleton))
    coords = np.argwhere(skeleton)
    tree = cKDTree(coords)
    centres, normals, ids = [], [], []
    exclusions = {'tangent': 0, 'boundary': 0}
    for point in coords[::4]:
        near = coords[tree.query_ball_point(point, 175/pitch)]
        normal = tangent_normal(near, point, pitch)
        if normal is None:
            exclusions['tangent'] += 1
            continue
        if not profile_fits(point, normal, pitch, image.shape):
            exclusions['boundary'] += 1
            continue
        centres.append(point)
        normals.append(normal)
        ids.append(f'site:{point[0]}:{point[1]}')
    centres, normals = np.asarray(centres).reshape(-1, 2), np.asarray(normals).reshape(-1, 2)
    smooth = ndi.gaussian_filter(image.astype(np.float64), 10/pitch, mode='reflect')
    c100 = contrast(smooth, centres, normals, pitch)
    order = np.argsort(c100, kind='stable')
    strata = np.full(len(order), 'middle', dtype='<U6')
    quarter = len(order)//4
    if quarter:
        strata[order[:quarter]], strata[order[-quarter:]] = 'low', 'high'
    return {'skeleton': skeleton, 'paths': paths, 'centres': centres, 'normals': normals,
            'ids': ids, 'smooth': smooth, 'contrast100': c100, 'strata': strata,
            'exclusions': exclusions, 'pitch': pitch}


def mean_or_none(values):
    return float(np.mean(values)) if len(values) else None


def route_evidence(score, truth, ref, cutoff, tie, length=1000, phase=0):
    triples, ids = [], []
    for chain_id, path in enumerate(ref['paths']):
        for index, triple in enumerate(routes([path], ref['pitch'], length, phase, score.shape)):
            triples.append(triple)
            ids.append(f'route:{chain_id}:{length}:{phase}:{index}')
    if not triples:
        return {'eligible': 0, 'P': None, 'records': [], 'high_bend_P': None, 'low_overlap_P': None}
    triples = np.asarray(triples)
    a, b, chord = (average(score, points) for points in triples.transpose(1, 0, 2, 3))
    difference = a-b
    preference = .5+.5*np.sign(np.round(difference, 10))
    chord_preference = .5+.5*np.sign(np.round(a-chord, 10))
    overlap = average(truth.astype(float), triples[:, 1])
    recovery = average(selection_weights(score, cutoff, tie), triples[:, 0])
    bend = []
    for triple in triples:
        span = triple[0, -1]-triple[0, 0]
        n = np.array([-span[1], span[0]])/np.linalg.norm(span)
        bend.append(np.max(np.abs((triple[0]-triple[0, 0])@n))*ref['pitch'])
    order = np.argsort(bend, kind='stable')
    high = np.zeros(len(triples), dtype=bool)
    high[order[len(order)//2:]] = True
    records = [{'id': identifier, 'difference': float(difference[i]), 'preference': float(preference[i]),
                'chord_preference': float(chord_preference[i]), 'mirror_paint': float(overlap[i]),
                'middle_recovery': float(recovery[i]), 'bend_nm': float(bend[i]), 'high_bend': bool(high[i])}
               for i, identifier in enumerate(ids)]
    return {'eligible': len(records), 'P': mean_or_none(preference),
            'high_bend_P': mean_or_none(preference[high]), 'high_bend_count': int(high.sum()),
            'low_bend_P': mean_or_none(preference[~high]), 'low_bend_count': int((~high).sum()),
            'low_overlap_P': mean_or_none(preference[overlap < .5]), 'low_overlap_count': int((overlap < .5).sum()),
            'records': records}


def profile_evidence(score, placement, ref, cutoff, radius=100, inclusive=False):
    pitch = ref['pitch']
    steps = np.arange(-int(np.floor(100/pitch)), int(np.floor(100/pitch))+1)
    centres, normals = ref['centres'], ref['normals']
    positions = centres[:, None, :] + steps[None, :, None]*normals[:, None, :]
    sampled = ndi.map_coordinates(score, positions.reshape(-1, 2).T, order=1, output=np.float64).reshape(len(centres), len(steps))
    placed = ndi.map_coordinates(placement, positions.reshape(-1, 2).T, order=1, output=np.float64).reshape(len(centres), len(steps))
    admitted = sampled >= cutoff if inclusive else sampled > cutoff
    reached = admitted.any(axis=1)
    equality = (sampled.max(axis=1) == cutoff) if len(centres) else np.empty(0, dtype=bool)
    selected = centres.copy().astype(float)
    offsets = np.zeros(len(centres))
    for i in np.flatnonzero(reached):
        eligible = np.flatnonzero(admitted[i])
        maxima = eligible[placed[i, eligible] == placed[i, eligible].max()]
        ordered = sorted(maxima, key=lambda j: (abs(int(steps[j])), positions[i, j, 0], positions[i, j, 1]))
        chosen = ordered[0]
        selected[i], offsets[i] = positions[i, chosen], steps[chosen]*pitch
    original = contrast(ref['smooth'], centres, normals, pitch, radius)
    shifted = contrast(ref['smooth'], selected, normals, pitch, radius)
    summary = {}
    for label in ('all', 'low', 'middle', 'high'):
        eligible = np.ones(len(centres), dtype=bool) if label == 'all' else ref['strata'] == label
        keep = eligible & reached
        selection = float(original[keep].mean()-original[eligible].mean()) if keep.any() else None
        placement_bias = float((shifted[keep]-original[keep]).mean()) if keep.any() else None
        total = float(shifted[keep].mean()-original[eligible].mean()) if keep.any() else None
        if total is not None and not np.isclose(selection+placement_bias, total, atol=1e-10, rtol=1e-10):
            raise ValueError('Profile bias identity failed')
        summary[label] = {'eligible': int(eligible.sum()), 'reached': int(keep.sum()),
                          'reach': float(keep.sum()/eligible.sum()) if eligible.any() else None,
                          'ties': int((eligible & equality).sum()), 'selection_bias': selection,
                          'placement_bias': placement_bias, 'total_bias': total,
                          'median_absolute_error': float(np.median(np.abs(shifted[keep]-original[keep]))) if keep.any() else None,
                          'median_displacement_nm': float(np.median(np.abs(offsets[keep]))) if keep.any() else None}
    minus = contrast(ref['smooth'], centres-normals, normals, pitch, radius)
    plus = contrast(ref['smooth'], centres+normals, normals, pitch, radius)
    records = [{'id': identifier, 'row': float(centres[i, 0]), 'column': float(centres[i, 1]),
                'stratum': str(ref['strata'][i]), 'reached': bool(reached[i]), 'equal_cutoff': bool(equality[i]),
                'reference_contrast': float(original[i]), 'placed_contrast': float(shifted[i]) if reached[i] else None,
                'displacement_nm': float(offsets[i]) if reached[i] else None,
                'pixel_minus_change': float(minus[i]-original[i]), 'pixel_plus_change': float(plus[i]-original[i])}
               for i, identifier in enumerate(ref['ids'])]
    return {'summary': summary, 'records': records, 'radius_nm': radius, 'inclusive': inclusive,
            'excluded': ref['exclusions']}


def continuity(mask, truth, ref):
    components, count = ndi.label(truth, np.ones((3, 3)))
    found = set(np.unique(components[mask])) - {0}
    longest = []
    for index, path in enumerate(ref['paths']):
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1)*ref['pitch']
        weights = (np.r_[0, steps]+np.r_[steps, 0])/2
        missed = ~mask[tuple(path.astype(int).T)]
        run, maximum = 0., 0.
        for absent, weight in zip(missed, weights):
            run = run+weight if absent else 0.
            maximum = max(maximum, run)
        longest.append({'chain_id': index, 'longest_missed_nm': float(maximum)})
    distances = ndi.distance_transform_edt(~mask)*ref['pitch'] if mask.any() else None
    points = ref['centres'].astype(int)
    sampled = distances[tuple(points.T)] if distances is not None and len(points) else []
    return {'painted_components': count, 'completely_missed_components': count-len(found),
            'selected_components': int(ndi.label(mask, np.ones((3, 3)))[1]),
            'empty_mask': not bool(mask.any()), 'distance_sites': len(points),
            'distance_median_nm': float(np.median(sampled)) if len(sampled) else None,
            'distance_p95_nm': float(np.percentile(sampled, 95)) if len(sampled) else None,
            'chains': longest}


def evaluate(score, truth, ref, threshold, placement=None):
    if score.shape != truth.shape or not np.isfinite(score).all():
        raise ValueError('Invalid evidence map')
    placement = score if placement is None else placement
    if placement.shape != score.shape or not np.isfinite(placement).all():
        raise ValueError('Invalid placement map')
    result = {'binary_continuity': continuity(score >= threshold, truth, ref), 'areas': {}}
    for fraction in (.01, .02, .04):
        cutoff, tie = area_cutoff(score, fraction)
        weights = selection_weights(score, cutoff, tie)
        profiles = profile_evidence(score, placement, ref, cutoff)
        result['areas'][str(fraction)] = {'cutoff': cutoff, 'tie_fraction': tie,
            'R': mean_or_none(weights[ref['skeleton']]), 'F': profiles['summary']['low']['reach'],
            'profiles': profiles, 'continuity': continuity(score > cutoff, truth, ref)}
        if fraction == .02:
            result['routes'] = {f'{length}:{phase}': route_evidence(score, truth, ref, cutoff, tie, length, phase)
                                for length, phase in ((500, 0), (1000, 0), (2000, 0), (1000, .5))}
            result['profile_sensitivity'] = {str(radius): profile_evidence(score, placement, ref, cutoff, radius)
                                             for radius in (50, 150)}
            result['profile_inclusive'] = profile_evidence(score, placement, ref, cutoff, inclusive=True)
    return result
