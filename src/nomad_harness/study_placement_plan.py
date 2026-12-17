"""Private, paired smoothing controls and conditional placement on the unchanged search map."""
from dataclasses import asdict
from pathlib import Path

import numpy as np

from . import (comparisons, encoder, encoder_triggers, evidence, finalist, map_evidence, placement_triggers,
               review_triggers, smooth_review, smoothing, study_assessment, study_build, study_native_plan,
               study_products, study_queue, study_review, study_roles as roles)
from .data import MANIFEST, MARKED, study_field
from .ledger import digest_bytes
from .research import digest
from .study_recipe import Procedure


PARENTS = ('W', 'W+E')
ARMS = {f'{m}@{nm}': Procedure(m, smooth_nm=nm) for m in PARENTS for nm in smoothing.SCALES}


def _measure(search, fold, field, *, image, truth, pitch, scores, thresholds, reviews=None):
    """Measure all supports on exactly the same reference, retaining complete strong interval IDs."""
    labels = {*PARENTS, *ARMS}
    if (field not in encoder_triggers._scope(search).get(fold, ()) or set(scores) != labels
            or set(thresholds) != labels or pitch != MARKED[field]['image']['axis_i_step_nm']):
        raise ValueError('Incomplete or foreign smoothing inputs')
    for name, recipe in ARMS.items():
        expected = smoothing.smooth(scores[recipe.method], pitch, recipe.smooth_nm)
        if scores[name].tobytes() != expected.tobytes():
            raise ValueError('Changed smoothing support or native score')
    ref = evidence.reference(image, truth, pitch)
    measured, sites, maps, work = {}, {}, {}, {}
    for name in (*PARENTS, *ARMS):
        score, threshold = scores[name], thresholds[name]
        measured[name], sites[name] = smoothing.measure(score, truth, ref, threshold)
        maps[name] = placement_triggers._check_map(field, score, measured[name])
        if name in PARENTS and reviews is not None:
            item = reviews[name]
            observed = study_review._observations({field: item})[field]
            source = item['source']
            if (observed['method'] != name or observed['score'] != maps[name]['score']
                    or observed['mask'] != maps[name]['mask'] or source['threshold'] != threshold
                    or source['placement'] != observed['score'] or source['recover_tangents']
                    or source['image'] != MARKED[field]['image']['sha256_uint8_c_order']
                    or source['truth'] != digest_bytes(truth.tobytes())):
                raise ValueError('Original review does not match the native score')
            work[name] = item
        else:
            work[name] = study_review.observe(search, fold, field, name, image=image, truth=lambda: truth,
                                              pitch=pitch, score=score, threshold=threshold, metrics=measured[name])
    return roles.seal(dict(search=search, fold=fold, field=field, pitch_nm=pitch, metrics=measured,
                           profiles=sites, maps=maps, reviews=work))


def _contrast(row, name):
    """A shared-site error needs the intersection of the two admitted profile sets."""
    recipe = ARMS[name]
    parent, scale = recipe.method, str(recipe.smooth_nm)
    labels = {'raw': parent, scale: name}
    metrics = {k: row['metrics'][m] for k, m in labels.items()}
    maps = {k: row['maps'][m] for k, m in labels.items()}
    sites = {k: row['profiles'][m] for k, m in labels.items()}
    stats = {k: placement_triggers._profiles(row['field'], sites[k], v) for k, v in metrics.items()}
    arms = {k: row['reviews'][m]['observation'] for k, m in labels.items()}
    review_triggers._paired(arms['raw'], arms[scale])
    if metrics['raw']['routes'] != metrics[scale]['routes']:
        raise ValueError('Unmatched route denominator')
    change = placement_triggers._pair(sites[scale], sites['raw'], metrics[scale], metrics['raw'],
                                      stats[scale], stats['raw'])
    reviews = dict(before=arms['raw']['results']['contrast']['summary'],
                   after=arms[scale]['results']['contrast']['summary'],
                   changes=map_evidence.paired_review(arms[scale], arms['raw']),
                   original=row['reviews'][parent]['receipt'], candidate=row['reviews'][name]['receipt'])
    item = dict(search=row['search'], fold=row['fold'], field=row['field'], parent=parent, scale=scale,
                pitch_nm=row['pitch_nm'], metrics=metrics, maps=maps, profiles=stats, comparison=change,
                arms=arms, review=digest(reviews), implementation=encoder.sha256(placement_triggers.__file__))
    return item, reviews


