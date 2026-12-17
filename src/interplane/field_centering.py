"""Field-wide score offsets and a tie-preserving rank control on complete native logits."""
from math import isfinite

import numpy as np

from nomad_harness import evidence, fixed_board
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS, key

from . import evidence_design


SOURCE = 'five-split-depth'
ARMS = ('late', 'centered', 'opposite', 'midrank')
PRIMARY = 'centered'
CONTROLS = tuple(arm for arm in ARMS if arm != PRIMARY)
AREAS = (.01, .02, .04)


def trigger(reg, r):
    """Require repeated excesses and deficits in four distinct exclusion groups."""
    if (reg, r) != evidence_design.parent(SOURCE):
        raise ValueError('Expected the released depth panel and its unchanged measurements')
    if set(reg['inputs']) != set(GROUPS) or set(r['fields']) != set(MARKED):
        raise ValueError('Incomplete depth comparison')
    fields = {}
    for f, meta in sorted(MARKED.items()):
        group, image = meta['group'], meta['image']
        fold = reg['inputs'][group]
        pitch = image['axis_i_step_nm']
        if (not isfinite(pitch) or not pitch == image['axis_j_step_nm'] > 0
                or f not in fold['test'] or f in fold['train']):
            raise ValueError('Invalid native pitch or group assignment')
        row = r['fields'][f]
        item = fields[f] = dict(group=group, pitch_nm=pitch)
        for grid in GRIDS:
            label = key('late', grid)
            whole = row['metrics'][label]['whole']
            cutoff = r['calibration'][group]['late']['thresholds'][grid]
            p, q, h = (whole[k] for k in ('painted', 'predicted', 'intersection'))
            if (not isfinite(cutoff) or cutoff != row['thresholds'][label]
                    or p != meta['drawing']['painted_pixels'] or p + q - h > np.prod(MANIFEST['shape_yx'])):
                raise ValueError('Invalid native counts or changed late cutoff')
            item[grid] = dict(fixed_board.counts(whole), painted=p, predicted=q, intersection=h,
                              threshold=cutoff, ratio=q/p)
        item['high'] = all(2*item[g]['predicted'] >= 3*item[g]['painted'] for g in GRIDS)
        item['low'] = all(3*item[g]['predicted'] <= 2*item[g]['painted'] for g in GRIDS)
    groups = {k: sorted({v['group'] for v in fields.values() if v[k]}) for k in ('high', 'low')}
    pairs = [dict(high=f, low=h, pitch_nm=a['pitch_nm'])
             for f, a in fields.items() if a['high']
             for h, b in fields.items() if b['low'] and a['group'] != b['group'] and a['pitch_nm'] == b['pitch_nm']]
    checks = dict(high=len(groups['high']) >= 2, low=len(groups['low']) >= 2,
                  distinct=len(set(groups['high'] + groups['low'])) >= 4, opposing_pitch=bool(pairs))
    return dict(eligible=all(checks.values()), fields=fields, groups=groups, opposing_pitch=pairs, checks=checks)


def _native(score):
    if (score.shape != tuple(MANIFEST['shape_yx']) or score.dtype != np.float32
            or not np.isfinite(score).all() or score.min() == score.max()):
        raise ValueError('Expected a finite, varying native float32 field')


def _median(score):
    # Partition in the native dtype, then average in double precision even for even-sized fields.
    n = score.size
    lo, hi = (n - 1)//2, n//2
    ordered = np.partition(score, (lo, hi), axis=None)
    return (float(ordered[lo]) + float(ordered[hi])) / 2


def _midrank(score):
    """Use zero-based starts and exclusive ends. No rank arrays span more than one field."""
    n = score.size
    order = np.argsort(score, axis=None, kind='stable')
    ranked = score.ravel()[order]
    ties = ranked[1:] == ranked[:-1]
    starts = np.arange(n, dtype=np.uint32)
    starts[1:][ties] = 0
    np.maximum.accumulate(starts, out=starts)
    ends = np.arange(1, n+1, dtype=np.uint32)
    ends[:-1][ties] = n
    np.minimum.accumulate(ends[::-1], out=ends[::-1])
    # For the native 2**22 pixels both the integer numerator and the quotient are exact float32.
    starts += ends
    np.divide(starts, 2*n, out=ranked)
    result = np.empty(n, dtype=np.float32)
    result[order] = ranked
    return result.reshape(score.shape)


def _shift(arm, median):
    return {'late': 0., 'centered': -median, 'opposite': median}[arm]


