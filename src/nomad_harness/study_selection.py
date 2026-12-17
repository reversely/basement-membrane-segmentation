"""Freeze one private roster, authorize one paired confirmation and bind the outer refit."""
from . import (encoder_triggers, finalist, map_evidence, study_inspection, study_native_plan,
               study_products, study_queue)
from .data import MARKED
from .research import digest
from .study_recipe import BASES, Procedure
from .study_roles import Split, seal, verify


def _timings(rows):
    """Pool individual held-out inference calls. Split medians need not have equal weight."""
    samples = []
    for _, row in sorted(rows.items()):
        sample = row.get('timing')
        if sample is None:
            return None
        if len(sample['seconds']) != len(row['validation_fields']):
            raise ValueError('Inference times must cover each scored field once')
        finalist._timing(sample)
        samples.append(sample)
    if len({s['protocol'] for s in samples}) != 1:
        return None
    return dict(protocol=samples[0]['protocol'], seconds=[t for s in samples for t in s['seconds']])


def _source(spec):
    return digest({k: spec[k] for k in ('method', 'procedure', 'build')})


def _registered(queue, name, search, phase):
    request = queue.authorization(name)
    if (request['search'] != search or request['phase'] != phase
            or any((job['split']['search'], job['split']['phase']) != (search, phase)
                   for job in request['jobs'])):
        raise ValueError('Foreign selection comparison')
    return request


def _products(config, request, products, *, native=None):
    """Check all released arms including a frozen head used only to calibrate another map."""
    search, phase = request['search'], request['phase']
    specs = {}
    for spec in request['jobs']:
        split = Split(**spec['split'])
        key = study_queue.identity(split, spec['method'])
        if split.search != search or split.phase != phase or key in specs:
            raise ValueError('Duplicate or foreign protected product')
        specs[key] = spec
    received = {study_queue.identity(Split(search, g, phase, finalist.SECOND if phase == 'confirmation' else 0), m)
                for g, group in products.items() for m in group}
    if set(specs) != received or any(not group for group in products.values()):
        raise ValueError('Unmatched split product roster')
    rows = {}
    for key, spec in specs.items():
        split, m = Split(**spec['split']), spec['method']
        product = products[split.fold][m]
        row, fit = study_products.compact(product), product['fitted']
        verify(fit)
        finalist._fold(product['record'], search, split.fold, m, split.offset)
        if (any(fit[k] != spec[k] for k in ('split', 'procedure', 'build'))
                or fit['barrier'] is not None or fit['train_fields'] != row['train_fields']
                or set(row['training_seeds']) != set(split.training) or row['calibration_fields'] != list(split.training)
                or row['source_digest'] != _source(spec) or fit['receipt'] != row['fit']
                or row['runtime_digest'] != digest(config['runtime'])
                or row['measurement_version'] != config['measurement_version']
                or row['threshold'] != fit['threshold'] or row['coordinate_digest'] != fit['coordinate_digest']
                or set(product['predictions']) != set(split.targets)
                or row['predictions'] != {f: v['receipt'] for f, v in product['predictions'].items()}):
            raise ValueError('Different registered recipe, fit or evaluator')
        rows[key] = row
    for key, spec in specs.items():
        fit = products[spec['split']['fold']][spec['method']]['fitted']
        if spec['reuse']:
            parent = (native if native is not None else rows)[spec['reuse']]
            if (fit['frozen_from'] != parent['fit']
                    or any(rows[key][k] != parent[k] for k in ('coordinate_digest', 'fitted_state_hash'))):
                raise ValueError('Recalibration changed its frozen head')
        elif fit['frozen_from'] is not None:
            raise ValueError('Unexpected reuse of an earlier head')
    return rows