def _decisions(search, rows, native, sources):
    """Reconstruct the controlled report from actual field measurements before applying M eligibility."""
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds, rows)
    for g, items in rows.items():
        for f, row in items.items():
            roles.verify(row)
            if (row['search'], row['fold'], row['field']) != (search, g, f):
                raise ValueError('Different smoothing field')
    decisions = {}
    for parent in PARENTS:
        fields, scales, evidence_rows, reviews = {}, {}, {}, {}
        for g, items in rows.items():
            fields[g] = {f: dict(raw=row['metrics'][parent]) for f, row in items.items()}
        for scale in placement_triggers.SCALES:
            name = parent+'@'+scale
            observed, reviewed = {}, {}
            for g, items in rows.items():
                observed[g], reviewed[g] = {}, {}
                for f, row in items.items():
                    fields[g][f][scale] = row['metrics'][name]
                    item, reviewed[g][f] = _contrast(row, name)
                    observed[g][f] = dict(item, source=sources[parent][g])
            effect = smoothing.paired(fields, scale, 'raw')
            shared = {f: item['comparison']['shared'] for items in observed.values() for f, item in items.items()}
            for g, ids in folds.items():
                common = map_evidence.aggregate(shared[f] for f in ids)
                for key in ('Err', 'displacement_nm'):
                    effect['regions'][g][key] = common[key]
            effect.update(mean=map_evidence.aggregate(effect['regions'].values()), shared_sites=shared)
            scales[scale] = dict(smoothing=effect, triggering_regions=smoothing.placement_trigger(effect['regions']))
            evidence_rows[name] = observed
            reviews[name] = dict(search=search, parent=parent, scale=scale, fields=reviewed,
                                 summary=smooth_review.summarize(reviewed, effect['regions']))
        report = dict(search=search, parent=parent, sources=sources[parent], fields=fields, scales=scales,
                      implementation=encoder.sha256(smoothing.__file__))
        subset = {v['job']: native[v['job']] for v in sources[parent].values()}
        source = digest(report)
        for name, observed in evidence_rows.items():
            sealed = {g: {f: roles.seal(dict(row, report=source)) for f, row in items.items()}
                      for g, items in observed.items()}
            decisions[name] = placement_triggers.eligibility(search, parent, reviews[name]['scale'], report=report,
                                                             review=reviews[name], native=subset, observations=sealed)
    return decisions


