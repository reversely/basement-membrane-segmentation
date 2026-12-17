"""Private T and V comparisons on immutable native predictions. No head is fitted here."""
from dataclasses import asdict
from pathlib import Path

from . import (encoder_triggers, losses, map_evidence, placement_triggers, proposals as positions, review,
               review_policy, review_triggers, study_assessment, study_build, study_native_plan,
               study_products, study_queue, study_review, study_roles as roles)
from .data import study_field
from .ledger import digest_bytes
from .research import digest
from .study_recipe import BASES, Procedure


BUDGETS = review_triggers.BUDGETS


def _inputs(search, diagnostics, native, reviews):
    study_native_plan._decision(search, diagnostics, native, study_build.identity(study_build.package()))
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds, reviews)
    arms = {m: {} for m in BASES}
    for g, fields in folds.items():
        for f in fields:
            values = reviews[g][f]
            if set(values) != set(BASES):
                raise ValueError('Incomplete original worklists')
            observed = study_review._observations(values)
            for m in BASES:
                item, source = observed[m], values[m]['source']
                roles.verify(item)
                measured = diagnostics['mechanisms']['fields'][g][f][m]
                if ((item['search'], item['fold'], item['field'], item['method']) != (search, g, f, m)
                        or item['receipt'] != diagnostics['sources']['fields'][g][f]['reviews'][m]
                        or item['score'] != measured['score_hash'] or item['mask'] != measured['mask_hash']
                        or source['threshold'] != measured['threshold'] or source['recover_tangents']
                        or source['placement'] != item['score'] or source['score'] != item['score']
                        or source['mask'] != item['mask'] or digest(values[m]['pool']) != item['source']['pool_hash']):
                    raise ValueError('Different worklist, prediction or private field')
                arms[m][f] = values[m]
    return arms


def _within_arm(search, candidate):
    """The narrowest benchmark has no predecessor. Inspect actual strong hits without a delta."""
    observed = study_review._observations(candidate)
    method = review_triggers._arm(search, observed)
    regions = {}
    for group, ids in encoder_triggers._scope(search).items():
        fields, authorized = {}, []
        for f in ids:
            item = observed[f]
            order = item['results']['contrast']
            review_triggers._check_order(order, item['targets'], 'contrast')
            strong = item['strong']
            matched = None if strong is None else [
                r['interval'] for r in order['matches'][:10] if r['interval'] in strong]
            missed = {key: t['orders']['contrast']['Q10'] for key, t in item['targets'].items()
                      if t['orders']['contrast']['Q10'] != 'retrieved'}
            fields[f] = dict(source=item['receipt'], matched_strong=matched, missed=missed)
            if matched:
                for key, stage in sorted(missed.items()):
                    target = item['targets'][key]
                    authorized.append(dict(field=f, target=key, stage=stage, action=review_policy.review_action(stage),
                                           reasons=['strong_retrieved_faint_missed'], selected=target['selected'],
                                           generated=target['generated'],
                                           first_nearby=target['orders']['contrast']['first_nearby']))
        regions[group] = dict(fields=fields, authorization=authorized)
    return dict(search=search, candidate=method, regions=regions)


def _findings(search, candidate, comparators, *, smoothing=False, registered=None):
    """Retain separate target proofs even when they permit the same operation."""
    decisions = {name: study_review.diagnose(search, candidate, arm, smoothing=smoothing)
                 for name, arm in comparators.items()}
    if registered is not None:
        if decisions != {registered['comparator']: registered}:
            raise ValueError('Different registered smoothing review or target identities')
        decisions = {registered['comparator']: registered}
    if not comparators:
        decisions['within_arm'] = _within_arm(search, candidate)
    proofs = {k: {} for k in ('T', 'V', 'search')}
    for other, result in decisions.items():
        for g, region in result['regions'].items():
            for trace in region['authorization']:
                owner = review_policy.review_action(trace['stage'])
                if (owner != trace['action'] or owner == 'T' and (not trace['selected'] or trace['generated'])
                        or owner == 'V' and not trace['generated']):
                    raise ValueError('Review stage disagrees with proposal availability')
                for reason in trace['reasons']:
                    comparison = ('strong and faint intervals' if reason == 'strong_retrieved_faint_missed'
                                  else result['candidate']+' vs '+other)
                    key = (trace['field'], trace['target'], reason, comparison)
                    proofs[owner][key] = dict(region=g, comparison=comparison, reason=reason,
                                              **{k: v for k, v in trace.items() if k != 'reasons'})
    return decisions, {k: [v[i] for i in sorted(v)] for k, v in proofs.items()}


