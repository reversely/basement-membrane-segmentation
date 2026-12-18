"""Private B and D proposals. Only the supervisor may reserve or dispatch work."""
import json

from . import (candidate_build, encoder_triggers, finalist, mechanisms, native_triggers,
               operator_build, study_build, study_evidence, study_queue)
from .data import GROUPS, MARKED
from .research import AgentSession, digest
from .study_recipe import BASES, BRIGHTNESS, Procedure
from .study_roles import Split, seal, verify


def _signature(method, build):
    return digest(dict(method=method, procedure=Procedure(method).record(), build=build))


def _decision(search, diagnostics, native, build):
    """Bind the released trigger table to the scored benchmarks and replay its decisions."""
    verify(diagnostics)
    folds = encoder_triggers._scope(search)
    decision = diagnostics['native']
    if (diagnostics['search'] != search or diagnostics['implementation'] != study_evidence._source()
            or diagnostics['sources']['native'] != digest(native)
            or set(native) != {study_queue.identity(Split(search, g), m) for g in folds for m in BASES}):
        raise ValueError('Different private search, evaluator or benchmark receipts')
    for rows in (diagnostics['sources']['fields'], diagnostics['routes'],
                 *(diagnostics[k]['fields'] for k in ('mechanisms', 'losses', 'controls'))):
        encoder_triggers._complete(folds, rows)
    fields = decision['fields']
    names = sorted(f for group in folds.values() for f in group)
    if sorted(fields) != names:
        raise ValueError('Incomplete native diagnostics')
    for g, targets in folds.items():
        for m in BASES:
            record = native[study_queue.identity(Split(search, g), m)]
            fit = finalist._fold(record, search, g, m, 0)
            # Original inner01 archives predate procedure hashes. Prospective products carry both.
            if ('search' in record or 'source_digest' in record) and fit['source_digest'] != _signature(m, build):
                raise ValueError('Changed benchmark build')
            for f in targets:
                row = fields[f]
                if (row['fold'] != g or row['fits'][m] != fit['receipt_digest']
                        or row['coordinates'] != fit['coordinates']
                        or row['methods'][m] != diagnostics['mechanisms']['fields'][g][f][m]
                        or row['scores'][m] != row['methods'][m]['score_hash']
                        or row['routes'] != diagnostics['routes'][g][f]):
                    raise ValueError('Different native parent, coordinates or scores')
    sources = dict(native=digest(native), sites=names, routes=digest({f: fields[f]['routes'] for f in names}),
                   audit=digest({f: fields[f]['audit'] for f in names}),
                   **{k: digest(diagnostics[k]) for k in ('mechanisms', 'losses', 'controls')})
    replay = native_triggers._decision(search, folds, fields, [(a, b, a) for a, b in mechanisms.PAIRS],
                                       sources, raw=True)
    if replay != decision:
        raise ValueError('Native authorization differs from the measured regional decisions')
    return decision


def _id(search, trigger):
    return '-'.join(('native', search, trigger['family'], trigger['id']))


def _task(decision, trigger, build):
    """Keep original fold identities private until the controller issues aliases."""
    observation = dict(support={}, rank_loss={})
    for proof in trigger['support']:
        for g in proof['regions']:
            cause, pair = proof['cause'], proof['comparison']
            observation['support'].setdefault(g, []).append(dict(cause=cause, comparison=pair))
            if cause in ('recall_rank', 'faint_rank'):
                row = decision['comparisons'][pair]['regions'][g]
                fraction = row[cause.split('_')[0]]['rank_fraction']
                observation['rank_loss'].setdefault(g, []).append(
                    dict(comparison=pair, cause=cause, fraction=fraction))
    search = decision['search']
    return seal(dict(id=_id(search, trigger), search=search, trigger=trigger['id'], source=build,
                     observation=observation, **{k: trigger[k] for k in ('parent', 'arms', 'folds', 'fits')}))