def _baseline(diagnostics, observation, g, f, m):
    verify(observation)
    row = diagnostics['mechanisms']['fields'][g][f][m]
    if (observation['receipt'] != diagnostics['sources']['fields'][g][f]['reviews'][m]
            or observation['score'] != row['score_hash'] or observation['mask'] != row['mask_hash']):
        raise ValueError('Different native retrieval record')
    shared = diagnostics['shared'][g][f]
    common = None
    if m == 'L':
        common = dict(shared['W vs L'])
        for key in ('Err', 'displacement_nm'):
            if common[key] is not None:
                common[key] = -common[key]
    elif m != 'W':
        common = shared[m+' vs W']
    return dict(row, Q10=observation['results']['contrast']['summary']['Q10']['value']), common


def _local(assessment, plan, method, g, f, row):
    if plan is None:
        observation = assessment['reviews'][g][f][method]['observation']
        values, shared = _baseline(assessment['diagnostics'], observation, g, f, method)
    elif plan['stage'] == 'smoothing':
        measured = assessment['measurements'][method]
        if assessment['receipts'][method][g] != row['receipt_digest']:
            raise ValueError('Different smoothed product')
        values, shared = measured['fields'][g][f], measured['shared_with_W'][f]
    else:
        field = assessment['cases'][method]['fields'][g][f]
        source = field['inputs'][method]
        if (source['receipt_digest'] != row['receipt_digest'] or source['fit'] != row['fit']
                or source['threshold'] != row['threshold'] or source['coordinates'] != row['coordinate_digest']):
            raise ValueError('Different matched adaptive product')
        values = field['assessment']['methods'][method]
        shared = field['assessment']['comparisons']['W']['shared']
    if any(values[k] != row['fields'][f][k] for k in ('dice', 'precision', 'recall')):
        raise ValueError('Unmatched segmentation and local measurements')
    return dict(receipt_digest=row['receipt_digest'], shared_with_W=shared,
                **{k: values[k] for k in finalist.LOCAL})


def _role(plan):
    if plan is None:
        return 'segmentation'
    if plan.get('role') in finalist.EXCLUDED:
        return plan['role']
    stage = plan['stage']
    if stage in ('grid', 'remove_500', 'sampling', 'contrast', 'placement'):
        return 'diagnostic'
    if plan['family'] in ('T', 'V'):
        return 'review_only'
    allowed = {'brightness': 'B', 'orientations': 'D', 'fixed_pitch': 'S', 'capacity': 'N',
               'average': 'G', 'overlap': 'G', 'smoothing': 'M'}
    if allowed.get(stage) != plan['family'] or not plan.get('ranking_eligible', True):
        raise ValueError('Unregistered segmentation candidate')
    return 'segmentation'


def _candidate(search, name, method, specs, rows, assessment, plan, outstanding):
    """Freeze the exact build and controls on which the evaluator measured this arm."""
    folds = encoder_triggers._scope(search)
    phase = 'inner' if plan is None else 'adaptive'
    jobs = {g: study_queue.identity(Split(search, g, phase), method) for g in folds}
    draws = {g: rows[key] for g, key in jobs.items()}
    spec = specs[next(iter(jobs.values()))]
    if any(any(specs[k][v] != spec[v] for v in ('method', 'procedure', 'build', 'revision')) for k in jobs.values()):
        raise ValueError('A finalist cannot change implementation across folds')
    procedure = Procedure(**spec['procedure'])
    parent, controls, changes = None, [], []
    if plan is not None:
        parent = procedure.method if plan['family'] in ('G', 'S', 'M') else plan['parent']
        controls = sorted((set(plan['controls']) | set(plan['arms'])) - {method})
        changes = [plan['family']]
        if (plan['operations'][method] != _source(spec) or parent not in controls
                or 'W' not in controls or procedure.changes != len(changes)):
            raise ValueError('Unmatched registered parent, source or intervention')
    local = {f: _local(assessment, plan, method, g, f, draws[g]) for g, ids in folds.items() for f in ids}
    recipe = dict(procedure=spec['procedure'], build=spec['build'], revision=spec['revision'], source_plan=plan)
    return dict(role=_role(plan), parent=parent, changes=changes, controls=controls, local=local,
                training_recipe=recipe, ranking_mode='contrast', source_digest=_source(spec),
                measurement_version=next(iter(draws.values()))['measurement_version'],
                timing=_timings(draws), concerns=list(outstanding),
                evidence=dict(comparison=name, assessment=assessment['receipt'], jobs=jobs))