def _smooth_arm(search, method, native, decision, work):
    roles.verify(decision)
    parent, scale = decision['parent'], decision['scale']
    folds = placement_triggers._scope(search, parent, scale)
    if (decision['search'] != search or decision['folds'] != folds or method != f'{parent}@{scale}'
            or decision['implementation'] != placement_triggers.sha256(placement_triggers.__file__)):
        raise ValueError('Foreign smoothing method or search')
    arm = {}
    for g, ids in folds.items():
        key = study_queue.identity(roles.Split(search, g), parent)
        calibration = decision['calibration'][g]
        if calibration['fit'] != native[key]['receipt_digest']:
            raise ValueError('Changed smoothing parent')
        for f in ids:
            result = arm[f] = work[g][f][method]
            source = result['source']
            measured = decision['fields'][g][f]['maps'][str(scale)]
            if (source['recover_tangents'] or source['score'] != source['placement']
                    or source['threshold'] != calibration['smoothed']
                    or any(source[k] != measured[k] for k in ('score', 'mask', 'threshold'))):
                raise ValueError('Different smoothed score, mask or threshold')
    return arm


def _smoothed(search, diagnostics, native, smoothing):
    roles.verify(smoothing)
    names = set(smoothing['decisions'])
    if (smoothing['search'] != search or smoothing['native'] != digest(native)
            or smoothing['diagnostics'] != diagnostics['receipt'] or not names
            or names != set(smoothing['receipts']) or names != set(smoothing['review_actions'])):
        raise ValueError('Unbound smoothing comparison')
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds, smoothing['reviews'])
    if any(set(work) != names for rows in smoothing['reviews'].values() for work in rows.values()):
        raise ValueError('Incomplete smoothing worklists')
    arms = {}
    for m in sorted(names):
        decision = smoothing['decisions'][m]
        if (set(smoothing['receipts'][m]) != set(folds)
                or any(smoothing['review_actions'][m][k] != v for k, v in decision['review']['actions'].items())):
            raise ValueError('Different registered smoothing actions or products')
        arms[m] = _smooth_arm(search, m, native, decision, smoothing['reviews'])
    return arms


def _fold_receipts(arm, mode, folds):
    return {g: digest({f: dict(review=arm[f]['receipt'], mode=mode,
                               ranking=digest(arm[f]['pool']['worklists'][mode])) for f in fields})
            for g, fields in folds.items()}


