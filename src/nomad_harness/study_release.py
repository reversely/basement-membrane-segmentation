"""Reconstruct signed decisions and release matched outer comparisons only at the global barrier."""
import json
from . import (comparisons, fixed_board, study_actions, study_history, study_policy, study_program,
               study_queue, study_runtime, study_selection)
from .data import GROUPS, MARKED
from .research import digest
from .study_recipe import BASES
from .study_roles import Split,seal,verify


def _history(queue, search, choice):
    state = None
    count = 0
    compared = {}
    for outcome in study_history.prior(queue,search):
        name = outcome['comparison']
        change = study_history.load(queue,search,outcome['change'])
        count += 1
        if outcome['decision'] is not None and (choice is None or outcome['decision']!=digest(choice)):
            raise ValueError('Mismatch between selection and outcome')
        if 'baseline' in change:
            if state is not None:
                raise ValueError('Duplicate private benchmark')
            state = study_actions.initial(search,name,change['baseline'])
        if state is None:
            if not change.get('failed') or not choice or choice['state']!='blocked':
                raise ValueError('Missing development baseline')
            continue
        study_history.apply(state,change)
        if 'proposal' in change:
            row = change['proposal']
            verify(row)
            decision = study_policy.replay(row['decision'],queue.config['allocation'],row['briefs'],
                                            attempts=state['attempts'],completed=state['completed'],
                                            timings=state['timings'])
            if decision['state']=='reserve':
                found = [queue.authorization(r[0]) for r in queue.db.execute(
                    "SELECT id FROM comparisons WHERE search=? AND phase='adaptive'",(search,))]
                match, = [r for r in found if r['authorization']['proposal']==row['receipt']]
                if match['authorization']['reservation']!=decision['reservation']:
                    raise ValueError('Different operation from the reserved comparison')
                compared[decision['reservation']['digest']] = decision['reservation']['action']
            elif decision['state']!='closed':
                raise ValueError('No durable transition for a pending decision')
        state['attempts'].append(study_history.assessment_cost(queue,outcome))
    if choice and 'selection' in choice:
        frozen = state['confirmation']
        if choice['selection']['frozen']!=frozen['receipt']:
            raise ValueError('Selection replaced its initial ranking')
        study_selection.replay(choice)
    return dict(comparisons=count,reservations=len(compared),
                decision=digest(choice) if choice else None,
                outstanding=state['outstanding'] if state else [])