def _schedule(search, native, probes, *, decision=None, receipts=None):
    """The protocol mandates both smoothing supports. Placement needs separate observed support."""
    folds = encoder_triggers._scope(search)
    build = study_build.identity(study_build.package())
    mandatory = decision is None
    stage = 'smoothing' if mandatory else 'placement'
    if mandatory:
        parent, controls = 'W', list(PARENTS)
        recipes = ARMS
        pairs = [[arm, p.method] for arm, p in recipes.items()]
        support = [dict(parent=parent, family='M', comparison='both native parents and both smoothing supports',
                        cause='required_benchmark_measurement', regions=sorted(folds))]
        check = 'Compare native and smoothed search maps on matched sites and ten-slot retrieval'
        predictions = dict(placement='Improved reach with increased shared-site error',
                           retrieval='Improved reach with lost retrieval',
                           alternative='No paired reach gain and local loss')
        prior = None
    else:
        scope, raw, scale = placement_triggers._permission(decision)
        parent = raw+'@'+scale
        if scope != search or sorted(receipts) != sorted(folds):
            raise ValueError('Unmatched smoothing decision or parent receipts')
        controls, arm = [parent, raw], parent+'M'
        recipes = {arm: ARMS[parent]}
        pairs = [[arm, parent], [arm, raw]]
        support = [dict(parent=parent, family='M', comparison=parent+' vs '+raw,
                        cause='reach_gain_with_larger_shared_error', regions=decision['actions']['M'])]
        check = 'Profile error at fixed smoothed reach, then Q10 against both controls'
        predictions = dict(placement='Original placement reduces error without changing admission',
                           alternative='Error does not fall on the same admitted sites')
        prior = decision['receipt']
    jobs_by_method = {m: {g: study_queue.identity(roles.Split(search, g, 'adaptive' if m in ARMS else 'inner'), m)
                          for g in folds} for m in controls}
    controls_by_fold = {m: receipts if m in ARMS else {g: native[k]['receipt_digest'] for g, k in jobs.items()}
                        for m, jobs in jobs_by_method.items()}
    procedures = {m: (ARMS[m] if m in ARMS else Procedure(m)).record() for m in controls}
    procedures.update({m: p.record() for m, p in recipes.items()})
    operations, specs = {}, {m: dict(kind='reuse', receipts=v) for m, v in controls_by_fold.items()}
    for m, recipe in recipes.items():
        if mandatory:
            operations[m] = digest(dict(method=m, procedure=recipe.record(), build=build))
            specs[m] = dict(kind='map', operation=operations[m])
        else:
            operations[m] = digest(dict(search_map=recipe.record(), placement=recipe.head.record(),
                                        evaluator=encoder.sha256(__file__)))
            specs[m] = dict(kind='map', operation=operations[m], units={g: len(v) for g, v in folds.items()})
    inputs = dict(benchmark=digest(native), controls=digest(controls_by_fold), source=build,
                  evaluator=encoder.sha256(__file__), placement=encoder.sha256(placement_triggers.__file__),
                  review=digest(study_review._implementation()))
    if prior:
        inputs['smoothing'] = prior
    trigger = digest(dict(search=search, stage=stage, inputs=inputs, support=support))
    identifier = '-'.join((stage, search, trigger))
    brief = dict(id=identifier, search=search, family='M', parent=parent, inputs=inputs, evidence=trigger,
                 reference=digest(controls_by_fold[parent]), primary='whole_field_dice', mechanism_check=check,
                 predictions=predictions, compatible=sorted(predictions), support=support, splits=sorted(folds),
                 changes=[] if mandatory else ['M'], mandatory=mandatory, arms=specs, comparisons=pairs,
                 prerequisites={} if mandatory else {'smoothed_reach_and_shared_error': 'passed'},
                 probes={op: probes[op] for op in operations.values() if op in probes})
    plan = roles.seal(dict(id=identifier, search=search, family='M', stage=stage, placement_only=not mandatory,
                           trigger=trigger, parent=parent, arms=list(recipes), folds=sorted(folds), fits=0,
                           search_map=None if mandatory else parent, placement_map=None if mandatory else raw,
                           ranking_eligible=mandatory,
                           controls=controls, control_jobs=jobs_by_method, control_receipts=controls_by_fold,
                           parent_receipts=controls_by_fold[parent], procedures=procedures, operations=operations,
                           builds={m: build for m in recipes}, revisions={m: None for m in recipes},
                           implementation=None, prior=prior, comparisons=pairs, native=inputs['benchmark'],
                           matched_control=None, required_probe=None, brief=digest(brief)))
    return brief, plan


def jobs(plan):
    """Only smoothing needs new calibration and inference. M consumes released maps."""
    roles.verify(plan)
    if plan['stage'] != 'smoothing' or plan['placement_only'] or set(plan['arms']) != set(ARMS):
        raise ValueError('Only mandatory smoothing has numeric jobs')
    result = []
    for g in plan['folds']:
        split = roles.Split(plan['search'], g, 'adaptive')
        for arm, recipe in ARMS.items():
            job = study_queue.procedure(split, arm, recipe, plan['builds'][arm],
                                        reuse=plan['control_jobs'][recipe.method][g])
            if digest({k: job[k] for k in ('method', 'procedure', 'build')}) != plan['operations'][arm]:
                raise ValueError('Different smoothing procedure')
            result.append(job)
    return result