def _comparison(search, method, original, action, traces, native, probes, traced=None, smoothing=None):
    folds = encoder_triggers._scope(search)
    parent = method if traced is None else method+'+T'
    arm = parent+'+'+action
    controls = {method: _fold_receipts(original, 'contrast', folds)}
    pairs = [[arm, parent]]
    prior, singles = {}, {}
    if traced is not None:
        prior[traced['id']] = traced['receipt']
        added = _changed(traced)
        controls[parent] = _fold_receipts(added, 'contrast', folds)
        controls[method+'+V'] = _fold_receipts(original, 'diverse', folds)
        singles = dict(T=parent, V=method+'+V')
        pairs.extend([[arm, method+'+V'], [parent, method], [method+'+V', method]])
    phase = 'inner' if smoothing is None else 'adaptive'
    jobs = {g: study_queue.identity(roles.Split(search, g, phase), method) for g in folds}
    if smoothing is None:
        scores = {g: native[key]['receipt_digest'] for g, key in jobs.items()}
        recipe = Procedure(method)
    else:
        scores = smoothing['receipts'][method]
        decision = smoothing['decisions'][method]
        recipe = Procedure(decision['parent'], smooth_nm=int(decision['scale']))
    work = {f: v['receipt'] for f, v in original.items()}
    sources = dict(scores=digest(scores), controls=digest(controls), reviews=digest(work),
                   implementation=digest(study_review._implementation()))
    if smoothing is not None:
        sources['smoothing'] = decision['receipt']
    if prior:
        sources['tracing'] = traced['receipt']
    stage = min((p['stage'] for p in traces), key=review_policy.STAGES.index)
    grouped = {}
    for p in traces:
        grouped.setdefault((p['comparison'], p['reason'], p['stage']), set()).add(p['region'])
    support = [dict(parent=parent, family=action, comparison=pair, cause=reason+'_'+loss, regions=sorted(ids))
               for (pair, reason, loss), ids in sorted(grouped.items())]
    trigger = digest(dict(search=search, method=method, arm=arm, sources=sources, traces=traces))
    identifier = 'worklist-'+search+'-'+action+'-'+trigger
    operation = digest(dict(method=method, parent=parent, action=action, evaluator=sources['implementation']))
    specs = {m: dict(kind='reuse', receipts=values) for m, values in controls.items()}
    specs[arm] = dict(kind='map', operation=operation, units={g: len(ids) for g, ids in folds.items()})
    predictions = (dict(tangent='Tensor recovery increases Q10 on the unchanged search map',
                        alternative='Extra eligible positions do not increase Q10') if action == 'T' else
                   dict(redundancy='One first-pass position per predicted chain increases Q10',
                        budget='Only Q20 improves', alternative='Neither Q10 nor Q20 improves'))
    brief = dict(id=identifier, search=search, family=action, parent=parent, first_stage=stage,
                 reference=digest(controls[parent]), inputs=sources, evidence=trigger, primary='whole_field_dice',
                 mechanism_check='Faint intervals retrieved in ten slots with segmentation fixed',
                 predictions=predictions, compatible=sorted(predictions), support=support, splits=sorted(folds),
                 changes=list(singles) if singles else [action], singles=singles, mandatory=False,
                 arms=specs, comparisons=pairs, prerequisites={'tracing_effect': 'passed'} if prior else {},
                 probes={operation: probes[operation]} if operation in probes else {})
    plan = roles.seal(dict(id=identifier, search=search, family=action, stage=stage, trigger=trigger,
                           map_method=method, phase=phase, procedure=recipe.record(), parent=parent,
                           arm=arm, arms=[arm], controls=list(controls),
                           singles=singles, prior=prior, comparisons=pairs, control_receipts=controls,
                           control_jobs={method: jobs}, scores=scores, reviews=work, traces=traces,
                           operations={arm: operation}, folds=sorted(folds), fields=folds, fits=0,
                           implementation=sources['implementation'], ranking_eligible=False, brief=digest(brief)))
    return brief, plan


def _changed(result):
    return {f: row['changed'] for group in result['rows'].values() for f, row in group.items()}


def proposals(search, diagnostics, *, native, reviews, probes=None, completed=None, smoothing=None):
    """Rebuild private authorization from the original worklists and completed comparisons."""
    arms = _inputs(search, diagnostics, native, reviews)
    if smoothing is not None:
        arms.update(_smoothed(search, diagnostics, native, smoothing))
    completed = {} if completed is None else completed
    briefs, plans, excluded, decisions, applied = [], {}, [], {}, {}

    def collect(method, action, traces, traced=None):
        brief, plan = _comparison(search, method, arms[method], action, traces, native, probes or {}, traced,
                                  None if method in BASES else smoothing)
        identifier = plan['id']
        if identifier in completed:
            record = completed[identifier]
            roles.verify(record)
            checked = assessment(plan, record['rows'], completed=completed)
            if checked['receipt'] != record['receipt']:
                raise ValueError('Worklist effects differ from the matched field records')
            applied[identifier] = dict(receipt=record['receipt'], arm=plan['arm'],
                                       verdict=record['effect']['verdict'], mean=record['effect']['mean'])
            return checked
        plans[identifier] = plan
        briefs.append(brief)

    for m in arms:
        if m in BASES:
            others = {b: arms[b] for a, b in losses.pairs() if a == m and b in BASES}
            registered = None
        else:
            parent = smoothing['decisions'][m]['parent']
            others = {parent: arms[parent]}
            registered = smoothing['decisions'][m]['review']
        decisions[m], findings = _findings(search, arms[m], others, smoothing=m not in BASES,
                                            registered=registered)
        if findings['search']:
            excluded.append(dict(method=m, reason='search_loss', traces=findings['search']))
        for action in ('T', 'V'):
            if not findings[action]:
                excluded.append(dict(method=m, family=action, reason='no_eligible_target'))
                continue
            result = collect(m, action, findings[action])
            if result is None or action != 'T':
                continue
            if result['effect']['verdict'] != 'improved':
                excluded.append(dict(method=m, family='T+V', reason='tracing_did_not_improve_Q10',
                                     source=result['receipt']))
                continue
            decisions[m+'+T'], remaining = _findings(search, _changed(result), others, smoothing=m not in BASES)
            if remaining['V']:
                collect(m, 'V', remaining['V'], result)
            else:
                excluded.append(dict(method=m, family='T+V', reason='no_remaining_ranking_loss',
                                     source=result['receipt']))
    if set(completed) != set(applied):
        raise ValueError('Unbound worklist result or missing single-change evidence')
    return roles.seal(dict(search=search, diagnostics=diagnostics['receipt'], decisions=decisions,
                           smoothing=smoothing['receipt'] if smoothing is not None else None,
                           briefs=briefs, plans=plans, excluded=excluded, completed=applied,
                           tasks={}, pending=[], ranking_eligible=False))


