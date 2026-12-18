"""Phase 5 review decisions over one private, complete, evaluator-owned search."""
from math import isfinite

from . import map_evidence, proposals, review_policy
from .data import GROUPS, MARKED
from .trial_control import digest


BUDGETS = ('Q5', 'Q10', 'Q20')
MODES = ('contrast', 'score', 'diverse')
SEGMENTATION = ('dice', 'precision', 'recall', 'R', 'F')


def strong_intervals(intervals):
    """Use the upper quarter in the evaluator's stable contrast order, as in tangents."""
    ids = [x['id'] for x in sorted(intervals, key=lambda x: (x['contrast'], x['id']))]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate reference interval')
    return ids[len(ids)-len(ids)//4:]


def _check_order(result, targets, mode):
    """Reconstruct every prefix and every first-loss stage from the sealed assignments."""
    matches = result['matches']
    if len(matches) > 20:
        raise ValueError('Oversized review list')
    ranks, nearest = {}, {}
    for rank, item in enumerate(matches, 1):
        key = item['interval']
        for other in item['competing']:
            nearest.setdefault(other, rank)
        expected = next((k for k in item['competing'] if k not in ranks), None)
        if item['low'] != (key in targets) or key != expected:
            raise ValueError('Invalid or repeated interval assignment')
        if key is not None:
            ranks[key] = rank
    for budget in BUDGETS:
        slots = int(budget[1:])
        hits = sum(1 for k in targets if ranks.get(k, slots+1) <= slots)
        returned = min(slots, len(matches))
        assigned = sum(v <= slots for v in ranks.values())
        expected = dict(hits=hits, targets=len(targets), value=hits/len(targets) if targets else None,
                        returned=returned, empty=slots-returned, unmatched=returned-assigned,
                        covered_reference_nm=1000*assigned)
        if result['summary'][budget] != expected:
            raise ValueError('Retrieval denominator or assignments changed')
        for key, target in targets.items():
            t = target['orders'][mode]
            rank = t['first_nearby']
            hit = ranks.get(key)
            visible = rank if rank is not None and rank <= len(matches) else None
            if (t['matched'] != hit or visible != nearest.get(key)
                    or rank is not None and (rank < 1 or not target['generated'])
                    or hit is not None and (rank is None or hit < rank)):
                raise ValueError('Changed proposal survival or match')
            if hit is not None and hit <= slots:
                stage = 'retrieved'
            elif rank is not None:
                stage = 'assignment' if rank <= slots else 'budget'
            else:
                stage = 'suppression' if target['generated'] else 'tracing' if target['selected'] else 'search'
            if t[budget] != stage:
                raise ValueError('First loss stage disagrees with retrieval evidence')


def _pool_receipt(pool, work, field):
    if pool is None:
        return None
    rows = pool['pool']
    if len(rows) != work['pool_size']:
        raise ValueError('Changed proposal pool size')
    original, added, seen = [], [], set()
    for p in rows:
        identity = (p['chain'], p['position'])
        if identity in seen:
            raise ValueError('Duplicate proposal')
        seen.add(identity)
        if 'orientation' not in p:
            original.append(p)
        elif p['orientation'] == 'image_tensor':
            added.append(list(identity))
        else:
            raise ValueError('Unsupported tracing intervention')
    for mode in MODES:
        ranking = proposals.suppress(rows, mode, MARKED[field]['image']['axis_i_step_nm'])
        result = work['results'][mode]
        if (ranking != pool['worklists'][mode] or len(result['matches']) != len(ranking)
                or 'proposals' in result and ranking != result['proposals']):
            raise ValueError('Changed ordering, suppression or sealed list')
    return dict(all=digest(rows), original=digest(original), added=added)


def observe(search, fold, field, method, metrics, work, *, strong_ids=None, score_hash=None,
            mask_hash=None, pool=None):
    """Bind an evaluator review_results record to one field, never receiving a drawing."""
    if (search not in GROUPS or fold == search or field not in MARKED or MARKED[field]['group'] != fold
            or work.get('field', field) != field or not method):
        raise ValueError('Foreign field or search')
    if 'job' in work:
        phase, s, g, m, _ = work['job'].split('/')
        if phase not in ('inner', 'adaptive') or (s, g, m) != (search, fold, method):
            raise ValueError('Foreign review job')
    targets = work['targets']
    count = work['eligible']//4
    strong = None if strong_ids is None else sorted(strong_ids)
    if (len(targets) != count or strong is not None and
            (len(strong) != count or len(set(strong)) != count or set(strong).intersection(targets))):
        raise ValueError('Invalid target strata')
    results = {}
    for mode in MODES:
        result = work['results'][mode]
        _check_order(result, targets, mode)
        results[mode] = {k:result[k] for k in ('matches', 'summary')}
    scores = {k:metrics[k] for k in SEGMENTATION}
    if any(x is not None and (not isfinite(x) or not 0 <= x <= 1) for x in scores.values()):
        raise ValueError('Invalid measurement')
    hashes = {h for h in (score_hash, metrics.get('score_hash'), work.get('score_hash')) if h is not None}
    if len(hashes) > 1:
        raise ValueError('Different score maps')
    for h in (*hashes, mask_hash):
        if h is not None and (len(h) != 64 or any(c not in '0123456789abcdef' for c in h)):
            raise ValueError('Expected SHA-256 prediction identity')
    row = dict(search=search, fold=fold, field=field, method=method, metrics=scores,
               targets=targets, results=results, strong=strong, eligible=work['eligible'],
               boundary_tie=work['boundary_tie'], score=next(iter(hashes), None), mask=mask_hash,
               source={k:work[k] for k in ('job','receipt_hash','pool_hash') if k in work},
               pool=_pool_receipt(pool, work, field))
    return dict(row, receipt=digest(row))


def _arm(search, arm):
    expected = {f for f,v in MARKED.items() if v['group'] != search}
    if search not in GROUPS or set(arm) != expected or len({v['method'] for v in arm.values()}) != 1:
        raise ValueError('Incomplete or mixed development arm')
    for f,v in arm.items():
        if (v['field'] != f or v['fold'] != MARKED[f]['group'] or v['search'] != search
                or v['receipt'] != digest({k:x for k,x in v.items() if k != 'receipt'})):
            raise ValueError('Unbound field or search')
    return next(iter(arm.values()))['method']


def _groups(search):
    for g in sorted(set(GROUPS)-{search}):
        yield g, sorted(f for f,v in MARKED.items() if v['group'] == g)


def _paired(old, new):
    if (set(old['targets']) != set(new['targets']) or old['eligible'] != new['eligible']
            or old['boundary_tie'] != new['boundary_tie'] or old['strong'] != new['strong']):
        raise ValueError('Reference strata changed across arms')


def _delta(after, before):
    return {k:map_evidence.difference(after[k]['value'], before[k]['value']) for k in BUDGETS}


def _field(old, new):
    _paired(old, new)
    work = new['results']
    current = work['contrast']['summary']
    previous = old['results']['contrast']['summary']
    change = map_evidence.paired_review(new, old)
    primary = work['contrast']['matches'][:10]
    strong = new['strong']
    hits = None if strong is None else [r['interval'] for r in primary if r['interval'] in strong]
    missed = {k:r['orders']['contrast']['Q10'] for k,r in sorted(new['targets'].items())
              if r['orders']['contrast']['Q10'] != 'retrieved'}
    failures = {k:[i+1 for i,r in enumerate(primary) if k in r['competing']] for k in missed}
    delta = {k:map_evidence.difference(new['metrics'][k], old['metrics'][k]) for k in SEGMENTATION}
    return dict(before=old['receipt'], after=new['receipt'], changes=change, delta=dict(delta, **_delta(current, previous)),
                eligible=new['eligible'], low_targets=len(new['targets']), strong_ids=strong,
                matched_strong=hits, missed=missed, competing={k:v for k,v in failures.items() if v},
                ordering=_delta(current, work['score']['summary']), boundary_tie=new['boundary_tie'],
                baseline=previous, orders={m:work[m]['summary'] for m in ('contrast','score')})


def diagnose(search, candidate, comparator, *, smoothing=False):
    """Compare all four validation regions. Map-only questions can be localized."""
    methods = [_arm(search, a) for a in (candidate, comparator)]
    regions, actions = {}, {k:[] for k in ('T', 'V', 'search')}
    for g,fields in _groups(search):
        records = {f:_field(comparator[f], candidate[f]) for f in fields}
        delta = map_evidence.aggregate(r['delta'] for r in records.values())
        orders = map_evidence.aggregate(r['ordering'] for r in records.values())
        stages = {q:review_policy.first_stage([x['changes'] for x in records.values()], q) for q in BUDGETS}
        gain = any(delta[k] is not None and delta[k] > 0 for k in ('F','R'))
        q = delta['Q10']
        plateau = None if q is None or delta['F'] is None else delta['F'] > 0 and q <= 0
        smooth_loss = None
        if smoothing and q is not None and (gain or None not in (delta['F'], delta['R'])):
            smooth_loss = gain and q < 0
        first = stages['Q10']['first']
        evidence = []
        for f,r in records.items():
            for interval,stage in r['missed'].items():
                # Relative losses have one earliest net stage. The independent
                # strong-stretch trigger uses the actual failure of each target.
                reasons = []
                if stage == first and interval in r['changes']['Q10']['lost']:
                    if plateau:
                        reasons.append('faint_gain_without_retrieval')
                    if smooth_loss:
                        reasons.append('smoothing_loss')
                if r['matched_strong']:
                    reasons.append('strong_retrieved_faint_missed')
                if reasons:
                    owner = review_policy.review_action(stage)
                    trace = candidate[f]['targets'][interval]
                    evidence.append(dict(field=f, target=interval, stage=stage, action=owner, reasons=reasons,
                                         selected=trace['selected'], generated=trace['generated'],
                                         first_nearby=trace['orders']['contrast']['first_nearby']))
        evidence.sort(key=lambda x:(review_policy.STAGES.index(x['stage']), x['field'], x['target']))
        for owner in actions:
            if any(x['action'] == owner for x in evidence):
                actions[owner].append(g)
        regions[g] = dict(fields=records, delta=delta, contrast_minus_score=orders, stages=stages,
                          unavailable_targets=[f for f in fields if not records[f]['low_targets']],
                          missing_strong_ids=[f for f in fields if records[f]['strong_ids'] is None],
                          faint_gain_without_retrieval=plateau, smoothing_loss=smooth_loss,
                          authorization=evidence)
    return dict(search=search, candidate=methods[0], comparator=methods[1], smoothing=smoothing,
                regions=regions, actions=actions,
                mean=map_evidence.aggregate(x['delta'] for x in regions.values()))


def _effect_field(old, new, action):
    _paired(old, new)
    if (any(not old[k] or old[k] != new[k] for k in ('score', 'mask', 'metrics'))
            or old['pool'] is None or new['pool'] is None):
        raise ValueError('Review requires identical score, mask and segmentation and both sealed pools')
    if action == 'T':
        if old['pool']['added'] or new['pool']['original'] != old['pool']['all']:
            raise ValueError('Tracing may only add tensor-supported proposals')
        mode = 'contrast'
    elif action == 'V':
        if old['pool'] != new['pool'] or old['results']['contrast'] != new['results']['contrast']:
            raise ValueError('Ranking changed the proposal pool or original assignment')
        mode = 'diverse'
    else:
        raise ValueError('Review action must be T or V')
    before = old['results']['contrast']['summary']
    after = new['results'][mode]['summary']
    changes = {}
    for k in BUDGETS:
        def hits(row, order):
            return {i for i,r in row['targets'].items() if r['orders'][order][k] == 'retrieved'}
        first, last = hits(old, 'contrast'), hits(new, mode)
        changes[k] = dict(gained=sorted(last-first), lost=sorted(first-last), kept=sorted(first & last))
    return dict(parent_receipt=old['receipt'], receipt=new['receipt'], score=old['score'], mask=old['mask'],
                segmentation=old['metrics'], original_pool=old['pool']['all'], new_pool=new['pool']['all'],
                additions=new['pool']['added'] if action == 'T' else [], changes=changes,
                before=before, after=after, delta=_delta(after, before))


def _effect(search, before, after, action):
    parent, method = [_arm(search, a) for a in (before, after)]
    rows = {f:_effect_field(before[f], after[f], action) for f in sorted(before)}
    regions = {g:map_evidence.aggregate(rows[f]['delta'] for f in fields) for g,fields in _groups(search)}
    average = map_evidence.aggregate(regions.values())
    signs = {k:map_evidence.classify_signs({g:r[k] for g,r in regions.items()}) for k in BUDGETS}
    if average['Q10'] is None:
        verdict = 'unavailable'
    elif average['Q10'] > 0:
        verdict = 'improved'
    elif action == 'V' and average['Q20'] is not None and average['Q20'] > 0:
        verdict = 'budget-dependent'
    else:
        verdict = 'ineffective'
    return dict(parent=parent, method=method, fields=rows, regions=regions, mean=average, signs=signs,
                verdict=verdict)


def effect(search, before, after, action, *, combined=False, single_before=None, single_after=None):
    """Measure T with fixed ranking or V with a fixed pool. Never promote a mask.

    For a second change compare its gain on the accepted parent with its
    gain on the benchmark. Interactions are paired by field before pooling.
    """
    result = dict(search=search, action=action, ranking_eligible=False,
                  **_effect(search, before, after, action))
    if combined or single_before is not None or single_after is not None:
        if single_before is None or single_after is None:
            raise ValueError('Combined review requires the matched single-change control')
        single = _effect(search, single_before, single_after, action)
        if single['parent'] == result['parent']:
            raise ValueError('The single-change comparator must use the benchmark parent')
        fields = {}
        for f,row in result['fields'].items():
            _paired(before[f], single_before[f])
            control = single['fields'][f]
            fields[f] = {k:map_evidence.difference(row['delta'][k], control['delta'][k]) for k in BUDGETS}
        regions = {g:map_evidence.aggregate(fields[f] for f in ids) for g,ids in _groups(search)}
        signs = {k:map_evidence.classify_signs({g:r[k] for g,r in regions.items()}) for k in BUDGETS}
        result.update(single=single, interaction=dict(fields=fields, regions=regions, signs=signs,
                                                     mean=map_evidence.aggregate(regions.values())))
    return result