def _smooth_product(product, *, parent=None):
    """Check a scoped numeric release, including the head which supplied its calibration."""
    roles.verify(product)
    record, fitted = product['record'], product['fitted']
    roles.verify(fitted)
    name = record['method']
    split = roles.Split(record['search'], record['fold'], 'adaptive')
    build = study_build.identity(study_build.package())
    if (name not in ARMS or fitted['split'] != asdict(split) or not fitted['frozen_from']
            or fitted['procedure'] != ARMS[name].record() or fitted['build'] != build
            or fitted['barrier'] is not None or fitted['receipt'] != record['fit']
            or fitted['coordinate_digest'] != record['coordinate_digest'] or fitted['threshold'] != record['threshold']
            or record['source_digest'] != digest(dict(method=name, procedure=fitted['procedure'], build=build))
            or set(product['predictions']) != set(split.targets)
            or set(fitted['training_scores']) != set(split.training)
            or set(record['calibration_fields']) != set(split.training)):
        raise ValueError('Changed smoothing method, calibration, draw or release')
    finalist._fold(record, split.search, split.fold, name, split.offset)
    if parent is not None:
        prior, original = parent['fitted'], parent['record']
        if (ARMS[name].method != original['method'] or fitted['frozen_from'] != prior['receipt']
                or any(fitted[k] != prior[k] for k in ('state', 'sources', 'coordinate_digest', 'train_fields'))
                or any(prediction['source'] != parent['predictions'][f]['source']
                       for f, prediction in product['predictions'].items())
                or any(record[k] != original[k] for k in ('runtime_digest', 'measurement_version',
                                                          'training_coordinates', 'fitted_state_hash',
                                                          'encoder_identity', 'feature_cache_hashes'))):
            raise ValueError('Different smoothing head, input features or coordinates')
    return study_products.compact(product)


def load(config, storage, product, field):
    """Load only a committed, calibrated smooth product and verify the archived score."""
    _smooth_product(product)
    study_products.verify_product(storage, product)
    fitted, record = product['fitted'], product['record']
    if (field not in record['validation_fields'] or record['runtime_digest'] != digest(config['runtime'])
            or record['measurement_version'] != config['measurement_version']):
        raise ValueError('Foreign smoothing validation field or runtime')
    prediction = product['predictions'][field]
    source = prediction['source']
    if ('displaced' in prediction or source['working_shape'] != MANIFEST['shape_yx']
            or source['working_image'] != source['image']
            or source['working_pitch_nm'] != source['pitch_nm'] or ARMS[record['method']].encoded
            and source['grids'][0]['tokens'] != record['feature_cache_hashes'][field]):
        raise ValueError('Changed smoothed prediction source')
    score, mask = study_products.verified_prediction(config, storage, fitted, field, prediction)
    path = Path(storage)/'objects'/(product['artifact_hash']+'.npz')
    with np.load(path, allow_pickle=False) as maps:
        if sorted(maps.files) != sorted(record['validation_fields']):
            raise ValueError('Changed smoothing validation partition')
        archived = maps[field]
        if (archived.dtype != score.dtype or archived.shape != score.shape or archived.tobytes() != score.tobytes()
                or not np.ptp(score)):
            raise ValueError('Smoothing map differs from its released score')
    return score, digest_bytes(mask.tobytes())


def _bindings(plan, g, native_products, products):
    split = roles.Split(plan['search'], g)
    originals = study_assessment._compact(split, native_products)
    if set(products) != set(ARMS) or any(
            originals[plan['control_jobs'][m][g]]['receipt_digest'] != plan['control_receipts'][m][g]
            for m in PARENTS):
        raise ValueError('Incomplete smoothing jobs or unmatched original products')
    changed = {}
    for name, recipe in ARMS.items():
        record = _smooth_product(products[name], parent=native_products[recipe.method])
        if (record['search'], record['fold'], record['method']) != (split.search, g, name):
            raise ValueError('Foreign or reassigned smoothing comparison')
        changed[name] = record
    return originals, changed