def _prior(plan, completed):
    if not plan['prior']:
        return None
    key, = plan['prior']
    if not completed or key not in completed:
        raise ValueError('Missing matched tracing control')
    result = completed[key]
    roles.verify(result)
    if (result['receipt'] != plan['prior'][key] or result['arm'] != plan['parent']
            or result['effect']['action'] != 'T' or result['effect']['verdict'] != 'improved'):
        raise ValueError('Unmatched or contradicted tracing control')
    return result


def _scope(plan):
    roles.verify(plan)
    if (plan['fields'] != encoder_triggers._scope(plan['search']) or plan['ranking_eligible']
            or plan['implementation'] != digest(study_review._implementation())
            or review_policy.review_action(plan['stage']) != plan['family']):
        raise ValueError('Changed review operator, stage or private search')


def field_request(plan, fold, field, *, products, reviews, completed=None):
    """Scope the trusted field evaluator to one scored product and its required review controls."""
    _scope(plan)
    if field not in plan['fields'].get(fold, ()):
        raise ValueError('Foreign review field')
    method = plan['map_method']
    product, original = products[method], reviews[method]
    compact = study_products.compact(product)
    split = roles.Split(plan['search'], fold, plan['phase'])
    if (compact['receipt_digest'] != plan['scores'][fold] or compact['method'] != method
            or product['fitted']['split'] != asdict(split) or product['fitted']['procedure'] != plan['procedure']
            or original['receipt'] != plan['reviews'][field]):
        raise ValueError('Different map or worklist than the registered comparison')
    previous = _prior(plan, completed)
    traced = previous['rows'][fold][field]['changed'] if previous else None
    return roles.seal(dict(plan=plan, fold=fold, field=field, original=original, traced=traced, product=product))


def _orders(rows):
    return {m: digest(record['pool']['worklists']['diverse']) for m, record in rows.items()}


def _run(plan, fold, field, original, traced, *, image, truth, pitch, score):
    """Recheck diverse suppression before consulting targets, or generate the T pool independently."""
    _scope(plan)
    roles.verify(original)
    source = original['source']
    if (field not in plan['fields'].get(fold, ()) or original['receipt'] != plan['reviews'][field]
            or source['score'] != study_review._score(score) or source['image'] != digest_bytes(image.tobytes())
            or source['pitch'] != pitch or source['mask'] != digest_bytes((score >= source['threshold']).tobytes())
            or bool(traced) != bool(plan['prior'])):
        raise ValueError('Changed field, score, threshold or matched controls')
    changed, orders = None, {}
    if plan['family'] == 'T':
        changed = study_review.observe(plan['search'], fold, field, plan['arm'], image=image, truth=truth,
                                       pitch=pitch, score=score, threshold=source['threshold'],
                                       metrics=original['observation']['metrics'], recover_tangents=True,
                                       strong_ids=original['observation']['strong'])
        if [p for p in changed['pool']['pool'] if 'orientation' not in p] != original['pool']['pool']:
            raise ValueError('Tensor recovery changed the original proposals')
    else:
        controls = {plan['map_method']: original}
        if traced is not None:
            roles.verify(traced)
            controls[plan['parent']] = traced
        ranked = {m: positions.suppress(v['pool']['pool'], 'diverse', pitch) for m, v in controls.items()}
        orders = {m: digest(v) for m, v in ranked.items()}
        if orders != _orders(controls):
            raise ValueError('Chain-diverse ranking changed the sealed worklist')
        drawing = truth()
        if digest_bytes(drawing.tobytes()) != source['truth']:
            raise ValueError('Different review reference')
        intervals, _, _, smooth = review.targets(image, drawing, pitch)
        for m, worklist in ranked.items():
            if review.assign(worklist, intervals, pitch, smooth) != controls[m]['work']['results']['diverse']:
                raise ValueError('Different retrieval assignments for the same ranking')
    return roles.seal(dict(search=plan['search'], trigger=plan['trigger'], fold=fold, field=field,
                           original=original, changed=changed, orders=orders, score_receipt=plan['scores'][fold]))