def assignment(task, scope, splits):
    """Construct the private binding and agent brief. The controller owns aliases and budget."""
    verify(task)
    identifiers = [scope, *splits]
    if (sorted(splits.values()) != task['folds'] or len(set(identifiers)) != len(identifiers)
            or any(not isinstance(v, str) or not v.isalnum() or any(x in v for x in (*GROUPS, *MARKED))
                   for v in identifiers)):
        raise ValueError('Incomplete, repeated or exposed private aliases')
    if (task['parent'] not in native_triggers.WIDE or Procedure(task['parent']).branch != 'W'
            or [Procedure(m).branch for m in task['arms']] != list(BRIGHTNESS)
            or task['source'] != study_build.identity(study_build.package())):
        raise ValueError('Unsupported candidate parent or implementation')
    # The isolated operator changes only W's extra channel. The encoder stays outside the grant.
    brief = operator_build.physical_brief(sorted(splits), scope + '-observation')
    evidence = {k: {alias: rows[g] for alias, g in splits.items() if g in rows}
                for k, rows in task['observation'].items()}
    binding = dict(id=scope + '-B-' + task['receipt'], search=task['search'], scope=scope, splits=splits,
                   task=task['receipt'], evidence=evidence, hypothesis=digest(brief))
    return binding, brief


def _read_source(store, binding, brief):
    """Check the accepted revision and all per-split source grants without importing a candidate."""
    identifier, scope = binding['id'], binding['scope']
    row = store.db.execute("""
        SELECT b.payload, b.state, b.search, b.revision, s.validation FROM briefs b
        JOIN submissions s ON s.brief=b.id AND s.revision=b.revision WHERE b.id=?
    """, (identifier,)).fetchone()
    if (not row or row['state'] != 'accepted' or row['search'] != scope
            or json.loads(row['payload']) != brief or digest(brief) != binding['hypothesis']
            or AgentSession(store, scope).inspect(brief['evidence_ids'][0])['evidence'] != binding['evidence']):
        raise ValueError('Missing or different accepted implementation')
    revision, validation = row['revision'], json.loads(row['validation'])
    expected = digest(dict(runner=candidate_build.CONTRACT, terms=brief['contract']))
    if (validation['passed'] is not True or validation['stage'] != 'verified'
            or validation['revision'] != revision or validation['contract_digest'] != expected
            or validation['sources']['parent'] != brief['parent_hash']):
        raise ValueError('Different trusted build validation')
    usage = [json.loads(r[0]) for r in store.db.execute(
        "SELECT payload FROM history WHERE search=? AND kind='agent_usage'", (scope,))]
    backends = {r['backend'] for r in usage if r['brief'] == identifier}
    if len(backends) != 1 or not backends <= {'builtin', 'codex'}:
        raise ValueError('Unverified implementation backend')
    grants = {}
    for branch, role in brief['implementations'].items():
        jobs = {g: f'{identifier}/{branch}/{alias}' for alias, g in binding['splits'].items()}
        source = validation['sources'][role]
        for key in jobs.values():
            files = store.fit_source(key)
            if digest(files) != source:
                raise ValueError('Unverified or split-dependent candidate source')
        grants[branch] = dict(jobs=jobs, source=source, build=study_build.identity(study_build.package(files)))
    return dict(id=identifier, backend=next(iter(backends)), revision=revision, grants=grants,
                validation=digest(validation), hypothesis=binding['hypothesis'])


def accepted_source(task, store, binding):
    """Return the controller-owned accepted[task['id']] entry, without executable text."""
    expected, brief = assignment(task, binding['scope'], binding['splits'])
    if any(binding.get(k) != v for k, v in expected.items()):
        raise ValueError('Different implementation task or split assignment')
    return seal(dict(task=task['receipt'], **_read_source(store, binding, brief)))


def candidate(plan, arm, fold, store):
    """Resolve an approved grant at dispatch time. Built-in recipes require no source grant."""
    verify(plan)
    if arm not in plan['arms'] or fold not in plan['folds']:
        raise ValueError('Unregistered arm or fold')
    implementation = plan['implementation']
    if implementation is None:
        return None
    verify(implementation)
    grant = implementation['grants'][Procedure(arm).branch]
    files = store.fit_source(grant['jobs'][fold])
    if (digest(files) != grant['source'] or plan['revisions'][arm] != implementation['revision']
            or study_build.identity(study_build.package(files)) != plan['builds'][arm]):
        raise ValueError('Changed accepted candidate')
    return files


