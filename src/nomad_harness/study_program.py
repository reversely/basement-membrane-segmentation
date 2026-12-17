"""One deterministic private decision at a time, with no reading of another search's outcomes."""
import json
import time
from . import (study_actions, study_history, study_meter, study_policy, study_results, study_selection)
from .data import GROUPS
from .research import digest
from .study_roles import Split, seal, verify


def benchmark(config, search, measurement):
    return dict(name='benchmark-'+search,search=search,phase='inner',
                authorization=dict(evaluator='native',measurement=measurement),
                jobs=[spec for fold in GROUPS if fold!=search
                      for spec in study_meter.jobs(Split(search,fold),config)])


def decisions(queue):
    selected = {}
    for row in queue.ledger.decisions():
        record = json.loads(row['receipt'])
        if (record['search'] != row['search'] or record['state'] not in ('locked','blocked')
                or (record.get('selected') or '') != row['selected'] or record['reason'] != row['reason']):
            raise ValueError('Changed selection record')
        if 'selection' in record:
            study_selection.replay(record)
        else:
            verify(record)
            if record['state']!='blocked' or not record['failed']:
                raise ValueError('Expected evidence of an incomplete benchmark')
        selected[row['search']] = record
    return selected


def locks(queue):
    choices = decisions(queue)
    if set(choices)!=set(GROUPS):
        raise ValueError('Incomplete five-search selection')
    return {s:seal(dict(search=s,state=row['state'],selected=row.get('selected'),decision=digest(row)))
            for s,row in choices.items()}


def start_next(queue, measurement):
    """Advance scopes only after a durable lock. A restart arrives at the same next scope."""
    if queue.db.execute("SELECT 1 FROM comparisons WHERE state IN ('running','assessing')").fetchone():
        return True
    if queue.db.execute("SELECT 1 FROM comparisons WHERE state='blocked'").fetchone():
        return False
    selected = decisions(queue)
    for search in GROUPS:
        if search in selected:
            continue
        if queue.db.execute('SELECT 1 FROM comparisons WHERE search=?',(search,)).fetchone():
            return False
        return queue.admit(**benchmark(queue.config,search,measurement))
    if queue.db.execute("SELECT 1 FROM comparisons WHERE phase='outer'").fetchone():
        return False
    requests = []
    for search,record in selected.items():
        if record['state']=='locked':
            requests.append(study_selection.outer(record))
        else:
            # Fixed methods remain independently measurable even if selection was blocked.
            requests.append(dict(name='outer-'+search,search=search,phase='outer',
                                 authorization=dict(evaluator='outer',blocked=digest(record)),
                                 jobs=study_meter.jobs(Split(search,search,'outer'),queue.config)))
    with queue.db:
        queue.db.execute('BEGIN IMMEDIATE')
        for item in requests:
            queue._admit(**item)
    return True


def _confirmation(queue, name, state, blocked):
    frozen = state['confirmation']
    if not blocked:
        return study_selection.decide(frozen,queue,name)
    challenger = frozen['finalist']['ranking']['method']
    reasons = {}
    for failure in blocked:
        target = 'W' if failure['job'] and queue.spec(failure['job'])['method']=='W' else challenger
        reasons[target] = failure['reason']
    return study_selection.decide(frozen,blocked=reasons)


