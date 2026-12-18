"""Reference-free proposal generation followed by private, paired review evaluation."""
from math import isfinite

import numpy as np

from . import map_evidence, proposals, review, review_policy, review_triggers
from .data import GROUPS, MANIFEST, MARKED
from .encoder import sha256
from .evidence import area_cutoff
from .ledger import digest_bytes
from .metrics import binary_metrics
from .trial_control import digest


def _implementation():
    return {m.__name__:sha256(m.__file__) for m in (proposals, review_policy, review_triggers)} | {
        'evaluator':sha256(__file__), 'metrics':map_evidence.source()}


def _score(array):
    if (list(array.shape) != MANIFEST['shape_yx'] or array.dtype != np.float32
            or not np.isfinite(array).all() or np.ptp(array) == 0):
        raise ValueError('Expected nonconstant finite native float32 scores')
    return digest_bytes(array.tobytes())


def _segmentation(metrics, score, threshold, mask, truth):
    """Bind the trusted evaluator's native recovery and reach to the same operating point."""
    area = metrics.get('0.02', metrics)
    if (metrics.get('threshold', threshold) != threshold
            or any(k in metrics and metrics[k] != area[k] for k in ('R', 'F'))):
        raise ValueError('Changed threshold or 2% area measurements')
    cutoff = area_cutoff(score, .02)[0]
    if area.get('cutoff', cutoff) != cutoff or metrics.get('area_cutoff', cutoff) != cutoff:
        raise ValueError('Review and segmentation use different selected areas')
    measured = binary_metrics(mask, truth)
    if any(metrics[k] != v for k,v in measured.items() if k in metrics or k in review_triggers.SEGMENTATION):
        raise ValueError('Review and segmentation use different masks')
    return {**measured, 'R':area['R'], 'F':area['F']}


def observe(search, fold, field, method, *, image, truth, pitch, score, threshold, metrics,
            placement=None, recover_tangents=False, strong_ids=None):
    """Evaluate one private prediction. A callable truth is opened only after sealing the pool."""
    if (search not in GROUPS or fold == search or field not in MARKED or MARKED[field]['group'] != fold
            or not isinstance(method, str) or not method or '/' in method or type(recover_tangents) is not bool):
        raise ValueError('Invalid development scope or proposal mode')
    spec = MARKED[field]['image']
    if (image.dtype != np.uint8 or list(image.shape) != MANIFEST['shape_yx']
            or digest_bytes(image.tobytes()) != spec['sha256_uint8_c_order']
            or pitch != spec['axis_i_step_nm'] or pitch != spec['axis_j_step_nm'] or not isfinite(threshold)):
        raise ValueError('Wrong clean image, physical calibration or threshold')
    identity = _score(score)
    placement_hash = identity if placement is None else _score(placement)
    if metrics.get('score_hash', identity) != identity:
        raise ValueError('Review and segmentation use different scores')
    mask = score >= threshold
    mask_hash = digest_bytes(mask.tobytes())
    if metrics.get('mask_hash', mask_hash) != mask_hash:
        raise ValueError('Review and segmentation use different masks')

    # The proposal operator receives only predicted maps and the clean acquisition.
    pool = proposals.propose(image, score, pitch, placement=placement, recover_tangents=recover_tangents)
    sealed = digest(pool)
    truth = truth() if callable(truth) else truth
    if (truth.dtype != bool or truth.shape != image.shape
            or int(truth.sum()) != MARKED[field]['drawing']['painted_pixels']):
        raise ValueError('Wrong reference drawing')
    segmentation = _segmentation(metrics, score, threshold, mask, truth)
    targets = review.targets(image, truth, pitch)
    strong = review_triggers.strong_intervals(targets[0])
    if strong_ids is not None and sorted(strong_ids) != sorted(strong):
        raise ValueError('Upper-quarter intervals changed')
    details = map_evidence.review_results(score, pitch, targets, pool)
    if (digest(pool) != sealed or digest_bytes(score.tobytes()) != identity
            or placement is not None and digest_bytes(placement.tobytes()) != placement_hash):
        raise ValueError('Changed sealed review inputs')

    phase = 'inner' if method in ('L','W','E','W+E') else 'adaptive'
    work = dict(job=metrics.get('job', f'{phase}/{search}/{fold}/{method}/0'), field=field,
                score_hash=identity, pool_hash=sealed, pool_size=details['pool_size'],
                eligible=details['eligible'], exclusions=details['excluded'],
                boundary_tie=details['boundary_tie'], results=details['results'])
    retrieval = dict(receipt_hash=digest(work), targets=details['targets'])
    observation = review_triggers.observe(search, fold, field, method, segmentation, dict(work, **retrieval),
                                          score_hash=identity, mask_hash=mask_hash, pool=pool, strong_ids=strong)
    source = dict(score=identity, mask=mask_hash, placement=placement_hash, threshold=float(threshold),
                  image=spec['sha256_uint8_c_order'], truth=digest_bytes(truth.tobytes()), pitch=float(pitch),
                  recover_tangents=recover_tangents, implementation=_implementation())
    result = dict(observation=observation, pool=pool, work=work, retrieval=retrieval, details=details,
                  summary={k:v['summary'] for k,v in work['results'].items()}, source=source)
    return dict(result, receipt=digest(result))


def _observations(rows):
    """Accept only complete evaluator returns and retain the policy's field-keyed interface."""
    implementation = _implementation()
    arm = {}
    for f,v in rows.items():
        if (v['receipt'] != digest({k:x for k,x in v.items() if k != 'receipt'})
                or v['source']['implementation'] != implementation):
            raise ValueError('Changed prospective review record')
        arm[f] = v['observation']
    return arm


def diagnose(search, candidate, comparator, *, smoothing=False):
    """Return the existing region decisions, per-budget stages, changes and authorization traces."""
    return review_triggers.diagnose(search, _observations(candidate), _observations(comparator), smoothing=smoothing)


def _matched(before, after, action):
    old, new = _observations(before), _observations(after)
    if set(old) != set(new):
        raise ValueError('Unmatched review fields')
    for f in old:
        left, right = before[f]['source'], after[f]['source']
        if any(left[k] != right[k] for k in left if k != 'recover_tangents'):
            raise ValueError('A review intervention changed the calibrated maps or reference')
        if action == 'T' and (left['recover_tangents'] or not right['recover_tangents']):
            raise ValueError('T requires original and tensor-recovery observations')
        if action == 'V' and (left != right or before[f]['work']['pool_hash'] != after[f]['work']['pool_hash']):
            raise ValueError('V requires one unchanged proposal pool')
    return old,new


def assess(search, before, after, action, *, combined=False, single_before=None, single_after=None):
    """Estimate T or V and its matched interaction. Reuse the same field results twice for V."""
    old,new = _matched(before, after, action)
    if single_before is not None and single_after is not None:
        single_before,single_after = _matched(single_before, single_after, action)
    return review_triggers.effect(search, old, new, action, combined=combined,
                                  single_before=single_before, single_after=single_after)
