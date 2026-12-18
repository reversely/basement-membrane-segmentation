"""Pure scheduling for one private Phase 5 search. Only the supervisor commits reservations."""
import json
import math
from collections import defaultdict
from itertools import combinations

from .data import GROUPS, MARKED
from .ledger import canonical
from .map_evidence import classify_signs
from .research import checked_cost, checked_path, digest
from .review_policy import review_action


RESOURCES = ('wall_seconds', 'cpu_seconds', 'accelerator_seconds', 'storage_bytes', 'agent_tokens')
FAMILIES = frozenset('DBSGNMTV')
BENCHMARKS = ('L', 'W', 'E', 'W+E')
PHASES = ('inner', 'confirmation', 'outer', 'locked')


def _seal(**record):
    return json.loads(canonical(dict(record, digest=digest(record))))


def _verify(record):
    if digest({k: v for k, v in record.items() if k != 'digest'}) != record['digest']:
        raise ValueError('Changed policy receipt')


def _hash(value):
    if not isinstance(value, str) or len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
        raise ValueError('Missing or invalid scientific input digest')
    return value


def _positive(n):
    if type(n) is not int or n < 1:
        raise ValueError('Expected a positive count')
    return n


def _seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError('Invalid seconds')
    return value


def _cost(values):
    if set(values) != set(RESOURCES):
        raise ValueError('Incomplete cost dimensions')
    checked_cost(dict(fits=0, **{k: v for k, v in values.items() if k != 'accelerator_seconds'}))
    _seconds(values['accelerator_seconds'])
    return values


def _sum(costs):
    costs = list(costs)
    return {k: sum(c[k] for c in costs) for k in RESOURCES}


def _scale(cost, n):
    return {k: v * n for k, v in cost.items()}


def _shortfall(need, available):
    return {k: v - available[k] for k, v in need.items() if v > available[k]}