def observe(config, storage, request):
    roles.verify(request)
    plan, fold, field = request['plan'], request['fold'], request['field']
    _scope(plan)
    product = request['product']
    if (field not in plan['fields'].get(fold, ())
            or study_products.compact(product)['receipt_digest'] != plan['scores'][fold]):
        raise ValueError('Foreign map product or field')
    if plan['phase'] == 'adaptive':
        from . import study_placement_plan
        score, mask = study_placement_plan.load(config, storage, product, field)
    else:
        score, mask = study_assessment._load(config, storage, product, field)
    if mask != request['original']['source']['mask']:
        raise ValueError('Review changed the original mask')
    image, pitch = roles._clean(config, field, 'original')
    return _run(plan, fold, field, request['original'], request['traced'], image=image, score=score,
                pitch=pitch, truth=lambda: study_field(field, Path(config['data_root']))[1])


def _arm_summary(records, mode, folds):
    fields = {}
    for f, record in records.items():
        worklist = record['pool']['worklists'][mode]
        fields[f] = {q: dict(summary, chains=len({r['chain'] for r in worklist[:int(q[1:])]}))
                     for q, summary in record['summary'][mode].items()}
    rates = {f: {q: row[q]['value'] for q in BUDGETS} for f, row in fields.items()}
    regions = {g: map_evidence.aggregate(rates[f] for f in ids) for g, ids in folds.items()}
    return dict(mode=mode, fields=fields, regions=regions, mean=map_evidence.aggregate(regions.values()))


def _changes(effect, folds):
    def counts(ids):
        result = {}
        for q in BUDGETS:
            pairs = [effect['fields'][f]['changes'][q] for f in ids]
            row = result[q] = {k: sum(len(v[k]) for v in pairs) for k in ('gained', 'lost', 'kept')}
            row['net'] = row['gained'] - row['lost']
        return result
    return dict(fields={f: counts([f]) for f in effect['fields']},
                regions={g: counts(ids) for g, ids in folds.items()}, total=counts(effect['fields']))


def assessment(plan, rows, *, completed=None):
    """Release one complete matched comparison and the field-first interaction when eligible."""
    _scope(plan)
    folds = plan['fields']
    encoder_triggers._complete(folds, rows)
    previous = _prior(plan, completed)
    method, family = plan['map_method'], plan['family']
    original, changed = {}, {}
    for g, ids in folds.items():
        for f in ids:
            row = rows[g][f]
            roles.verify(row)
            original[f] = row['original']
            if ((row['search'], row['fold'], row['field']) != (plan['search'], g, f)
                    or row['trigger'] != plan['trigger'] or row['score_receipt'] != plan['scores'][g]
                    or original[f]['receipt'] != plan['reviews'][f]
                    or (row['changed'] is not None) != (family == 'T')):
                raise ValueError('Unmatched worklist comparison or numeric parent')
            if family == 'T':
                changed[f] = row['changed']
                if changed[f]['observation']['method'] != plan['arm']:
                    raise ValueError('Wrong tracing implementation')
            else:
                checked = {method: original[f]}
                if previous:
                    checked[plan['parent']] = previous['rows'][g][f]['changed']
                if row['orders'] != _orders(checked):
                    raise ValueError('Missing or changed ranking control')
    before = _changed(previous) if previous else original
    after = changed if family == 'T' else before
    controls = dict(combined=True, single_before=original, single_after=original) if previous else {}
    effect = study_review.assess(plan['search'], before, after, family, **controls)
    arms = {method: _arm_summary(original, 'contrast', folds)}
    if previous:
        arms[plan['parent']] = _arm_summary(before, 'contrast', folds)
        arms[plan['singles']['V']] = _arm_summary(original, 'diverse', folds)
    arms[plan['arm']] = _arm_summary(after, 'contrast' if family == 'T' else 'diverse', folds)
    return roles.seal(dict(id=plan['id'], search=plan['search'], trigger=plan['trigger'],
                           arm=plan['arm'], parent=plan['parent'], rows=rows, arms=arms, effect=effect,
                           changes=_changes(effect, folds), ranking_eligible=False, fits=0,
                           single_changes=_changes(effect['single'], folds) if previous else None))