def observation(config, storage, plan, fold, field, *, native_products, products, reviews=None):
    """One evaluator lease with its own fold's products and original review receipts only."""
    roles.verify(plan)
    if (plan['stage'] != 'smoothing' or set(native_products) != {fold} or set(products) != {fold}
            or field not in encoder_triggers._scope(plan['search']).get(fold, ())
            or reviews is not None and (set(reviews) != {fold} or set(reviews[fold]) != {field})):
        raise ValueError('Expected one scoped smoothing field')
    original, changed = native_products[fold], products[fold]
    _bindings(plan, fold, original, changed)
    scores, masks, thresholds, identities = {}, {}, {}, {}
    for m in (*PARENTS, *ARMS):
        product = original[m] if m in PARENTS else changed[m]
        loader = study_assessment._load if m in PARENTS else load
        scores[m], masks[m] = loader(config, storage, product, field)
        thresholds[m] = product['record']['threshold']
        identities[m] = product['receipt']
    image, truth, pitch = study_field(field, Path(config['data_root']))
    row = _measure(plan['search'], fold, field, image=image, truth=truth, pitch=pitch, scores=scores,
                   thresholds=thresholds, reviews=reviews[fold][field] if reviews is not None else None)
    if any(row['maps'][m]['mask'] != mask for m, mask in masks.items()):
        raise ValueError('Different smoothing masks across evaluators')
    return roles.seal(dict(plan=plan['trigger'], products=identities, measured=row))


def _measurements(rows, decisions):
    """Index absolute scores, matched parent deltas and W comparisons by exact arm."""
    result = {}
    for name, decision in decisions.items():
        parent = decision['parent']
        fields, shared, shared_with_w = {}, {}, {}
        for g, items in rows.items():
            fields[g] = {}
            for f, row in items.items():
                values = row['metrics'][name]
                review = row['reviews'][name]['summary']['contrast']
                fields[g][f] = dict({k: values[k] for k in smoothing.ENDPOINTS},
                                     **{q: review[q]['value'] for q in review_triggers.BUDGETS})
                shared[f] = decision['fields'][g][f]['comparison']['shared']
                shared_with_w[f] = smoothing.shared_errors(row['profiles'][name], row['profiles']['W'])
        regions = {g: map_evidence.aggregate(data.values()) for g, data in fields.items()}
        def masks(method):
            return {f: row['metrics'][method] for data in rows.values() for f, row in data.items()}
        result[name] = dict(parent=parent, fields=fields, regions=regions, mean=map_evidence.aggregate(regions.values()),
                            delta=decision['mean'], signs=decision['signs'], shared_sites=shared,
                            shared_with_W=shared_with_w,
                            mask=comparisons.compare(masks(parent), masks(name), regions),
                            mask_vs_W=comparisons.compare(masks('W'), masks(name), regions))
    return result


def assess(plan, observations, *, native_products, products):
    """Release the matched four-arm comparison once every original and smoothed field is present."""
    roles.verify(plan)
    search = plan['search']
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds, observations)
    if plan['stage'] != 'smoothing' or set(native_products) != set(folds) or set(products) != set(folds):
        raise ValueError('Incomplete smoothing comparison')
    native, rows, reviews = {}, {}, {}
    sources = {m: {} for m in PARENTS}
    receipts = {m: {} for m in ARMS}
    for g, ids in folds.items():
        originals, changed = _bindings(plan, g, native_products[g], products[g])
        native.update(originals)
        combined = {m: native_products[g][m] for m in PARENTS} | products[g]
        for m in PARENTS:
            product = combined[m]
            sources[m][g] = dict(job=plan['control_jobs'][m][g], state=product['record']['fitted_state_hash'],
                                 score=product['artifact_hash'])
        for m, record in changed.items():
            receipts[m][g] = record['receipt_digest']
        rows[g], reviews[g] = {}, {}
        for f in ids:
            item = observations[g][f]
            roles.verify(item)
            if (item['plan'] != plan['trigger']
                    or item['products'] != {m: p['receipt'] for m, p in combined.items()}):
                raise ValueError('Different smoothing registration or numeric products')
            row = rows[g][f] = item['measured']
            roles.verify(row)
            if (row['search'], row['fold'], row['field']) != (search, g, f):
                raise ValueError('Different measured field')
            for m, product in combined.items():
                record = product['record']
                review = row['reviews'][m]
                observation = study_review._observations({f: review})[f]
                identity = row['maps'][m]
                if (identity['threshold'] != record['threshold'] or observation['method'] != m
                        or any(row['metrics'][m][k] != v for k, v in record['fields'][f].items())
                        or any(review['source'][k] != v for k, v in identity.items())
                        or review['source']['placement'] != identity['score'] or review['source']['recover_tangents']):
                    raise ValueError('Different calibrated counts or worklist')
                if m in PARENTS and plan['baseline'][g][f][m] != dict(
                        review=observation['receipt'], score=identity['score'], mask=identity['mask']):
                    raise ValueError('Native parent differs from the released evaluation')
            reviews[g][f] = {m: row['reviews'][m] for m in ARMS}
    if digest(native) != plan['native']:
        raise ValueError('Different native control receipts')
    decisions = _decisions(search, rows, native, sources)
    return roles.seal(dict(search=search, diagnostics=plan['diagnostics'], native=plan['native'], plan=plan['trigger'],
                           observations={g: {f: v['receipt'] for f, v in group.items()}
                                         for g, group in observations.items()},
                           decisions=decisions, measurements=_measurements(rows, decisions), receipts=receipts,
                           reviews=reviews, review_actions={m: d['review']['actions'] for m, d in decisions.items()}))