def _outer(queue, choices):
    names = {}
    for row in queue.db.execute("SELECT * FROM comparisons WHERE phase='outer' ORDER BY search"):
        if row['state']!='complete' or row['search'] in names:
            return None
        result = study_queue._record(row['outcome'],row['outcome_hash'])
        verify(result)
        if (result['comparison']!=row['id'] or result['search']!=row['search']
                or result['authorization']!=row['identity']):
            raise ValueError('Different outer authorization')
        study_history.load(queue,row['search'],result['change'])
        names[row['search']] = row['id']
    if set(names)!=set(GROUPS) or set(choices)!=set(GROUPS):
        return None
    barrier = digest(study_program.locks(queue))
    methods,unavailable,records = {},{},{}
    for search,name in names.items():
        choice = choices[search]
        if choice['state']=='locked':
            expected = study_selection.outer(choice)
            if (name!=expected['name'] or queue.authorization(name)!={k:v for k,v in expected.items() if k!='name'}):
                raise ValueError('Different locked deployment procedure')
            methods[search] = choice['selected']
        else:
            unavailable[search] = choice['reason']
        records[search] = {}
        for spec in queue.authorization(name)['jobs']:
            split = Split(**spec['split'])
            if split!=Split(search,search,'outer'):
                raise ValueError('Different outer fold')
            method = spec['method']
            key = study_queue.identity(split,method)
            job = queue.db.execute('SELECT state,receipt FROM jobs WHERE key=?',(key,)).fetchone()
            if job['state']=='blocked':
                if method in ('W',methods.get(search)):
                    unavailable[search] = 'Missing outer result for '+method
                continue
            product = queue.result(key,'evaluate')
            record = product['record']
            if (product['fitted']['barrier'] != barrier or record != json.loads(job['receipt'])
                    or record['source_digest']!=digest({k:spec[k] for k in ('method','procedure','build')})
                    or record['seed_offset']!=0 or record['train_fields']!=list(split.training)
                    or set(record['fields'])!={f for f in split.targets if f in MARKED}
                    or set(record['repeats'])!=set(split.targets)-set(MARKED)):
                raise ValueError('Unmatched outer product')
            for metrics in record['fields'].values():
                fixed_board.counts(metrics)
            records[search][method] = dict(fields=record['fields'],repeats=record['repeats'],
                                            threshold=record['threshold'],source=record['source_digest'],
                                            fit=record['fit'],receipt=product['receipt'],artifact=product['artifact_hash'])
    def compare(selection):
        before,after,groups = {},{},[]
        for s,m in selection.items():
            if m not in records[s] or 'W' not in records[s]:
                continue
            groups.append(s)
            before.update(records[s]['W']['fields'])
            after.update(records[s][m]['fields'])
        if not groups:
            return None
        return dict(groups=groups,estimate=comparisons.compare(before,after,groups),
                    fields={f:comparisons.effect(before[f],after[f]) for f in before})
    return seal(dict(methods=methods,missing=unavailable,fallbacks=sum(m=='W' for m in methods.values()),
                     observed=compare(methods),benchmarks={m:compare(dict.fromkeys(GROUPS,m)) for m in BASES},
                     records=records,locks=barrier))


def rebuild(queue):
    from .study_supervisor import _costs
    queue.audit()
    choices = study_program.decisions(queue)
    results = {s:_history(queue,s,choices.get(s)) for s in GROUPS}
    outcome = _outer(queue,choices) if set(choices)==set(GROUPS) else None
    return seal(dict(study=queue.root.name,manifest=digest(queue.config),searches=results,
                     outcome=outcome,usage=_costs(queue),
                     failures=[dict(r) for r in queue.db.execute(
                         "SELECT step,attempt,reason,usage FROM attempts WHERE state='failed' ORDER BY started")]))


def release(queue):
    if queue.db.execute("SELECT 1 FROM comparisons WHERE state!='complete'").fetchone():
        queue.ledger.set_state('blocked','Unfinished comparison at the release barrier')
        return 2
    result = rebuild(queue)
    if result['outcome'] is None:
        queue.ledger.set_state('blocked','Missing outer comparison or selection')
        return 2
    path = queue.root/'reports'/'study.json'
    if path.exists() and json.loads(path.read_text(encoding='utf-8'))!=result:
        raise ValueError('Refusing to replace an earlier study release')
    study_runtime.atomic(path,result)
    queue.ledger.event('study_release',dict(receipt=result['receipt'],outcome=result['outcome']['receipt']))
    queue.ledger.set_state('complete','Observed subset only' if result['outcome']['missing'] else 'All outer comparisons')
    print('Released',result['receipt'],flush=True)
    return 0


def replay(queue):
    from .study_supervisor import measured
    measured(queue.config)
    queue.db.execute('BEGIN')
    try:
        result = rebuild(queue)
        complete = queue.ledger.state()['state']=='complete'
        if complete:
            saved = json.loads((queue.root/'reports'/'study.json').read_text(encoding='utf-8'))
            if saved!=result or not result['outcome']:
                raise ValueError('Outer release replay differs from the published evidence')
        return dict(id=queue.root.name,complete=complete,receipt=result['receipt'] if complete else None,
                    decisions=sum(r['decision'] is not None for r in result['searches'].values()),
                    reservations=sum(r['reservations'] for r in result['searches'].values()))
    finally:
        queue.db.rollback()
