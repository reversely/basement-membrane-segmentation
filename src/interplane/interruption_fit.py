"""One common additive logit increment for the two equal-budget interruption arms.

The caller authenticates the source projections, masks, cutoffs and training
drawings. This module uses only those in-memory inputs. Frozen late cutoffs
define the optimization objective, independently of subsequent calibration.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import isfinite

import numpy as np

from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.metrics import binary_metrics
from nomad_harness.trial_control import digest

from .directional_gaps import ARMS


_SHAPE = tuple(MANIFEST['shape_yx'])
_MAX = np.finfo(np.float32).max
_LAST = _MAX.view(np.uint32)


def _sha(a):
    return sha256(np.ascontiguousarray(a)).hexdigest()


def _scalar(value):
    if (isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,float,np.integer,np.floating))
            or not -float(_MAX) <= value <= float(_MAX) or not isfinite(value)
            or float(np.float32(value)) != value):
        raise ValueError('Expected a finite, exactly representable float32 value')
    return np.float32(value)


def _score(a):
    if (not isinstance(a,np.ndarray) or a.dtype != np.float32 or a.shape != _SHAPE
            or not np.isfinite(a).all() or a.max() == a.min()):
        raise ValueError('Expected a finite native float32 score plane')


def _mask(a):
    if not isinstance(a,np.ndarray) or a.dtype != bool or a.shape != _SHAPE:
        raise ValueError('Expected a native boolean plane')


def _add(values, step):
    with np.errstate(over='raise',invalid='raise'):
        try:
            return np.add(values,step,dtype=np.float32)
        except FloatingPointError as exc:
            raise ValueError('Offset exceeds the finite float32 score range') from exc


def apply(score, mask, strength):
    """Copy a native logit plane. Only the selected entries receive the frozen strength."""
    _score(score)
    _mask(mask)
    step = _scalar(strength)
    if step < 0:
        raise ValueError('A correction cannot decrease logits')
    result = score.copy()
    if step > 0:
        result[mask] = _add(score[mask],step)
    return result


def _flips(values, threshold):
    """First nonnegative finite float32 whose rounded addition reaches the cutoff."""
    cutoff = _scalar(threshold)
    if (values.ndim != 1 or values.dtype != np.float32 or not np.isfinite(values).all()
            or np.any(values >= cutoff)):
        raise ValueError('All selected logits must be below the frozen cutoff')
    # Positive IEEE-754 bit patterns are monotone from +0 through FLT_MAX.
    # An overflowing probe supplies an upper bracket only. Actual events,
    # predecessors and all applied strengths must give finite logits.
    lo = np.zeros(len(values),dtype=np.uint32)
    hi = np.full_like(lo,_LAST)
    with np.errstate(over='ignore'):
        while np.any(hi-lo > 1):
            mid = lo+((hi-lo) >> 1)
            hit = np.add(values,mid.view(np.float32),dtype=np.float32) >= cutoff
            hi = np.where(hit,mid,hi)
            lo = np.where(hit,lo,mid)
    events = hi.view(np.float32)
    if (np.any(_add(values,events) < cutoff)
            or np.any(_add(values,lo.view(np.float32)) >= cutoff)):
        raise ValueError('Could not certify a minimal finite flip increment')
    return events


def _partition(examples):
    keys = {'group','field','grid','score','truth','threshold','masks'}
    if not isinstance(examples,list) or not examples:
        raise ValueError('Supply all training projections for one fold')
    rows = {}
    for row in examples:
        if not isinstance(row,dict) or not keys <= row.keys():
            raise ValueError('Missing training data')
        f,k = row['field'],row['grid']
        if (not isinstance(f,str) or f not in MARKED or k not in GRIDS
                or row['group'] != MARKED[f]['group'] or (f,k) in rows
                or row.get('role','training') != 'training'):
            raise ValueError('Wrong or duplicate training field, grid or role')
        rows[f,k] = row
    excluded = set(GROUPS)-{row['group'] for row in rows.values()}
    if len(excluded) != 1:
        raise ValueError('Require exactly one excluded acquisition group')
    fold, = excluded
    fields = sorted(f for f,v in MARKED.items() if v['group'] != fold)
    if (set(rows) != {(f,k) for f in fields for k in GRIDS}
            or any(row.get('fold',fold) != fold for row in examples)):
        raise ValueError('Require both grids for every field in all training groups')
    return fold,fields,rows


def _dice(counts, added=0, recovered=0):
    return Fraction(2*(counts['intersection']+int(recovered)),
                    counts['painted']+counts['predicted']+int(added))


def _events(values, painted, cutoff):
    """Count flips and hits cumulatively, activating each tied batch simultaneously."""
    events = _flips(values,cutoff)
    levels, counts = np.unique(events,return_counts=True)
    recovered = np.searchsorted(np.sort(events[painted]),levels,side='right')
    return levels,np.cumsum(counts),recovered,_sha(events)


def _prepare(row):
    score, truth, masks = row['score'],row['truth'],row['masks']
    cutoff = _scalar(row['threshold'])
    _score(score)
    _mask(truth)
    if (not isinstance(masks,dict) or set(masks) != set(ARMS)
            or np.count_nonzero(truth) != MARKED[row['field']]['drawing']['painted_pixels']):
        raise ValueError('Different drawing count or missing interruption arm')
    for m in masks.values():
        _mask(m)
    if len({np.count_nonzero(m) for m in masks.values()}) != 1:
        raise ValueError('Different directional and intensity pixel budgets')
    base = binary_metrics(score >= cutoff,truth)
    record = dict(group=row['group'],threshold=float(cutoff),baseline=base,
                  score_sha256=_sha(score),truth_sha256=_sha(truth),arms={})
    events = {}
    for arm in ARMS:
        mask = masks[arm]
        levels, counts, hits, event_hash = _events(score[mask],truth[mask],cutoff)
        events[arm] = levels,counts,hits
        record['arms'][arm] = dict(mask_sha256=_sha(mask),selected=int(np.count_nonzero(mask)),
                                   events_sha256=event_hash,distinct_events=len(levels))
    return record,events


def _curve(rows, records, events, weights):
    # Each integer-count Dice term changes only at its own flip levels.
    # Accumulate weighted rational differences at the global event indices.
    # An exact tie never needs a numerical tolerance or a secondary criterion.
    levels = np.unique(np.concatenate([np.zeros(1,np.float32),
                                      *(v[0] for row in events.values() for v in row.values())]))
    deltas = [Fraction(0)]*len(levels)
    for (f,k),row in rows.items():
        base = records[f][k]['baseline']
        for arm in ARMS:
            changes, counts, hits = events[f,k][arm]
            if changes.size:
                # The common candidate set must also be safe for earlier-flipping entries.
                _add(row['score'][row['masks'][arm]],levels[-1])
            previous = _dice(base)
            deltas[0] += weights[f]*previous
            for index,added,recovered in zip(np.searchsorted(levels,changes),counts,hits,strict=True):
                current = _dice(base,added,recovered)
                deltas[index] += weights[f]*(current-previous)
                previous = current
    return levels,list(accumulate(deltas))


def fit(examples):
    """Select the smallest exact maximizer over both arms, both grids and four training regions."""
    fold,fields,rows = _partition(examples)
    sizes = Counter(MARKED[f]['group'] for f in fields)
    weights = {f:Fraction(1,len(sizes)*sizes[MARKED[f]['group']]*len(GRIDS)*len(ARMS)) for f in fields}
    records, events, thresholds, drawings = {}, {}, {}, {}
    for f in fields:
        records[f] = {}
        for k in GRIDS:
            record, events[f,k] = _prepare(rows[f,k])
            if (thresholds.setdefault(k,record['threshold']) != record['threshold']
                    or drawings.setdefault(f,record['truth_sha256']) != record['truth_sha256']):
                raise ValueError('Changed cutoff within a grid or drawing between grids')
            records[f][k] = record
    inputs = digest(records)
    levels, curve = _curve(rows,records,events,weights)
    best = max(curve)
    index = curve.index(best)
    strength = float(levels[index])
    selected = flipped = 0
    recovered = Counter()
    replay = Fraction(0)
    for (f,k),row in rows.items():
        record = records[f][k]
        for arm in ARMS:
            changes, counts, hits = events[f,k][arm]
            end = np.searchsorted(changes,levels[index],side='right')
            n, m = (int(counts[end-1]),int(hits[end-1])) if end else (0,0)
            corrected = apply(row['score'],row['masks'][arm],strength)
            measured = binary_metrics(corrected >= record['threshold'],row['truth'])
            base = record['baseline']
            if (measured['predicted'] != base['predicted']+n
                    or measured['intersection'] != base['intersection']+m):
                raise ValueError('Applied score disagrees with the certified flip counts')
            replay += weights[f]*_dice(measured)
            item = record['arms'][arm]
            item.update(flipped=n,recovered=m,metrics=measured,score_sha256=_sha(corrected))
            selected += item['selected']
            flipped += n
            recovered[arm] += m
    if replay != best:
        raise ValueError('Direct training Dice differs from the selected maximum')
    reasons = []
    if not selected:
        reasons.append('No selected pixels on either training arm')
    elif index == 0:
        reasons.append('Zero is the smallest maximizing strength')
    counts = dict(groups=len(sizes),fields=len(fields),field_grids=len(rows),selected=selected,
                  flipped=flipped,recovered=dict(recovered),candidates=len(levels),maximizers=curve.count(best))
    digests = dict(inputs=inputs,candidates=_sha(levels),
                   dice=digest([[v.numerator,v.denominator] for v in curve]))
    body = dict(fold=fold,strength=strength,baseline=float(curve[0]),best=float(best),
                gain=float(best-curve[0]),counts=counts,reasons=reasons,fields=records,digests=digests)
    return dict(body,receipt=digest(body))