def allocate(config, protected):
    """Freeze study-wide closure estimates and equal independent discretionary shares."""
    groups = len(GROUPS)
    folds = groups - 1
    if (config['profile'] != 'study' or sorted(config['groups']) != sorted(GROUPS)
            or set(protected) != set(PHASES)):
        raise ValueError('Require all five searches and every protected phase')
    limit = _cost(dict(cpu_seconds=config['max_cpu_hours'] * 3600,
                       accelerator_seconds=config['max_accelerator_hours'] * 3600,
                       wall_seconds=config['max_wall_seconds'], storage_bytes=config['max_storage_gb'] * 10**9,
                       agent_tokens=config['max_agent_tokens']))
    # One estimate covers a logical fit and all associated calibration, inference and evaluation.
    counts = dict(inner=folds * len(BENCHMARKS), confirmation=2 * folds, outer=len(BENCHMARKS), locked=1)
    reserved = {p: _scale(_cost(protected[p]), groups * n) for p, n in counts.items()}
    total = dict(_sum(reserved.values()), fits=groups * sum(counts.values()))
    limit['fits'] = _positive(config['max_successful_fits'])
    share = {}
    for k, v in limit.items():
        remainder = max(0, v - total[k])
        share[k] = int(remainder // groups) if k in ('fits', 'storage_bytes', 'agent_tokens') else remainder / groups
    share['fits'] = min(share['fits'], 24)
    share['map_only'] = 12
    return _seal(config=digest(config), groups=list(GROUPS), limits=limit, protected=protected,
                 fixed_fits={p: n * groups for p, n in counts.items()}, reserved=reserved, total=total,
                 shortfall=_shortfall(total, limit), share=share, attempts=_positive(config['max_attempts_per_job']),
                 concurrency=_positive(config['max_concurrency']), timeout=_positive(config['worker_timeout_seconds']))


def implementation(binding, brief, trigger, *, mechanism_check, inputs, operations, probes=None):
    """Join the accepted implementation contract to the controller's private scientific scope."""
    groups = sorted(set(GROUPS) - {binding['search']})
    if (binding['search'] not in GROUPS or digest(brief) != binding['hypothesis']
            or digest(brief['parent_files']) != brief['parent_hash']
            or sorted(binding['splits'].values()) != groups or sorted(brief['splits']) != sorted(binding['splits'])
            or sorted(trigger['folds']) != groups or trigger['family'] != brief['family']
            or trigger['parent'] != brief['contract']['parent_operator']
            or sorted(trigger['arms']) != sorted(brief['arms']) or set(operations) != set(brief['arms'])
            or trigger['fits'] != len(groups) * len(operations)):
        raise ValueError('Different approved implementation or private trigger')
    if not brief['write_scope'] or any(checked_path(path) not in brief['parent_files'] for path in brief['write_scope']):
        raise ValueError('Forbidden implementation scope')
    return dict(id=binding['id'], search=binding['search'], family=brief['family'], parent=trigger['parent'],
                reference=brief['parent_hash'], inputs=inputs, evidence=trigger['id'],
                primary='whole_field_dice', mechanism_check=mechanism_check,
                predictions=brief['predictions'], compatible=sorted(brief['predictions']),
                support=trigger['support'], splits=groups, changes=[brief['family']], mandatory=False,
                prerequisites={}, arms={m: dict(kind='fit', operation=v) for m, v in operations.items()},
                comparisons=brief['comparisons'], probes=probes or {})


def signed_support(search, parent, family, comparison, cause, effects):
    """Classify an oriented mechanism check. Positive favors its registered prediction."""
    if (search not in GROUPS or set(effects) != set(GROUPS) - {search}
            or any(v is not None and (type(v) not in (float, int) or not math.isfinite(v))
                   for v in effects.values())):
        raise ValueError('Incomplete or nonfinite signed regional effects')
    signs = classify_signs(effects)
    return dict(parent=parent, family=family, comparison=comparison, cause=cause,
                regions=signs['support'], effects=effects, signs=signs)


def _validate(search, brief, timeout):
    family, parent = brief['family'], brief['parent']
    groups = sorted(set(GROUPS) - {search})
    if family not in FAMILIES or brief['primary'] != 'whole_field_dice' or not parent:
        raise ValueError('Unauthorized family, parent or primary endpoint')
    if sorted(brief['splits']) != groups or type(brief['mandatory']) is not bool:
        raise ValueError('Incomplete or duplicate development splits')
    if not brief['reference'] or not brief['inputs']:
        raise ValueError('Unavailable reference or scientific inputs')
    _hash(brief['reference'])
    _hash(brief['evidence'])
    for value in brief['inputs'].values():
        _hash(value)
    changes, arms, pairs = brief['changes'], brief['arms'], brief['comparisons']
    if (len(changes) > 2 or len(set(changes)) != len(changes) or not set(changes) <= FAMILIES
            or (changes and family not in changes)):
        raise ValueError('Forbidden intervention or more than two changes')
    if len(changes) == 2:
        singles = brief.get('singles', {})
        if (set(singles) != set(changes) or len(set(singles.values())) != 2
                or not set(singles.values()) <= set(arms) or parent not in arms):
            raise ValueError('Missing immediate parent or single-change controls')
    if (not pairs or any(len(p) != 2 or p[0] == p[1] for p in pairs)
            or len({tuple(sorted(pair)) for pair in pairs}) != len(pairs)
            or {m for pair in pairs for m in pair} != set(arms)):
        raise ValueError('Unmatched comparison arms')
    for arm, spec in arms.items():
        if not arm or '/' in arm or spec['kind'] not in ('fit', 'map', 'reuse'):
            raise ValueError('Invalid arm binding')
        if spec['kind'] == 'reuse':
            if sorted(spec['receipts']) != groups:
                raise ValueError('Incomplete matched control')
            for value in spec['receipts'].values():
                _hash(value)
        else:
            _hash(spec['operation'])
            if 'fields' in spec:
                fields = spec['fields']
                if (family != 'S' or spec['kind'] != 'map' or 'units' in spec or sorted(fields) != groups
                        or not any(fields.values())):
                    raise ValueError('Field-level timing requires a complete fine-field probe')
                for group in groups:
                    eligible = sorted(f for f, row in MARKED.items() if row['group'] == group
                                      and round(row['image']['axis_i_step_nm'],3) == 3.377)
                    if fields[group] != eligible:
                        raise ValueError('Changed eligible fine fields')
            if 'units' in spec:
                if sorted(spec['units']) != groups:
                    raise ValueError('Incomplete timing units')
                for count in spec['units'].values():
                    _positive(count)
    fit = any(a['kind'] == 'fit' for a in arms.values())
    for op, limit in brief.get('probes', {}).items():
        if (op not in {v.get('operation') for v in arms.values()}
                or not 0 < _cost(limit)['wall_seconds'] <= timeout):
            raise ValueError('Unbound or unbounded timing job')
    if fit and (not changes or brief['mandatory']):
        raise ValueError('A model change cannot be a mandatory measurement')
    stage = review_action(brief.get('first_stage'))
    if ((family in ('T', 'V') and (fit or stage != family))
            or (stage in ('T', 'V') and stage != family)):
        raise ValueError('Review action cannot address the first loss stage')
    states = set(brief['prerequisites'].values())
    if not states <= {'passed', 'pending', 'contradicted'} or 'contradicted' in states:
        raise ValueError('Contradicted or unknown prerequisite')
    predictions, compatible = brief['predictions'], sorted(brief['compatible'])
    if (not brief['mechanism_check'] or len(set(compatible)) != len(compatible)
            or not set(compatible) <= set(predictions)
            or any(not isinstance(v, str) or not v.strip() for v in predictions.values())):
        raise ValueError('Invalid categorical predictions')
    distinct = [[a, b] for a, b in combinations(compatible, 2) if predictions[a] != predictions[b]]
    if not distinct:
        raise ValueError('No remaining explanations separated')
    observations = defaultdict(set)
    for proof in brief['support']:
        if (proof['parent'] != parent or proof['family'] != family or not proof['cause']
                or not proof['comparison'] or not set(proof['regions']) <= set(groups)):
            raise ValueError('Foreign or unsigned triggering observation')
        if 'effects' in proof:
            signed = signed_support(search, parent, family, proof['comparison'], proof['cause'], proof['effects'])
            if proof != signed:
                raise ValueError('Different signed qualification')
            if fit and signed['signs']['result'] != 'recurring support':
                continue
        observations[proof['comparison'], proof['cause']].update(proof['regions'])
    qualified = [v for v in observations.values() if len(v) >= (2 if fit else 1)]
    if not qualified:
        raise ValueError('Missing recurring signed condition' if fit else 'No affected development region')
    # Presentation IDs, changing estimates, trigger aliases and agent prose cannot defeat deduplication.
    identity = dict(search=search, family=family, parent=parent, reference=brief['reference'],
                    inputs=brief['inputs'], primary=brief['primary'], mechanism_check=brief['mechanism_check'],
                    splits=groups, changes=sorted(changes),
                    arms={m: {k: v for k, v in spec.items() if k != 'units'} for m, spec in arms.items()},
                    comparisons=sorted(pairs))
    return dict(id=brief['id'], key=digest(identity), brief=digest(brief), mandatory=brief['mandatory'],
                separated=distinct, affected=sorted(set.union(*qualified)), waiting='pending' in states)


def finish(reservation, job, *, outcome, cost, receipt):
    """Produce the supervisor's charge for one finished attempt, including technical failures."""
    _verify(reservation)
    task = reservation['tasks'][job]
    if outcome not in ('committed', 'failed'):
        raise ValueError('Attempt outcome must be committed or failed')
    return dict(search=reservation['search'], key=reservation['key'], job=job, kind=task['kind'],
                attempt=task['attempt'], reservation=reservation['digest'], outcome=outcome,
                cost=_cost(cost), receipt=_hash(receipt))


def _account(allocation, attempts, reservations):
    """Charge every attempt. Hold only the unfinished part of each live reservation."""
    history, active, protected = defaultdict(list), set(), defaultdict(int)
    spent, held, maps = [], [], set()
    fits, reserved_fits = 0, 0
    for r in sorted(attempts, key=lambda x: (x['key'], x['job'], x['attempt'])):
        prior = history[r['key'], r['job']]
        if (_positive(r['attempt']) != len(prior) + 1 or r['attempt'] > allocation['attempts']
                or r['outcome'] not in ('committed', 'failed') or not r['job']
                or r['kind'] not in (*PHASES, 'fit', 'map', 'inference', 'read', 'timing')
                or any(p['outcome'] == 'committed' or p['kind'] != r['kind'] for p in prior)):
            raise ValueError('Duplicate, missing, exhausted or stale attempt')
        _hash(r['receipt'])
        prior.append(r)
        spent.append(_cost(r['cost']))
        if r['kind'] == 'map':
            maps.add(r['key'])
        if r['outcome'] == 'committed':
            if r['kind'] == 'fit':
                fits += 1
            elif r['kind'] in PHASES:
                protected[r['kind']] += 1
    reserved_maps = set()
    for reservation in sorted(reservations, key=lambda r: r['key']):
        _verify(reservation)
        key = reservation['key']
        if key in active:
            raise ValueError('Duplicate comparison reservation')
        for job, task in reservation['tasks'].items():
            prior = history.get((key, job), [])
            if len(prior) >= task['attempt']:
                if prior[task['attempt']-1]['reservation'] != reservation['digest']:
                    raise ValueError('Attempt charged against another reservation')
                continue
            if len(prior) + 1 != task['attempt']:
                raise ValueError('Unbound retry')
            active.add(key)
            held.append(_cost(task['estimate']))
            reserved_fits += int(task['kind'] == 'fit')
            if task['kind'] == 'map':
                reserved_maps.add(key)
    # A completed protected fit releases its estimate inside this search only.
    remainder = {}
    for phase, total in allocation['fixed_fits'].items():
        n = total // len(GROUPS) - protected[phase]
        if n < 0:
            raise ValueError('Protected fit allowance exceeded')
        remainder[phase] = n
    released = _sum(_scale(allocation['protected'][p], n) for p, n in protected.items())
    used, reserved = _sum(spent), _sum(held)
    available = {k: allocation['share'][k] + released[k] - used[k] - reserved[k] for k in RESOURCES}
    available.update(fits=allocation['share']['fits'] - fits - reserved_fits,
                     map_only=allocation['share']['map_only'] - len(maps | reserved_maps))
    return history, maps, dict(spent=used, held=reserved, available=available, protected_remaining=remainder,
                               protected_released=released, protected_committed=dict(protected),
                               fits=fits, map_only=len(maps), attempts=len(attempts), active=sorted(active),
                               overrun={k: -v for k, v in available.items() if v < 0})


def _timings(timings):
    by_operation = defaultdict(list)
    seen = {}
    for sample in timings:
        source = _hash(sample['receipt'])
        if source in seen and seen[source] != sample:
            raise ValueError('Changed benchmark observation')
        seen[source] = sample
        _cost(sample['cost'])
        _seconds(sample['worker_seconds'])
        by_operation[_hash(sample['operation'])].append(sample)
    return {op: dict(estimate={k: max(r['cost'][k] for r in rows) for k in RESOURCES},
                     worker_seconds=max(r['worker_seconds'] for r in rows),
                     receipts=sorted({r['receipt'] for r in rows})) for op, rows in by_operation.items()}


def _jobs(brief):
    tasks, existing = {}, {}
    train = any(spec['kind'] == 'fit' for spec in brief['arms'].values())
    for arm, spec in sorted(brief['arms'].items()):
        for fold in sorted(brief['splits']):
            job = arm + '/' + fold
            if spec['kind'] == 'reuse':
                existing[job] = spec['receipts'][fold]
            else:
                kind = 'inference' if train and spec['kind'] == 'map' else spec['kind']
                if 'fields' in spec:
                    fields = spec['fields'][fold]
                    if fields:
                        tasks[job] = dict(kind=kind, arm=arm, fold=fold, operation=spec['operation'],
                                          units=len(fields), fields=fields)
                    continue
                tasks[job] = dict(kind=kind, arm=arm, fold=fold, operation=spec['operation'],
                                  units=spec['units'][fold] if 'units' in spec else 1)
    if not tasks:
        tasks['summary'] = dict(kind='read')
    return tasks, existing


def _prepare(brief, item, allocation, history, maps, measured, terminal):
    """Describe pending logical jobs without submitting an unpaired subset."""
    key = item['key']
    tasks, existing = _jobs(brief)
    exhausted = []
    for job in list(tasks):
        prior = history.get((key, job), [])
        if prior and prior[-1]['kind'] != tasks[job]['kind']:
            raise ValueError('Different logical job type for recorded attempt')
        if prior and prior[-1]['outcome'] == 'committed':
            existing[job] = prior[-1]['receipt']
            del tasks[job]
        elif len(prior) == allocation['attempts']:
            exhausted.append(job)
        else:
            tasks[job]['attempt'] = len(prior) + 1
    if terminal is not None:
        state = terminal['outcome']
        if state in ('accepted', 'rejected') and (tasks or terminal['jobs'] != existing):
            raise ValueError('Terminal finding lacks the complete matched result')
        return dict(state=state, receipt=terminal['receipt'], reason=terminal['reason'])
    if exhausted:
        return dict(state='exhausted', jobs=sorted(exhausted))
    if not tasks:
        return dict(state='awaiting_evaluation', jobs=existing)
    if item['waiting']:
        return dict(state='prerequisites', checks=sorted(k for k, v in brief['prerequisites'].items() if v == 'pending'))
    logical = dict(fits=sum(t['kind'] == 'fit' for t in tasks.values()),
                   map_only=int(key not in maps and any(t['kind'] == 'map' for t in tasks.values())))
    cold = sorted({v['operation'] for v in tasks.values() if 'operation' in v} - set(measured))
    if cold:
        operation = cold[0]
        job = 'timing/' + operation
        prior = history.get((key, job), [])
        if prior and prior[-1]['outcome'] == 'committed':
            return dict(state='awaiting_timing', operation=operation)
        if len(prior) == allocation['attempts']:
            return dict(state='exhausted', jobs=[job])
        limit = brief.get('probes', {}).get(operation)
        if limit is None:
            return dict(state='missing_probe_bound', operation=operation)
        fold, field = min((t['fold'],f) for t in tasks.values() if t.get('operation') == operation
                          for f in t.get('fields', MARKED) if MARKED[f]['group'] == t['fold'])
        known = [_scale(measured[t['operation']]['estimate'], t['units'])
                 for t in tasks.values() if t.get('operation') in measured]
        minimum = dict(_sum([*known, limit]), **logical)
        tasks = {job: dict(kind='timing', field=field, fold=fold, operation=operation, units=1,
                           estimate=limit, worker_seconds=limit['wall_seconds'], attempt=len(prior) + 1)}
    else:
        for task in tasks.values():
            if task['kind'] == 'read':
                task.update(estimate=_sum([]), worker_seconds=0)
                continue
            observation = measured[task['operation']]
            task.update(estimate=_scale(observation['estimate'], task['units']),
                        worker_seconds=observation['worker_seconds'] * task['units'],
                        timings=observation['receipts'])
    cost = _sum(t['estimate'] for t in tasks.values())
    cost.update(dict(fits=0, map_only=0) if cold else logical)
    request = _seal(search=brief['search'], action=item['id'], brief=item['brief'], key=key,
                    kind='timing' if cold else 'comparison', tasks=tasks, existing=existing, cost=cost,
                    worker_seconds=sum(t['worker_seconds'] for t in tasks.values()))
    return dict(state='ready', reservation=request, minimum=minimum if cold else cost)


def schedule(search, allocation, briefs, *, attempts=(), reservations=(), completed=(), timings=()):
    """Replay a private queue snapshot and propose at most one indivisible reservation."""
    _verify(allocation)
    if search not in GROUPS or allocation['groups'] != list(GROUPS):
        raise ValueError('Unknown study search')
    for records in (briefs, attempts, reservations, completed, timings):
        if any(r['search'] != search for r in records):
            raise ValueError('Foreign search history')
    if len({b['id'] for b in briefs}) != len(briefs):
        raise ValueError('Duplicate action ID')
    terminal = {}
    for row in completed:
        if (row['key'] in terminal or row['outcome'] not in ('accepted', 'rejected', 'retired', 'invalidated')
                or not row['reason']):
            raise ValueError('Unknown or duplicate terminal disposition')
        _hash(row['receipt'])
        terminal[_hash(row['key'])] = row
    history, maps, account = _account(allocation, attempts, reservations)
    measured = _timings(timings)
    decisions, ready, seen = {}, [], {}
    for brief in sorted(briefs, key=lambda b: b['id']):
        action = brief['id']
        try:
            item = _validate(search, brief, allocation['timeout'])
        except (KeyError, TypeError, ValueError) as error:
            decisions[action] = dict(state='invalid', reason=str(error))
            continue
        key = item['key']
        if key in seen:
            decisions[action] = dict(state='duplicate', original=seen[key], key=key)
            continue
        seen[key] = action
        if key in account['active']:
            if key in terminal:
                raise ValueError('Terminal contrast still holds live jobs')
            decisions[action] = dict(state='active', key=key)
            continue
        plan = _prepare(brief, item, allocation, history, maps, measured, terminal.get(key))
        if plan['state'] != 'ready':
            decisions[action] = dict(item, **plan)
            continue
        reservation = plan['reservation']
        shortage = _shortfall(plan['minimum'], account['available'])
        if shortage:
            decisions[action] = dict(item, state='unaffordable', cost=plan['minimum'], shortfall=shortage)
            continue
        priority = [int(not item['mandatory']), -len(item['separated']), -len(item['affected']),
                    reservation['worker_seconds'], action]
        decisions[action] = dict(item, state='ready', kind=reservation['kind'], cost=reservation['cost'],
                                 priority=priority)
        ready.append((priority, reservation))
    ready.sort(key=lambda x: x[0])
    states = {v['state'] for v in decisions.values()}
    selected = None
    if allocation['shortfall']:
        state, reason = 'blocked', 'protected_work_exceeds_capacity'
    elif account['overrun']:
        state, reason = 'blocked', 'local_resource_overrun'
    elif any(a['kind'] in ('confirmation', 'outer', 'locked') for a in attempts):
        state, reason = 'closed', 'selection_frozen'
    elif ready and len(account['active']) < allocation['concurrency']:
        state, reason, selected = 'reserve', 'highest_priority_affordable', ready[0][1]
    elif account['active'] or states & {'awaiting_evaluation', 'awaiting_timing'}:
        state, reason = 'wait', 'active_or_unpublished_work'
    elif 'unaffordable' in states:
        state, reason = 'closed', 'budget_limited'
    elif states & {'prerequisites', 'missing_probe_bound'}:
        state, reason = 'closed', 'missing_observation'
    elif states & {'exhausted', 'invalid', 'invalidated'}:
        state, reason = 'closed', 'unresolved_dependency'
    else:
        state, reason = 'closed', 'no_admissible_question'
    snapshot = {name: digest(sorted(map(digest, values))) for name, values in (
        ('briefs', briefs), ('attempts', attempts), ('reservations', reservations),
        ('completed', completed), ('timings', timings))}
    return _seal(search=search, state=state, reason=reason, allocation=allocation['digest'], snapshot=snapshot,
                 protected_shortfall=allocation['shortfall'], account=account, actions=decisions,
                 ranked=[r['action'] for _, r in ready], reservation=selected)


def replay(record, allocation, briefs, **history):
    """Rebuild a frozen decision without calling any worker or clock."""
    actual = schedule(record['search'], allocation, briefs, **history)
    if canonical(actual) != canonical(record):
        raise ValueError('Private schedule replay mismatch')
    return actual
