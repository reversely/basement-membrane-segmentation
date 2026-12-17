"""Independent threshold and profile measurements for the frozen directional comparison."""
from dataclasses import dataclass
from math import fsum, isfinite
from numbers import Real

import numpy as np

from . import evidence, metrics
from .ledger import digest_bytes
from .research import digest


METRICS = ('dice', 'precision', 'recall', 'Err', 'displacement_nm', 'reach')


@dataclass(frozen=True)
class _Sites:
    """Only reached ordinals and their two absolute errors need survive the field evaluation."""
    indices: np.ndarray
    errors: np.ndarray


def _check(score, truth, ref):
    if (score.ndim != 2 or score.dtype.kind != 'f' or not np.isfinite(score).all()
            or truth.dtype != bool or truth.shape != score.shape or ref['smooth'].shape != score.shape
            or len(ref['ids']) != len(set(ref['ids'])) or len(ref['ids']) != len(ref['centres'])):
        raise ValueError('Expected aligned finite scores, a boolean drawing and unique reference sites')


def _reference(ref):
    return digest(dict(ids=ref['ids'], pitch=ref['pitch'],
                       **{k: digest_bytes(ref[k].tobytes()) for k in ('centres', 'normals', 'contrast100')}))


def _endpoint(score, truth, ref, threshold):
    """Use a single inclusive operating point for both overlap and profile admission."""
    cutoff = float(threshold)
    overlap = metrics.binary_metrics(score >= cutoff, truth)
    if not overlap['painted']:
        overlap['recall'] = None
    profiles = evidence.profile_evidence(score, score, ref, cutoff, inclusive=True)
    values = profiles['summary']['all']
    row = dict(overlap, threshold=cutoff, eligible=values['eligible'], reached=values['reached'],
               profile_ties=values['ties'], reach=values['reach'], Err=values['median_absolute_error'],
               displacement_nm=values['median_displacement_nm'])
    return row, profiles['records']


def deployed(score, truth, ref, threshold):
    """Keep the independent training cutoff fixed on the entire native field."""
    _check(score, truth, ref)
    if not isinstance(threshold, Real) or isinstance(threshold, bool) or not isfinite(threshold):
        raise ValueError('Expected a finite training cutoff')
    return _endpoint(score, truth, ref, threshold)[0]


def _bracket(positive, target):
    """Each positive logit is the highest cutoff giving its tied group's cumulative recall."""
    levels, counts = np.unique(positive, return_counts=True)
    hits = np.cumsum(counts[::-1])
    recalls = hits/positive.size
    support = [float(recalls[0]), float(recalls[-1])]
    upper = int(np.searchsorted(recalls, target))
    if upper == len(hits) or not upper and target < recalls[0]:
        return support, []
    if target == recalls[upper]:
        weights = [(upper, 1.)]
    else:
        # Work in hit counts to avoid loss of precision between consecutive
        # marked-pixel ranks. The registered median target is exact in binary.
        numerator, denominator = target.as_integer_ratio()
        offset = numerator*positive.size - denominator*int(hits[upper-1])
        step = denominator*int(hits[upper]-hits[upper-1])
        if not 0 < offset < step:
            raise ValueError('Unbracketed recall target')
        weights = [(upper-1, (step-offset)/step), (upper, offset/step)]
    return support, [(float(levels[-1-i]), int(hits[i]), int(counts[-1-i]), w) for i, w in weights]


def _sites(records, count):
    rows = [(i, abs(r['placed_contrast']-r['reference_contrast']), abs(r['displacement_nm']))
            for i, r in enumerate(records) if r['reached']]
    if len(rows) != count:
        raise ValueError('Different reached-site denominator')
    indices = np.fromiter((r[0] for r in rows), dtype=np.intp, count=count)
    errors = np.asarray([r[1:] for r in rows], dtype=np.float64).reshape(count, 2)
    indices.setflags(write=False)
    errors.setflags(write=False)
    return _Sites(indices, errors)


def matched(score, truth, ref, target):
    """Return a JSON-safe curve estimate and private, compact per-endpoint site arrays.

    The reference is evidence.reference(image, truth, pitch). Treat every marked
    pixel as a positive, including those whose logit is negative. No artificial
    zero-recall point, interpolated mask or interpolated score threshold is used.
    """
    _check(score, truth, ref)
    if not isinstance(target, Real) or isinstance(target, bool) or not 0 <= target <= 1:
        raise ValueError('Expected a recall target in [0, 1]')
    positive = score[truth]
    result = dict(target=float(target), available=False, reason=None, reference=_reference(ref),
                  painted=int(positive.size), eligible=len(ref['ids']), support=None,
                  endpoints=[], metrics=dict.fromkeys(METRICS))
    if not positive.size:
        result['reason'] = 'no_painted_pixels'
        return result, ()
    result['support'], bracket = _bracket(positive, float(target))
    if not bracket:
        result['reason'] = 'outside_positive_recall_support'
        return result, ()
    sites = []
    for threshold, hits, ties, weight in bracket:
        row, records = _endpoint(score, truth, ref, threshold)
        if row['intersection'] != hits or row['painted'] != positive.size or row['eligible'] != result['eligible']:
            raise ValueError('Marked-pixel rank or profile denominator changed')
        result['endpoints'].append(dict(row, weight=weight, painted_ties=ties))
        sites.append(_sites(records, row['reached']))
    for key in METRICS:
        if all(v[key] is not None for v in result['endpoints']):
            result['metrics'][key] = fsum(v['weight']*v[key] for v in result['endpoints'])
    if not result['eligible']:
        result['reason'] = 'no_eligible_profiles'
    elif any(not v['reached'] for v in result['endpoints']):
        result['reason'] = 'no_reached_profiles_at_endpoint'
    else:
        result['available'] = True
    return result, tuple(sites)


def shared(left, right):
    """Re-estimate both medians on one intersection, then interpolate each side.

    Left is the before condition. Differences are right minus left. No common
    profiles is an observed empty set. Missing curve support leaves its size unknown.
    """
    a, b = left[0], right[0]
    if any(a[k] != b[k] for k in ('target', 'reference', 'painted', 'eligible')):
        raise ValueError('Different recall target, drawing or reference sites')
    changes = dict(before=None, after=None, difference=None)
    result = dict(changes, available=False, reason=None, count=None, eligible=a['eligible'],
                  displacement_nm=changes.copy())
    for row, sites in (left, right):
        if (len(sites) != len(row['endpoints'])
                or any(len(s.indices) != v['reached'] for s, v in zip(sites, row['endpoints']))):
            raise ValueError('Missing endpoint site records')
        if not sites:
            result['reason'] = row['reason']
            return result
    common = left[1][0].indices
    for endpoint in (*left[1][1:], *right[1]):
        common = np.intersect1d(common, endpoint.indices, assume_unique=True)
    result['count'] = len(common)
    if not len(common):
        result['reason'] = a['reason'] or b['reason'] or 'no_common_reached_profiles'
        return result
    for label, (row, sites) in (('before', left), ('after', right)):
        medians = [np.median(site.errors[np.searchsorted(site.indices, common)], axis=0) for site in sites]
        for column, recipient in enumerate((result, result['displacement_nm'])):
            recipient[label] = fsum(v['weight']*pair[column] for v, pair in zip(row['endpoints'], medians))
    for recipient in (result, result['displacement_nm']):
        recipient['difference'] = recipient['after'] - recipient['before']
    result['available'] = True
    return result