def _authorize(plan, result):
    roles.verify(plan)
    roles.verify(result)
    if (plan['stage'] != 'placement' or not plan['placement_only'] or result['search'] != plan['search']
            or result['native'] != plan['native'] or result['diagnostics'] != plan['diagnostics']
            or result['receipt'] != plan['smoothing'] or plan['parent'] not in result['decisions']):
        raise ValueError('Foreign placement or smoothing release')
    decision = result['decisions'][plan['parent']]
    search, raw, scale = placement_triggers._permission(decision)
    if (plan['prior'] != decision['receipt'] or search != plan['search'] or plan['parent'] != raw+'@'+scale
            or result['receipts'][plan['parent']] != plan['parent_receipts']):
        raise ValueError('Different authorized placement support')
    return decision


def placement_observation(config, storage, plan, fold, field, *, smoothing, native_products, products):
    """Apply raw placement only inside the admitted samples of a verified smoothed search."""
    decision = _authorize(plan, smoothing)
    if (field not in decision['folds'].get(fold, ()) or set(native_products) != {fold}
            or set(products) != {fold}):
        raise ValueError('Expected a scoped placement field')
    parent, smooth = decision['parent'], plan['parent']
    original, changed = native_products[fold][parent], products[fold][smooth]
    if (study_products.compact(original)['receipt_digest'] != plan['control_receipts'][parent][fold]
            or _smooth_product(changed, parent=original)['receipt_digest'] != plan['parent_receipts'][fold]):
        raise ValueError('Different placement controls')
    raw, _ = study_assessment._load(config, storage, original, field)
    score, _ = load(config, storage, changed, field)
    image, truth, pitch = study_field(field, Path(config['data_root']))
    return _placement(decision, fold, field, image, truth, pitch, raw, score)


def _placement(decision, fold, field, image, truth, pitch, raw, score):
    search, parent, scale = placement_triggers._permission(decision)
    previous = decision['fields'][fold][field]
    ref = evidence.reference(image, truth, pitch)
    controls = {}
    for k, values in (('raw', raw), (scale, score)):
        original = previous['metrics'][k]
        measured, sites = smoothing.measure(values, truth, ref, original['threshold'])
        if (placement_triggers._check_map(field, values, measured) != previous['maps'][k]
                or measured != original or digest(sites) != previous['profiles'][k]['source']):
            raise ValueError('Changed placement control or reached profiles')
        controls[k] = sites
    baseline = previous['metrics'][scale]
    metrics, sites = smoothing.measure(score, truth, ref, baseline['threshold'], placement=raw)
    smoothing.check_invariants(baseline, metrics)
    identity = placement_triggers._check_map(field, score, metrics)
    if (identity != previous['maps'][scale]
            or any(a['reached'] != b['reached'] or a['equal_cutoff'] != b['equal_cutoff']
                   for a, b in zip(sites, controls[scale], strict=True))):
        raise ValueError('Placement changed the search or admitted sites')
    review = study_review.observe(search, fold, field, parent+'@'+scale+'M', image=image, truth=lambda: truth,
                                  pitch=pitch, score=score, threshold=metrics['threshold'], metrics=metrics,
                                  placement=raw, strong_ids=previous['arms'][scale]['strong'])
    placed = review['observation']
    stats = placement_triggers._profiles(field, sites, metrics)
    changes = {}
    for k, control in controls.items():
        review_triggers._paired(previous['arms'][k], placed)
        changes[k] = placement_triggers._pair(sites, control, metrics, previous['metrics'][k],
                                              stats, previous['profiles'][k])
    result = dict(metrics=metrics, paired={k: v['shared'] for k, v in changes.items()},
                  work=review['summary']['contrast'], review=review['receipt'], profiles=digest(sites))
    return roles.seal(dict(source=decision['receipt'], fold=fold, field=field, result=result,
                           identity=identity, profiles=stats, comparisons=changes,
                           arms=dict(previous['arms'], M=placed), review=review))