def _guardrails(candidates):
    """Expose shared-site error differences alongside the absolute, differently sampled medians."""
    reference = candidates['W']['local']
    for method, spec in candidates.items():
        if method == 'W' or spec['role'] != 'segmentation':
            continue
        deltas = {}
        for f, current in spec['local'].items():
            common = current['shared_with_W']
            delta = {k: map_evidence.difference(current[k], reference[f][k])
                     for k in finalist.LOCAL if k != 'Err'}
            delta.update(Err=common['Err'], shared=common['shared'], eligible=common['eligible'])
            deltas[f] = delta
            worse = [k for k in finalist.LOCAL if delta[k] is not None and
                     (delta[k] > 0 if k == 'Err' else delta[k] < 0)]
            if worse:
                spec['concerns'].append(dict(field=f, adverse_vs_W=worse))
        spec['evidence'] = dict(spec['evidence'], local_vs_W=deltas)


def _freeze(search, first, candidates, *, budget_limited=False):
    evaluation = finalist.plan(search, first, candidates, budget_limited=budget_limited)
    return seal(dict(search=search, first=first, finalist=evaluation))


def plan(queue, state, *, budget_limited=False):
    """Read only this closed private search. No outer or confirmation product enters the roster."""
    search, original = state['search'], state['original']
    verify(original)
    native = original['native']
    if original['search'] != search:
        raise ValueError('Foreign benchmark assessment')
    study_native_plan._decision(search, original['diagnostics'], native, queue.config['numeric_build'])
    folds = encoder_triggers._scope(search)
    first, candidates = {}, {}

    def include(name, assessment, *, phase):
        verify(assessment)
        request = _registered(queue, name, search, phase)
        authorization = request['authorization']
        origin = None
        if phase == 'inner':
            if authorization['evaluator'] != 'native':
                raise ValueError('A timing run cannot supply the roster')
            arms = BASES
            expected = [study_queue.procedure(Split(search, g), m, Procedure(m), queue.config['numeric_build'])
                        for g in folds for m in arms]
        else:
            from . import study_encoder_plan, study_placement_plan, study_sampling_plan
            origin = authorization['plan']
            verify(origin)
            arms = origin['arms']
            if (authorization['evaluator'] != 'adaptive' or origin['id'] != name
                    or origin['search'] != search or origin['folds'] != sorted(folds)
                    or origin['brief'] != digest(authorization['brief']) or assessment['search'] != search):
                raise ValueError('Unbound adaptive choice')
            if origin['stage'] == 'smoothing':
                if (assessment['plan'] != origin['trigger'] or assessment['native'] != digest(native)
                        or assessment['diagnostics'] != original['diagnostics']['receipt']
                        or set(assessment['measurements']) != set(arms)):
                    raise ValueError('Different paired smoothing assessment')
            elif assessment['plan'] != origin['receipt'] or set(assessment['cases']) != set(arms):
                raise ValueError('Incomplete adaptive comparison')
            for m, jobs in origin['control_jobs'].items():
                for g in folds:
                    key = study_queue.identity(Split(search, g), m)
                    if jobs[g] != key or origin['control_receipts'][m][g] != native[key]['receipt_digest']:
                        raise ValueError('Adaptive control no longer matches the benchmark')
            module = {'B': study_native_plan, 'D': study_native_plan, 'G': study_encoder_plan,
                      'N': study_encoder_plan, 'S': study_sampling_plan, 'M': study_placement_plan}
            expected = module[origin['family']].jobs(origin)
        specs = {study_queue.identity(Split(**s['split']), s['method']): s for s in expected}
        actual = {study_queue.identity(Split(**s['split']), s['method']): s for s in request['jobs']}
        if (len(specs) != len(request['jobs']) or actual != specs or first.keys() & specs.keys()
                or candidates.keys() & set(arms)):
            raise ValueError('Duplicate or changed selection procedure')
        records = native if phase == 'inner' else _products(queue.config, request, queue.products(name), native=native)
        if set(records) != set(specs):
            raise ValueError('Incomplete selection procedure')
        first.update(records)
        for arm in arms:
            candidates[arm] = _candidate(search, name, arm, specs, records, assessment, origin, state['outstanding'])

    include(state['benchmark'], original, phase='inner')
    if 'smoothing' in state:
        include(state['smoothing_name'], state['smoothing'], phase='adaptive')
    for name, result in sorted(state['choices'].items()):
        include(name, result, phase='adaptive')
    _guardrails(candidates)
    return _freeze(search, first, candidates, budget_limited=budget_limited)


