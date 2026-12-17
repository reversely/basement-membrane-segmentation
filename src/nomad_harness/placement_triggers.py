"""Phase 5 M. Replay one private, training-calibrated smoothing comparison."""
import gzip
from io import BytesIO
import json
from math import isfinite

import numpy as np

from . import (capacity_control, evidence, fixed_board, map_evidence, proposals, review as review_lists,
               review_triggers, smooth_review, smoothing)
from .data import GROUPS, MANIFEST, MARKED
from .encoder import sha256
from .ledger import digest_bytes
from .trial_control import digest


SCALES = tuple(map(str, smoothing.SCALES))
BIAS = ('selection_bias', 'placement_bias', 'total_bias')
REFERENCE = ('id', 'row', 'column', 'reference_contrast', 'stratum', 'pixel_minus_change', 'pixel_plus_change')


def _seal(**row):
    return dict(row, receipt=digest(row))


def _verify(row):
    if row['receipt'] != digest({k:v for k,v in row.items() if k != 'receipt'}):
        raise ValueError('Changed placement evidence')


def _scope(search, parent, scale):
    if search not in GROUPS or parent not in ('W', 'W+E') or str(scale) not in SCALES:
        raise ValueError('Unknown smoothing search, parent or support')
    return dict(review_triggers._groups(search))


def _complete(folds, rows):
    if set(rows) != set(folds) or any(set(rows[g]) != set(ids) for g,ids in folds.items()):
        raise ValueError('Incomplete or foreign placement partition')


def _maps(archive, source, field, scale):
    if digest_bytes(archive) != source['score']:
        raise ValueError('Changed parent predictions')
    with np.load(BytesIO(archive), allow_pickle=False) as data:
        raw = data[field]
    if (list(raw.shape) != MANIFEST['shape_yx'] or raw.dtype != np.float32
            or not np.isfinite(raw).all() or np.ptp(raw) == 0):
        raise ValueError('Invalid native score')
    pitch = MARKED[field]['image']['axis_i_step_nm']
    return raw, smoothing.smooth(raw, pitch, int(scale))


def _check_map(field, score, row):
    fixed_board.counts(row)
    cutoff = row['threshold']
    if (not isfinite(cutoff) or row['painted'] != MARKED[field]['drawing']['painted_pixels']
            or evidence.area_cutoff(score, .02)[0] != row['area_cutoff']
            or (row['routes'] == 0) != (row['P'] is None)
            or row['P'] is not None and not 0 <= row['P'] <= 1):
        raise ValueError('Unmatched support, area or routes')
    mask = score >= cutoff
    if int(mask.sum()) != row['predicted']:
        raise ValueError('Changed calibrated mask')
    return dict(score=digest_bytes(score.tobytes()), mask=digest_bytes(mask.tobytes()), threshold=cutoff)


def _bias(records, keep):
    """Use the full reference as selection baseline, including for paired placement."""
    if not keep:
        return dict.fromkeys((*BIAS, 'Err', 'displacement_nm', 'signed_displacement_nm'))
    reference = np.array([r['reference_contrast'] for r in records])
    original = np.array([r['reference_contrast'] for r in keep])
    moved = np.array([r['placed_contrast'] for r in keep])
    offsets = np.array([r['displacement_nm'] for r in keep])
    selection = float(original.mean() - reference.mean())
    placement = float((moved-original).mean())
    total = float(moved.mean() - reference.mean())
    if not np.isclose(selection+placement, total, rtol=1e-10, atol=1e-10):
        raise ValueError('Broken profile bias identity')
    return dict(selection_bias=selection, placement_bias=placement, total_bias=total,
                Err=float(np.median(np.abs(moved-original))), displacement_nm=float(np.median(np.abs(offsets))),
                signed_displacement_nm=float(offsets.mean()))