def placement_effect(plan, observations, *, smoothing):
    """M has two controls and never enters segmentation ranking."""
    decision = _authorize(plan, smoothing)
    return placement_triggers.effect(decision, observations=observations)


def proposals(search, diagnostics, *, native, probes=None, smoothing=None, placements=None):
    """Offer mandatory smoothed maps first, then separate M investigations on eligible supports."""
    build = study_build.identity(study_build.package())
    study_native_plan._decision(search, diagnostics, native, build)
    probes, placements = probes or {}, placements or {}
    mandatory, registered = _schedule(search, native, probes)
    briefs, plans, pending, excluded, completed = [], {}, [], [], {}
    if smoothing is None:
        baseline = {}
        for g, rows in diagnostics['mechanisms']['fields'].items():
            baseline[g] = {f: {m: dict(review=diagnostics['sources']['fields'][g][f]['reviews'][m],
                                        score=row[m]['score_hash'], mask=row[m]['mask_hash']) for m in PARENTS}
                           for f, row in rows.items()}
        plan = {k: v for k, v in registered.items() if k != 'receipt'}
        plans[plan['id']] = roles.seal(dict(plan, diagnostics=diagnostics['receipt'], baseline=baseline))
        briefs.append(mandatory)
        pending.append(dict(id=plan['id'], required='calibrated_smoothing'))
    else:
        roles.verify(smoothing)
        if (smoothing['search'] != search or smoothing['diagnostics'] != diagnostics['receipt']
                or smoothing['native'] != digest(native) or smoothing['plan'] != registered['trigger']
                or set(smoothing['decisions']) != set(ARMS) or set(smoothing['receipts']) != set(ARMS)):
            raise ValueError('Unmatched or incomplete smoothing release')
        for name, recipe in ARMS.items():
            decision = smoothing['decisions'][name]
            roles.verify(decision)
            if ((decision['search'], decision['parent'], decision['scale'])
                    != (search, recipe.method, str(recipe.smooth_nm))
                    or decision['implementation'] != encoder.sha256(placement_triggers.__file__)
                    or any(r['fit'] != registered['control_receipts'][recipe.method][g]
                           for g, r in decision['calibration'].items())):
                raise ValueError('Different smoothing parent, support or implementation')
            if decision['pending']:
                pending.append(dict(arm=name, required=decision['pending']))
            if not decision['placement_eligible']:
                excluded.append(dict(arm=name, reason='no_paired_reach_gain_and_shared_error_increase',
                                     decision=decision['receipt']))
                continue
            brief, plan = _schedule(search, native, probes, decision=decision, receipts=smoothing['receipts'][name])
            key = plan['id']
            if key in placements:
                result = placements[key]
                roles.verify(result)
                replay = placement_triggers.effect(decision, observations=result['fields'])
                if replay != result:
                    raise ValueError('Different placement result')
                completed[key] = result['receipt']
                continue
            plans[key] = roles.seal(dict({k: v for k, v in plan.items() if k != 'receipt'},
                                         diagnostics=diagnostics['receipt'], smoothing=smoothing['receipt']))
            briefs.append(brief)
    if set(placements) != set(completed):
        raise ValueError('Unauthorized placement result')
    return roles.seal(dict(search=search, diagnostics=diagnostics['receipt'], native=digest(native),
                           briefs=briefs, plans=plans, tasks={}, pending=pending, excluded=excluded,
                           smoothing=smoothing['receipt'] if smoothing is not None else None,
                           placements=completed))