def _jobs(split, selected, recipes):
    """A fresh draw fits each required head once, including the benchmark supplying a map."""
    if split.phase not in ('confirmation', 'outer'):
        raise ValueError('Expected a protected draw')
    names = ['W'] if split.phase == 'confirmation' else list(BASES)
    recipe = recipes[selected]
    procedure = Procedure(**recipe['procedure'])
    if procedure.head != procedure:
        head = procedure.head.method
        original = recipes[head]
        if (head not in BASES or original['procedure'] != procedure.head.record()
                or any(recipe[k] != original[k] for k in ('build', 'revision'))):
            raise ValueError('Selected transformation no longer matches the protected fit')
        if head not in names:
            names.append(head)
    if selected not in names:
        names.append(selected)
    result = []
    for m in names:
        spec = recipes[m]
        operator = Procedure(**spec['procedure'])
        if m in BASES and (operator != Procedure(m) or spec['revision'] is not None):
            raise ValueError('A fixed benchmark changed')
        reuse = study_queue.identity(split, operator.head.method) if operator.head != operator else None
        result.append(study_queue.procedure(split, m, operator, spec['build'], reuse=reuse, revision=spec['revision']))
    return result


def _admission(evaluation, selected, *, frozen=None, decision=None):
    search = evaluation['search']
    confirm = frozen is not None
    phase = 'confirmation' if confirm else 'outer'
    folds = evaluation['folds'] if confirm else [search]
    candidates = evaluation['candidates']
    recipes = {m: item['training_recipe'] for m, item in candidates.items() if m not in evaluation['excluded']}
    splits = [Split(search, g, phase, finalist.SECOND if confirm else 0) for g in folds]
    jobs = [job for split in splits for job in _jobs(split, selected, recipes)]
    if any(_source(j) != candidates[j['method']]['source_digest'] for j in jobs):
        raise ValueError('Protected recipe differs from the original scored source')
    fits = sum(j['reuse'] is None for j in jobs)
    if fits > (2 * len(folds) if confirm else len(BASES)+1):
        raise ValueError('Protected fit allowance exceeded')
    evidence = frozen['receipt'] if confirm else digest(decision)
    name = '-'.join((phase, search, evidence))
    arms = list(dict.fromkeys(v['method'] for v in jobs))
    source_plan = recipes[selected]['source_plan']
    if source_plan is not None:
        verify(source_plan)
        if (source_plan['search'] != search or selected not in source_plan['arms']
                or any(source_plan[k+'s'][selected] != recipes[selected][k] for k in ('procedure', 'build', 'revision'))):
            raise ValueError('Different selected implementation or grant')
    details = dict(search=search, arm=selected, arms=arms, stage=phase, folds=folds, source_plan=source_plan,
                   procedures={m: recipes[m]['procedure'] for m in arms}, builds={m: recipes[m]['build'] for m in arms},
                   revisions={m: recipes[m]['revision'] for m in arms}, fits=fits, recalibrations=len(jobs)-fits,
                   extra_fits=fits-len(BASES) if not confirm else 0, selection=evidence)
    authorization = dict(evaluator=phase)
    if confirm:
        replay = evaluation['request']['replay']
        field = replay['field']
        fold = MARKED[field]['group']
        source_job = candidates[selected]['evidence']['jobs'][fold]
        scored = frozen['first'][source_job]
        if (scored['receipt_digest'] != replay['receipt_digest'] or scored['fitted_state_hash'] != replay['head']
                or scored['method'] != selected or scored['fold'] != fold or fold not in folds):
            raise ValueError('Different saved-build replay source')
        details.update(source_job=source_job, expected=scored['predictions'][field], replay=replay)
        task = dict(search=search, fold=fold, field=field, kind='replay', arm=selected, timing=False,
                    operation=candidates[selected]['source_digest'])
        authorization['batch'] = {'/'.join((fold, selected, field)): task}
    authorization['plan'] = seal(details)
    return dict(name=name, search=search, phase=phase, authorization=authorization, jobs=jobs)