def _implement(queue, name, state, request, allocation, change, tasks):
    """Only an authenticated, scoped implementation can add a coding-backend arm."""
    from . import study_backend
    prior = {row['task'] for row in state['outstanding'] if 'task' in row}
    available = request['account']['available']
    for key,task in sorted(tasks.items()):
        if key in state['accepted'] or task['receipt'] in prior:
            continue
        if available['fits'] < task['fits'] or any(available[k]<=0 for k in (
                'cpu_seconds','wall_seconds','storage_bytes','agent_tokens')):
            entry = dict(task=task['receipt'],reason='Insufficient implementation or matched-fit budget')
            state['outstanding'].append(entry)
            change.setdefault('outstanding',[]).append(entry)
            continue
        # Leave enough capacity for the paired training turns. A successful
        # implementation must still secure all eight fits through the numeric policy.
        remaining = {k:available[k]-task['fits']*allocation['protected']['inner'][k]
                     for k in ('cpu_seconds','wall_seconds','storage_bytes','agent_tokens')}
        if min(remaining.values()) <= 0:
            entry = dict(task=task['receipt'],reason='No capacity beyond matched training reserve')
            state['outstanding'].append(entry)
            change.setdefault('outstanding',[]).append(entry)
            continue
        remaining.update(fits=task['fits'])
        remaining['wall_seconds'] = min(remaining['wall_seconds'],allocation['timeout'])
        def log(kind, values):
            queue.ledger.event('study_implementation',dict(search=state['search'],task=task['receipt'],
                                                            event=kind,values=values))
        started,cpu = time.monotonic(),time.process_time()
        result = study_backend.turn(queue.config,queue.root,task,reservation=remaining,on_event=log)
        verify(result)
        measured = result['usage']
        queue.ledger.event('study_agent_cost',dict(search=state['search'],task=task['receipt'],
            result=result['receipt'],cost=measured,comparison=name,
            overlapping=dict(wall_seconds=min(measured['wall_seconds'],time.monotonic()-started),
                             cpu_seconds=min(measured['cpu_seconds'],time.process_time()-cpu))))
        charge = dict(search=state['search'],key=task['receipt'],job='implement/'+key,kind='read',
                      outcome='committed' if result['accepted'] else 'failed',receipt=result['receipt'],
                      reservation=digest(remaining),attempt=1,cost=result['usage'])
        change['attempts'].append(charge)
        state['attempts'].append(charge)
        change.setdefault('implementations',[]).append(result)
        if result['accepted']:
            state['accepted'][key] = result['accepted']
            change.setdefault('update',{}).setdefault('accepted',{})[key] = result['accepted']
        else:
            entry = dict(task=task['receipt'],reason=result['reason'],result=result['receipt'])
            state['outstanding'].append(entry)
            change.setdefault('outstanding',[]).append(entry)
        return True
    return False


def _plan(queue, name, state, change, allocation, profile):
    while True:
        proposal,plans,tasks = study_actions.choose(queue.config,state,allocation,profile)
        decision = proposal['decision']
        if decision['state'] in ('wait','blocked'):
            raise RuntimeError('Decision cannot be issued: '+decision['reason'])
        if any(v['state']=='invalid' for v in decision['actions'].values()):
            raise ValueError('Invalid scientific brief: '+str({k:v['reason'] for k,v in decision['actions'].items()
                                                            if v['state']=='invalid'}))
        if decision['state']=='reserve':
            change['proposal'] = proposal
            return [study_actions.admit(proposal,plans)],None
        if queue.config['agent_backend']!='codex' or not _implement(queue,name,state,decision,allocation,change,tasks):
            break
    change['proposal'] = proposal
    limited = decision['reason']=='budget_limited'
    frozen = study_selection.plan(queue,state,budget_limited=limited)
    change.setdefault('update',{})['confirmation'] = frozen
    confirmation = study_selection.confirmation(frozen)
    if confirmation:
        return [confirmation],None
    return [],study_selection.decide(frozen)


def evaluate(queue, lease, state, allocation, profile):
    """The only path from an assessment lease to a successor or an immutable choice."""
    name = lease['comparison']
    auth = queue.authorization(name)
    search = auth['search']
    if lease['role']!='assess' or not queue._matches(lease) or state['search']!=search:
        raise ValueError('Unowned assessment')
    blocked = study_results.failures(queue,name)
    phase = auth['phase']
    decision,successors = None,[]
    if phase=='outer':
        change = dict(attempts=study_history.protected(queue,name,phase),failed=blocked)
    elif phase=='confirmation':
        decision = _confirmation(queue,name,state,blocked)
        change = dict(attempts=study_history.protected(queue,name,phase),failed=blocked)
    elif phase=='inner' and blocked:
        change = dict(attempts=study_history.protected(queue,name,phase),failed=blocked)
        decision = seal(dict(search=search,state='blocked',reason='Incomplete native comparison',
                             selected=None,failed=blocked,authorization=digest(auth)))
    else:
        if phase=='inner':
            state,change = study_results.baseline(queue,name)
        elif phase=='adaptive':
            change = study_results.adaptive(queue,name,state,profile,blocked)
        else:
            raise ValueError('Unknown private comparison')
        study_history.apply(state,change)
        successors,decision = _plan(queue,name,state,change,allocation,profile)
    if decision and decision['state'] not in ('locked','blocked'):
        raise RuntimeError('Selection requires review: '+decision['reason'])
    outcome = seal(dict(comparison=name,search=search,authorization=digest(auth),
                        change=study_history.persist(queue,search,change),failed=len(blocked),
                        decision=digest(decision) if decision else None,successors=[digest(r) for r in successors]))
    return outcome,successors,decision