def _profiles(field, records, metrics):
    pitch = MARKED[field]['image']['axis_i_step_nm']
    ids = [r['id'] for r in records]
    reached = [r for r in records if r['reached']]
    low = [r for r in records if r['stratum'] == 'low']
    if (len(set(ids)) != len(ids) or len(ids) != metrics['sites'] or len(reached) != metrics['reached']
            or len(low) != len(ids)//4 or metrics['F'] != (sum(r['reached'] for r in low)/len(low) if low else None)):
        raise ValueError('Changed profile identities, reach or strata')
    order = sorted(records, key=lambda r:r['reference_contrast'])
    quarter = len(order)//4
    for i,r in enumerate(order):
        expected = 'low' if i < quarter else 'high' if i >= len(order)-quarter else 'middle'
        if (r['stratum'] != expected or r['id'] != f"site:{int(r['row'])}:{int(r['column'])}"
                or any(int(r[k]) != r[k] or not 0 <= r[k] < size
                       for k,size in zip(('row','column'), MANIFEST['shape_yx']))):
            raise ValueError('Changed reference profile position or contrast rank')
        moved, offset = r['placed_contrast'], r['displacement_nm']
        if (type(r['reached']) is not bool or (moved is not None) != r['reached']
                or (offset is not None) != r['reached'] or r['reached'] and
                (abs(offset) > 100 or offset != round(offset/pitch)*pitch or r['equal_cutoff'])):
            raise ValueError('Invalid transverse placement')
    summary = _bias(records, reached)
    if any(summary[k] != metrics[k] for k in ('Err', 'displacement_nm', 'selection_bias', 'placement_bias')):
        raise ValueError('Changed profile measurements')
    return dict(summary, source=digest(records))


def _pair(after, before, values, baseline, current, prior):
    shared = smoothing.shared_errors(after, before)
    cells = {k:[] for k in ('gained', 'lost', 'shared', 'missed')}
    both = []
    for a,b in zip(after, before, strict=True):
        if any(a[k] != b[k] for k in REFERENCE):
            raise ValueError('Changed profile reference')
        status = ('shared' if b['reached'] else 'gained') if a['reached'] else ('lost' if b['reached'] else 'missed')
        cells[status].append(a['id'])
        if status == 'shared':
            both.append((a,b))
    left = _bias(after, [x for x,_ in both])
    right = _bias(before, [x for _,x in both])
    change = {k:map_evidence.difference(left[k], right[k]) for k in left}
    if any(change[k] != shared[k] for k in ('Err', 'displacement_nm')):
        raise ValueError('Different paired profile errors')
    pixel = {k:dict(median_absolute=float(np.median([abs(a[k]) for a,_ in both])) if both else None,
                    signed_mean=float(np.mean([a[k] for a,_ in both])) if both else None)
             for k in ('pixel_minus_change', 'pixel_plus_change')}
    delta = {k:map_evidence.difference(values[k], baseline[k]) for k in smoothing.ENDPOINTS}
    delta.update(Err=shared['Err'], displacement_nm=shared['displacement_nm'])
    delta.update({k:map_evidence.difference(current[k], prior[k]) for k in BIAS})
    delta.update(shared_placement_bias=change['placement_bias'], signed_displacement_nm=change['signed_displacement_nm'])
    return dict(delta=delta, shared=shared, sites=cells, paired=dict(after=left, before=right, change=change),
                pixel_control=pixel)


def _details(item, details, pool):
    if item['details'] != digest_bytes(details) or item['proposals'] != digest(pool):
        raise ValueError('Changed sealed placement evidence or proposal pool')
    return json.loads(gzip.decompress(details))


def observe(search, fold, field, parent, scale, *, report, review, archive, profiles,
            work, retrieval, raw_pool, details, pool):
    """Evaluator adapter for existing smoothing, retrieval and smooth-review records."""
    scale = str(scale)
    if (field not in _scope(search, parent, scale).get(fold, ()) or report['search'] != search
            or report['parent'] != parent or review['search'] != search or review['parent'] != parent
            or review['scale'] != scale):
        raise ValueError('Foreign smoothing field, search, parent or support')
    source = report['sources'][fold]
    item = review['fields'][fold][field]
    if ((item['search'], item['fold'], item['field'], item['parent'], item['scale']) !=
            (search, fold, field, parent, scale) or item['source'] != smooth_review.registered(digest(report))
            or source['job'] != f'inner/{search}/{fold}/{parent}/0' or work['job'] != source['job']
            or work['score_hash'] != source['score'] or digest(work) != retrieval['receipt_hash']
            or work['pool_hash'] != digest(raw_pool) or item['review'] != retrieval['receipt_hash']):
        raise ValueError('Unbound smoothing or review source')
    values = report['fields'][fold][field]
    raw, smoothed = _maps(archive, source, field, scale)
    maps = {'raw':_check_map(field, raw, values['raw']), scale:_check_map(field, smoothed, values[scale])}
    if maps[scale]['score'] != item['score'] or values['raw']['routes'] != values[scale]['routes']:
        raise ValueError('Smoothing score or route denominator changed')
    original = review_triggers.observe(search, fold, field, parent, values['raw'], dict(work, **retrieval),
                                       mask_hash=maps['raw']['mask'], pool=raw_pool)
    candidate = review_triggers.observe(search, fold, field, f'{parent}@{scale}', values[scale],
                                        _details(item, details, pool), score_hash=item['score'],
                                        mask_hash=maps[scale]['mask'], pool=pool)
    review_triggers._paired(original, candidate)
    if (item['before'] != original['results']['contrast']['summary']
            or item['after'] != candidate['results']['contrast']['summary']
            or item['orders'] != {m:v['summary'] for m,v in candidate['results'].items()}
            or item['changes'] != map_evidence.paired_review(candidate, original)):
        raise ValueError('Smoothing worklist changed')
    stats = {k:_profiles(field, profiles[k], values[k]) for k in ('raw', scale)}
    change = _pair(profiles[scale], profiles['raw'], values[scale], values['raw'], stats[scale], stats['raw'])
    return _seal(search=search, fold=fold, field=field, parent=parent, scale=scale, source=source,
                 pitch_nm=MARKED[field]['image']['axis_i_step_nm'], report=digest(report), review=digest(item),
                 metrics={k:values[k] for k in ('raw', scale)}, maps=maps, profiles=stats, comparison=change,
                 arms={'raw':original, scale:candidate}, implementation=sha256(__file__))


def _calibration(search, parent, scale, folds, native, report):
    if set(native) != {f'inner/{search}/{g}/{parent}/0' for g in folds} or set(report['sources']) != set(folds):
        raise ValueError('Incomplete or foreign parent fits')
    calibration = {}
    for g,ids in folds.items():
        key = f'inner/{search}/{g}/{parent}/0'
        source, fit = report['sources'][g], native[key]
        training, validation = capacity_control.split(search, g)
        thresholds = {report['fields'][g][f][scale]['threshold'] for f in ids}
        if (source['job'] != key or fit['fitted_state_hash'] != source['state'] or fit['method'] != parent
                or fit['fold'] != g or fit['seed_offset'] != 0 or fit['train_fields'] != training
                or fit['validation_fields'] != validation or set(fit['fields']) != set(validation)
                or len(thresholds) != 1 or parent == 'W+E' and set(fit['feature_cache_hashes']) != set(training+ids)):
            raise ValueError('Parent state, split or calibrated support differs')
        for f in ids:
            row = report['fields'][g][f]['raw']
            fixed_board.counts(fit['fields'][f])
            if row['threshold'] != fit['threshold'] or any(row[k] != v for k,v in fit['fields'][f].items()):
                raise ValueError('Raw calibration or counts changed')
        hashes = [fit[k] for k in ('receipt_digest', 'coordinate_digest', 'runtime_digest', 'fitted_state_hash')]
        if any(len(h) != 64 or set(h)-set('0123456789abcdef') for h in hashes):
            raise ValueError('Invalid fitted state or provenance')
        calibration[g] = dict(job=key, train=training, validation=validation, fit=fit['receipt_digest'],
                              state=source['state'], coordinates=fit['coordinate_digest'], runtime=fit['runtime_digest'],
                              raw=fit['threshold'], smoothed=thresholds.pop())
    if len({r['runtime'] for r in calibration.values()}) != 1:
        raise ValueError('Different fit runtimes')
    return calibration


def _compare(search, observations, arm, baseline, *, smoothing_loss=False):
    def reviews(name):
        return {f:r['arms'][name] for rows in observations.values() for f,r in rows.items()}
    review = review_triggers.diagnose(search, reviews(arm), reviews(baseline), smoothing=smoothing_loss)
    regions, fields = {}, {}
    for g,rows in observations.items():
        fields[g] = {}
        for f,row in rows.items():
            change = row['comparison'] if smoothing_loss else row['comparisons'][baseline]
            delta = change['delta']
            q = review['regions'][g]['fields'][f]['delta']
            if any(delta[k] != q[k] for k in review_triggers.SEGMENTATION):
                raise ValueError('Different review and segmentation effects')
            fields[g][f] = dict(delta, **q)
        regions[g] = map_evidence.aggregate(fields[g].values())
    def oriented(value, key):
        return -value if value is not None and key in ('Err','displacement_nm') else value
    signs = {k:map_evidence.classify_signs({g:oriented(r[k], k) for g,r in regions.items()})
             for k in map_evidence.ENDPOINTS}
    return dict(fields=fields, regions=regions, mean=map_evidence.aggregate(regions.values()),
                signs=signs, review=review)


def eligibility(search, parent, scale, *, report, review, native, observations):
    """Decide independently for one private parent and one physical smoothing support."""
    scale = str(scale)
    folds = _scope(search, parent, scale)
    if (report['search'] != search or report['parent'] != parent or set(report['scales']) != set(SCALES)
            or report['implementation'] != sha256(smoothing.__file__) or review['search'] != search
            or review['parent'] != parent or review['scale'] != scale):
        raise ValueError('Foreign smoothing report or support')
    for rows in (report['fields'], review['fields'], observations):
        _complete(folds, rows)
    calibration = _calibration(search, parent, scale, folds, native, report)
    source = digest(report)
    implementation = sha256(__file__)
    for g,rows in observations.items():
        for f,item in rows.items():
            _verify(item)
            if ((item['search'], item['fold'], item['field'], item['parent'], item['scale']) !=
                    (search, g, f, parent, scale) or item['report'] != source
                    or item['review'] != digest(review['fields'][g][f]) or item['implementation'] != implementation):
                raise ValueError('Mismatched field evidence')
    result = _compare(search, observations, scale, 'raw', smoothing_loss=True)
    geometry = {g:{k:r[k] for k in smoothing.ENDPOINTS} for g,r in result['regions'].items()}
    recorded = report['scales'][scale]
    shared = {f:r['comparison']['shared'] for rows in observations.values() for f,r in rows.items()}
    if (recorded['smoothing'] != dict(regions=geometry, mean=map_evidence.aggregate(geometry.values()),
                                      shared_sites=shared)
            or sorted(recorded['triggering_regions']) != sorted(smoothing.placement_trigger(geometry))):
        raise ValueError('Different common-site comparison')
    summary = smooth_review.summarize(review['fields'], geometry)
    actions = summary['actions']
    # This comparison asks which action the *change* in retrieval supports.
    # An independently retrieved strong interval can qualify the same field
    # for an additional investigation regardless of smoothing.
    relative = {'smoothing_loss','faint_gain_without_retrieval'}
    changes = {k:sorted(g for g,region in result['review']['regions'].items()
                        if any(x['action']==k and relative.intersection(x['reasons'])
                               for x in region['authorization']))
               for k in result['review']['actions']}
    if (summary != {k:v for k,v in review['summary'].items() if k != 'placement'}
            or 'placement' in review['summary'] and not actions['M']
            or any(actions[k] != groups for k,groups in changes.items())):
        raise ValueError('Different review decisions or unauthorized placement')
    regions, pending = {}, {}
    for g,item in summary['regions'].items():
        trace = result['review']['regions'][g]
        if trace['stages']['Q10'] != item['stages']:
            raise ValueError('Different first review loss')
        unavailable = [k for k in ('Err','Q10') if result['regions'][g][k] is None]
        if item['reach_gain'] and unavailable:
            pending[g] = unavailable
        regions[g] = dict(item, trigger=item['placement_loss'] or item['retrieval_loss'],
                          delta=result['regions'][g], fields=result['fields'][g],
                          stages_by_budget=trace['stages'], review_evidence=trace['authorization'],
                          missing={f:[k for k in ('R','F','Err','Q10') if v[k] is None]
                                   for f,v in result['fields'][g].items() if any(v[k] is None for k in ('R','F','Err','Q10'))})
    return _seal(search=search, parent=parent, scale=scale, folds=folds, calibration=calibration,
                 fields=observations, regions=regions, mean=result['mean'], signs=result['signs'],
                 review=result['review'], actions=actions, questions={k:v for k,v in actions.items() if v},
                 pending=pending,
                 source=source, review_source=digest(review['fields']), implementation=implementation,
                 new_fits=0, placement_eligible=bool(actions['M']), placement_ranking_eligible=False)


def _permission(decision):
    _verify(decision)
    s,p,h = (decision[k] for k in ('search', 'parent', 'scale'))
    if (decision['implementation'] != sha256(__file__) or decision['folds'] != _scope(s,p,h)
            or not decision['placement_eligible'] or not decision['actions']['M']):
        raise ValueError('No matching placement authorization')
    return s,p,h


def observe_placement(decision, fold, field, *, archive, image, truth, profiles, result, details, pool):
    """Verify one sealed smooth_review.measure_placement result inside the evaluator."""
    search,parent,scale = _permission(decision)
    if (field not in decision['folds'].get(fold, ()) or list(image.shape) != MANIFEST['shape_yx']
            or image.dtype != np.uint8 or digest_bytes(image.tobytes()) != MARKED[field]['image']['sha256_uint8_c_order']
            or truth.shape != image.shape or truth.dtype != bool or int(truth.sum()) != MARKED[field]['drawing']['painted_pixels']):
        raise ValueError('Foreign placement field or drawing')
    previous = decision['fields'][fold][field]
    pitch = previous['pitch_nm']
    raw, smoothed = _maps(archive, previous['source'], field, scale)
    stored = _details(result, details, pool)
    if proposals.propose(image, smoothed, pitch, placement=raw) != pool:
        raise ValueError('Wrong placement proposal rule')
    ref = evidence.reference(image, truth, pitch)
    baseline = previous['metrics'][scale]
    values,sites = smoothing.measure(smoothed, truth, ref, baseline['threshold'], placement=raw)
    smoothing.check_invariants(baseline, values)
    identity = _check_map(field, smoothed, values)
    if (identity != previous['maps'][scale] or values != result['metrics'] or sites != stored['sites']
            or any(values[k] != baseline[k] for k in ('threshold','routes','sites','intersection','predicted','painted'))
            or any(digest(profiles[k]) != v['source'] for k,v in previous['profiles'].items())
            or any(a['reached'] != b['reached'] or a['equal_cutoff'] != b['equal_cutoff']
                   for a,b in zip(sites, profiles[scale], strict=True))):
        raise ValueError('Placement changed search, mask or admitted sites')
    work = map_evidence.review_results(smoothed, pitch, review_lists.targets(image, truth, pitch), pool)
    if work != stored['work'] or work['results']['contrast']['summary'] != result['work']:
        raise ValueError('Placement changed the sealed review evidence')
    placed = review_triggers.observe(search, fold, field, f'{parent}@{scale}M', values, work, pool=pool,
                                     score_hash=identity['score'], mask_hash=identity['mask'])
    stats = _profiles(field, sites, values)
    comparisons = {}
    for name in (scale, 'raw'):
        review_triggers._paired(previous['arms'][name], placed)
        pair = _pair(sites, profiles[name], values, previous['metrics'][name], stats, previous['profiles'][name])
        if result['paired'][name] != pair['shared']:
            raise ValueError('Different placement control')
        comparisons[name] = pair
    return _seal(source=decision['receipt'], fold=fold, field=field, result=result, identity=identity,
                 profiles=stats, comparisons=comparisons, arms=dict(previous['arms'], M=placed))


def effect(decision, *, observations, published=None):
    """Separate the placement effect at fixed search from the entire change versus raw."""
    search,parent,scale = _permission(decision)
    _complete(decision['folds'], observations)
    results, controls = {}, {}
    for g,rows in observations.items():
        results[g], controls[g] = {}, {}
        for f,row in rows.items():
            _verify(row)
            old = decision['fields'][g][f]
            if ((row['source'], row['fold'], row['field']) != (decision['receipt'], g, f)
                    or row['identity'] != old['maps'][scale]
                    or any(row['arms'][k] != v for k,v in old['arms'].items())):
                raise ValueError('Mismatched placement observation')
            results[g][f] = row['result']
            controls[g][f] = {label:old['arms'][k]['results']['contrast']['summary']
                              for label,k in (('before','raw'), ('after',scale))}
    checked = smooth_review.placement_effects(results, controls, scale)
    if published is not None and published != dict(fields=results, comparisons=checked):
        raise ValueError('Changed published placement evidence')
    comparisons = {k:_compare(search, observations, 'M', k) for k in (scale,'raw')}
    for k,comparison in comparisons.items():
        for g,delta in comparison['regions'].items():
            if any(delta[m] != value for m,value in checked[k]['regions'][g].items()):
                raise ValueError('Changed placement effects')
    fixed = comparisons[scale]
    for rows in fixed['fields'].values():
        for delta in rows.values():
            if any(delta[k] not in (0, None) for k in ('dice','precision','recall','R','F','P','selection_bias')):
                raise ValueError('Search changed during placement')
    return _seal(source=decision['receipt'], search=search, parent=parent, scale=scale, fields=observations,
                 comparisons=comparisons, triggering={g:fixed['regions'][g] for g in decision['actions']['M']},
                 placement=fixed['signs']['Err'], retrieval=fixed['signs']['Q10'], new_fits=0,
                 ranking_eligible=False, mask_changed=False)