def _check(frozen):
    verify(frozen)
    current = frozen['finalist']
    if (current['search'] != frozen['search'] or current['first_digest'] != digest(frozen['first'])
            or current['digest'] != digest({k: v for k, v in current.items() if k != 'digest'})):
        raise ValueError('Changed frozen development roster')
    return current


def confirmation(frozen):
    """Return the complete protected Queue.admit arguments, or None for a direct W decision."""
    evaluation = _check(frozen)
    if evaluation['request'] is None:
        return None
    return _admission(evaluation, evaluation['ranking']['method'], frozen=frozen)


def _confirmation(queue, name, frozen):
    expected = confirmation(frozen)
    if expected is None or expected['name'] != name:
        raise ValueError('Unexpected second draw')
    auth = _registered(queue, name, frozen['search'], 'confirmation')
    if auth != {k: v for k, v in expected.items() if k != 'name'}:
        raise ValueError('Changed confirmation authorization')
    proposal = auth['authorization']['plan']
    records = _products(queue.config, auth, queue.products(name))
    pair = frozen['finalist']['request']['methods']
    second = {k: row for k, row in records.items() if row['method'] in pair}
    trial = study_inspection.results(queue, name)
    sample = proposal['replay']
    original = queue.result(proposal['source_job'], 'infer', sample['field'])
    verify(original)
    verify(trial)
    if (original['receipt'] != proposal['expected'] or trial['expected'] != proposal['expected']
            or trial['status'] == 'matched' and any(trial[k] != original[k] for k in ('score', 'mask'))):
        raise ValueError('Different fixed development image or replayed output')
    return second, dict(sample, status=trial['status'], evidence=trial['receipt'])


def _settle(frozen, second=None, *, proof=None, blocked=None):
    evaluation = _check(frozen)
    verified = finalist.decide(evaluation, second, replay=proof, blocked=blocked)
    result = dict(verified, selection=seal(dict(first=frozen['first'], second=second,
                                                frozen=frozen['receipt'], decision=digest(verified))))
    return replay(result)


def decide(frozen, queue=None, name=None, *, blocked=None):
    """Resolve the registered pair. Only an explicit terminal block can replace missing evidence."""
    if (queue is None) != (name is None) or (blocked and queue is not None):
        raise ValueError('Provide either a released comparison or explicit terminal reasons')
    if queue is None:
        return _settle(frozen, blocked=blocked)
    second, proof = _confirmation(queue, name, frozen)
    return _settle(frozen, second, proof=proof)


def replay(decision):
    """Reproduce the exact outcome, timed tie resolution and lock without reading live state."""
    selection = decision['selection']
    verify(selection)
    record = {k: v for k, v in decision.items() if k != 'selection'}
    frozen = seal(dict(search=record['search'], first=selection['first'], finalist=record['receipt']['plan']))
    if selection['decision'] != digest(record) or selection['frozen'] != frozen['receipt']:
        raise ValueError('Different decision or initial roster')
    finalist.replay(record, selection['first'], selection['second'])
    return decision


def outer(decision):
    """Build immutable admission arguments. Queue admission enforces the five-search barrier."""
    replay(decision)
    if decision['state'] != 'locked':
        raise ValueError('No frozen deployment procedure')
    return _admission(decision['receipt']['plan'], decision['selected'], decision=decision)