def transform(score, arm):
    """Produce one arm for one clean field without learning or retaining cross-field state."""
    _native(score)
    if arm not in ARMS:
        raise ValueError('Unregistered field transformation')
    if arm == 'late':
        return score.copy()
    if arm == 'midrank':
        return _midrank(score)
    with np.errstate(over='raise'):
        result = np.add(score, _shift(arm, _median(score)), dtype=np.float64).astype(np.float32)
    _native(result)
    return result


def _runs(ties):
    """Count distinct levels, non-singleton levels, and the pixels belonging to those levels."""
    repeated = int(np.count_nonzero(ties))
    groups = int(ties[0]) + int(np.count_nonzero(ties[1:] & ~ties[:-1]))
    return dict(levels=ties.size + 1 - repeated, tied_levels=groups, tied_pixels=repeated + groups)


def _ordering(score, values, arm):
    order = np.argsort(score, axis=None, kind='stable')
    ordered = score.ravel()[order]
    old = ordered[1:] == ordered[:-1]
    del ordered
    outputs = values.ravel()[order]
    del order
    new = outputs[1:] == outputs[:-1]
    if np.any(outputs[1:] < outputs[:-1]) or np.any(old & ~new):
        raise ValueError('Field transformation inverted levels or split ties')
    merged = int(np.count_nonzero(new & ~old))
    if arm == 'midrank':
        # Independently recover every equal-score run from the original sorted field.
        bounds = np.flatnonzero(np.r_[True, ~old, True])
        starts, stops = bounds[:-1], bounds[1:]
        if merged or not np.array_equal(outputs[starts], (starts + stops) / (2*score.size)):
            raise ValueError('Rank control changed ties or assigned incorrect mass')
    return dict(raw=_runs(old), transformed=_runs(new), merged_levels=merged)


def _area(score, fraction, skeleton):
    cutoff, tie = evidence.area_cutoff(score, fraction)
    above, equal = int(np.count_nonzero(score > cutoff)), int(np.count_nonzero(score == cutoff))
    if not 0 < tie <= 1 or not np.isclose(above + equal*tie, fraction*score.size, rtol=1e-14, atol=0):
        raise ValueError('Invalid equal-area mass')
    weights = evidence.selection_weights(score, cutoff, tie)
    record = dict(cutoff=cutoff, above=above, tied=equal, tie_weight=tie)
    if skeleton is not None:
        record['R'] = float(weights[skeleton].mean())
    return record, weights


def _areas(score, values, merged, skeleton):
    if skeleton is not None and (skeleton.shape != score.shape or skeleton.dtype != bool or not skeleton.any()):
        raise ValueError('Invalid native reference skeleton')
    result = {}
    for fraction in AREAS:
        raw, before = _area(score, fraction, skeleton)
        transformed, after = _area(values, fraction, skeleton)
        changed = before != after
        if changed.any() and (not merged or np.any(values[changed] != transformed['cutoff'])):
            raise ValueError('Equal-area selection changed outside a merged cutoff tie')
        item = dict(raw=raw, transformed=transformed, changed_weights=int(changed.sum()))
        if skeleton is not None:
            item.update(changed_skeleton=int(changed[skeleton].sum()), delta_R=transformed['R'] - raw['R'])
        result[str(fraction)] = item
        del before, after
    return result


def audit(score, arm, values, cutoff, *, skeleton=None):
    """Check a frozen cutoff without optimizing it. Only the evaluator may supply a skeleton."""
    _native(score)
    _native(values)
    threshold = float(cutoff)
    if arm not in ARMS or not isfinite(threshold) or abs(threshold) > float(np.finfo(np.float32).max):
        raise ValueError('Expected a registered arm and finite native cutoff')
    median = _median(score)
    ties = _ordering(score, values, arm)
    if arm == 'midrank':
        exact = values.astype(np.float64)
        effective = None
    else:
        shift = _shift(arm, median)
        effective = threshold - shift
        exact = np.add(score, shift, dtype=np.float64)
        if not np.array_equal(exact.astype(np.float32), values):
            raise ValueError('Different transformed logits')
    raw_mask = exact >= threshold
    selected = values >= np.float32(threshold)
    rounding = dict(cutoff=threshold, stored_cutoff=float(np.float32(threshold)), effective_raw=effective,
                    exact_ties=int(np.count_nonzero(exact == threshold)),
                    stored_ties=int(np.count_nonzero(values == np.float32(threshold))),
                    added=int(np.count_nonzero(selected & ~raw_mask)),
                    removed=int(np.count_nonzero(raw_mask & ~selected)))
    rounding['changed'] = rounding['added'] + rounding['removed']
    del exact, raw_mask, selected
    return dict(arm=arm, median=median, ties=ties, rounding=rounding,
                areas=_areas(score, values, ties['merged_levels'], skeleton))