def _question(stage):
    if stage == 'brightness':
        return ('Greater native faint reach and a smaller half-contrast penalty than global scaling',
                dict(local='Higher faint reach with less loss after contrast is halved',
                     alternative='A gain only after the edit is transformation-specific'))
    if stage == 'remove_500':
        return ('Route preference and 2% recovery after removing 500 nm moments',
                dict(mixing='Route preference rises and recovery falls in the same region',
                     alternative='No paired gain in route preference and loss of recovery'))
    if stage == 'orientations':
        return ('preference_high_bend',
                dict(orientation='along_beats_transverse_on_bends',
                     footprint='both_improve_over_W_without_directional_advantage',
                     unresolved='inconsistent_or_missing_effect'))
    raise ValueError('Unsupported native intervention')


def _comparison(search, trigger, native, diagnostics, build, implementation, probes, prior):
    identifier = _id(search, trigger)
    parent, arms, folds = trigger['parent'], trigger['arms'], trigger['folds']
    controls = list(dict.fromkeys([parent, 'W']))
    control_jobs = {m: {g: study_queue.identity(Split(search, g), m) for g in folds} for m in controls}
    receipts = {m: {g: native[key]['receipt_digest'] for g, key in rows.items()}
                for m, rows in control_jobs.items()}
    procedures = {m: Procedure(m).record() for m in [*arms, *controls]}
    reference = digest(dict(procedure=procedures[parent], jobs=control_jobs[parent],
                            receipts=receipts[parent]))
    builds = {m: build for m in arms}
    revisions = {m: None for m in arms}
    if implementation:
        for m in arms:
            grant = implementation['grants'][Procedure(m).branch]
            if sorted(grant['jobs']) != folds:
                raise ValueError('Incomplete accepted split grants')
            builds[m], revisions[m] = grant['build'], implementation['revision']
    operations = {m: _signature(m, builds[m]) for m in arms}
    specs = {m: dict(kind='fit', operation=op) for m, op in operations.items()}
    specs.update({m: dict(kind='reuse', receipts=rows) for m, rows in receipts.items()})
    pairs = ([arms] if len(arms) == 2 else []) + [[m, c] for m in arms for c in controls]
    check, predictions = _question(trigger['stage'])
    inputs = dict(benchmark=diagnostics['sources']['native'], evaluator=digest(diagnostics['implementation']),
                  controls=digest(receipts), source=build)
    if prior:
        inputs['removal'] = prior
    brief = dict(id=identifier, search=search, family=trigger['family'], parent=parent,
                 reference=reference, inputs=inputs, evidence=trigger['id'],
                 primary='whole_field_dice', mechanism_check=check, predictions=predictions,
                 compatible=sorted(predictions), support=trigger['support'], splits=folds,
                 changes=[trigger['family']], mandatory=False, arms=specs, comparisons=pairs,
                 prerequisites={'removal_tradeoff': 'passed'} if prior else {},
                 probes={op: probes[op] for op in operations.values() if op in probes})
    plan = seal(dict(id=identifier, search=search, family=trigger['family'], trigger=trigger['id'],
                     stage=trigger['stage'], parent=parent, arms=arms, folds=folds, fits=trigger['fits'],
                     controls=controls, control_jobs=control_jobs, control_receipts=receipts,
                     reference=reference, parent_receipts=receipts[parent], procedures=procedures, operations=operations,
                     builds=builds, revisions=revisions, implementation=implementation, prior=prior,
                     comparisons=pairs, matched_control=arms[1] if len(arms) == 2 else None,
                     required_probe='frozen_half_contrast' if trigger['family'] == 'B' else None,
                     brief=digest(brief)))
    return brief, plan


def _removal(decision, trigger, result, native, build):
    """Require the original parent and benchmark receipts, even when the parent is W+E."""
    report, records = result['assessment'], result['native']
    ablated, = trigger['arms']
    controls = {trigger['parent'], 'W'}
    if (report['plan'].get('authorization') != trigger['id']
            or report['plan']['candidate'] != ablated or set(report['plan']['comparators']) != controls):
        raise ValueError('Different removal authorization')
    for g in trigger['folds']:
        for m in controls:
            key = study_queue.identity(Split(decision['search'], g), m)
            if records.get(key) != native[key]:
                raise ValueError('Changed removal control')
        key = study_queue.identity(Split(decision['search'], g, 'adaptive'), ablated)
        baseline = native[study_queue.identity(Split(decision['search'], g), trigger['parent'])]
        if (key not in records or records[key].get('source_digest') != _signature(ablated, build)
                or records[key]['runtime_digest'] != baseline['runtime_digest']):
            raise ValueError('Missing verified removal build')
    result = native_triggers.removal(decision, report, native=records)
    if any(row['scores'][m] != decision['fields'][f]['scores'][m]
           for f, row in result['fields'].items() for m in controls):
        raise ValueError('Changed removal control score')
    return result


def proposals(search, diagnostics, *, native, backend='builtin', accepted=None, probes=None, removals=None):
    """Translate one released private diagnostic into policy briefs, never reservations.

    accepted and removals are keyed by comparison ID. probes maps operation digests to
    controller-supplied resource limits. No bound is inferred when one is absent.
    """
    if backend not in ('builtin', 'codex'):
        raise ValueError('Unknown implementation backend')
    accepted, probes, removals = accepted or {}, probes or {}, removals or {}
    build = study_build.identity(study_build.package())
    decision = _decision(search, diagnostics, native, build)
    briefs, plans, tasks, excluded, pending, assessed = [], {}, {}, [], [], {}

    def collect(record, prior=None):
        for label in ('probes', 'inapplicable', 'repair'):
            for finding in record[label]:
                if finding.get('family') != 'G':
                    excluded.append(dict(reason=label, finding=finding, source=record['digest']))
        pending.extend(dict(finding, source=record['digest']) for finding in record['pending'])
        for trigger in record['training']:
            identifier = _id(search, trigger)
            stage = trigger['stage']
            if (stage == 'orientations') != bool(prior):
                raise ValueError('Missing or foreign removal evidence')
            if trigger['parent'] not in native_triggers.WIDE:
                excluded.append(dict(reason='unsupported_native_parent', finding=trigger, source=record['digest']))
                continue
            if stage == 'remove_500' and identifier in removals:
                result = _removal(record, trigger, removals[identifier], native, build)
                assessed[identifier] = result
                collect(result, result['digest'])
                continue
            implementation = None
            if stage == 'brightness':
                task = tasks[identifier] = _task(record, trigger, build)
                if identifier in accepted:
                    implementation = accepted[identifier]
                    if not isinstance(implementation, dict):
                        raise ValueError('Expected a verified implementation receipt')
                    verify(implementation)
                    if implementation['task'] != task['receipt'] or implementation['backend'] != backend:
                        raise ValueError('Foreign accepted implementation or backend')
                elif backend == 'codex':
                    pending.append(dict(id=identifier, task=task['receipt'], required='accepted_implementation'))
                    continue
            brief, plan = _comparison(search, trigger, native, diagnostics, build, implementation, probes, prior)
            plans[identifier] = plan
            briefs.append(brief)
            if stage == 'remove_500':
                pending.append(dict(id=identifier, required='removal_tradeoff', trigger=trigger['id']))

    collect(decision)
    if set(accepted) - tasks.keys() or set(removals) - assessed.keys():
        raise ValueError('Foreign or unsupported candidate or removal')
    return seal(dict(search=search, diagnostics=diagnostics['receipt'], native=decision['digest'],
                     backend=backend, briefs=briefs, plans=plans, tasks=tasks, pending=pending,
                     excluded=excluded, removals=assessed))


def jobs(plan):
    """Build the new fit specs only. Admission still requires a complete policy reservation."""
    verify(plan)
    return [study_queue.procedure(Split(plan['search'], g, 'adaptive'), arm,
                                  Procedure(**plan['procedures'][arm]), plan['builds'][arm],
                                  revision=plan['revisions'][arm])
            for g in plan['folds'] for arm in plan['arms']]
