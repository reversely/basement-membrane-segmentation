"""Attached, single-writer controller for the five private development searches."""
from contextlib import closing, nullcontext
import json
import os
from pathlib import Path
import time

from . import (encoder, study_cache, study_dispatch, study_history, study_inspection, study_meter, study_policy,
               study_process, study_program, study_queue, study_runtime)
from .data import GROUPS
from .engine import root_for
from .ledger import Ledger, canonical
from .provenance import verify_runtime
from .research import digest
from .study_roles import Split, verify
from .supervision import lock_controller


def scientific_sources(backend):
    """Bind the procedures, triggers, evaluator and scientific policy independently of the UI."""
    directory = Path(__file__).parent
    entries = {p.stem for p in directory.glob('study_*.py')}
    if backend=='builtin':
        entries.discard('study_backend')
    entries.update(('candidate_build','comparisons','confirmation','contrast_probe','controls','encoder_triggers',
                    'evidence','finalist','fixed_board','grid_evaluation','grid_features','losses','map_evidence',
                    'mechanisms','native_triggers','operator_build','pitch_control','placement_triggers',
                    'repeats','research','review_policy','review_triggers','role_numeric','sampling','smoothing'))
    return {k:encoder.sha256(directory/(k+'.py')) for k in sorted(entries)}


def bind(config):
    config = study_meter.prepare(config)
    key,allocation = study_meter.allocation(config)
    if allocation['shortfall']:
        raise ValueError('Insufficient resources for protected work')
    return dict(config,scope='adaptive',study_sources=scientific_sources(config['agent_backend']),
                measurement=key,allocation=allocation)


def measured(config):
    original = {k:v for k,v in config.items() if k not in ('scope','study_sources','measurement','allocation')}
    verify_runtime(config['runtime'])
    if bind(original)!=config:
        raise ValueError('Different active study manifest, measurement or scientific implementation')
    profile = json.loads((study_meter.HOME/study_meter.identity(config)/'timing.json').read_text(encoding='utf-8'))
    verify(profile)
    if profile['receipt'] != config['measurement']:
        raise ValueError('Changed reservation evidence')
    return profile


def _log(queue, action, **data):
    row = dict(time=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),action=action,**data)
    line = canonical(row)
    with (queue.root/'supervisor.log').open('a',encoding='utf-8') as stream:
        stream.write(line+'\n')
    print(line,flush=True)


def _costs(queue):
    charges = {s:study_queue.empty_cost() for s in GROUPS}
    for search,usage in queue.db.execute("""SELECT c.search,a.usage FROM attempts a JOIN steps s ON s.id=a.step
                                         JOIN comparisons c ON c.id=s.comparison"""):
        charges[search] = study_history._sum(charges[search],json.loads(usage))
    for raw, in queue.db.execute("SELECT detail FROM events WHERE kind IN ('study_overhead','study_agent_cost')"):
        row = json.loads(raw)
        charges[row['search']] = study_history._sum(charges[row['search']],row['cost'])
    return charges


def remaining(queue, auth):
    """Protect subsequent confirmation and outer work and every other private search."""
    allocation = queue.config['allocation']
    phase,search = auth['phase'],auth['search']
    phases = ['inner']
    if phase in ('confirmation','outer'):
        phases.append('confirmation')
    if phase=='outer':
        phases.extend(['outer','locked'])
    spent = _costs(queue)
    out = {}
    for k in study_policy.RESOURCES:
        shared = allocation['limits'][k] - sum(row[k] for row in spent.values())
        scoped = (allocation['share'][k] + sum(allocation['reserved'][p][k] for p in phases)/len(GROUPS)
                  - spent[search][k])
        out[k] = min(shared,scoped)
    start = queue.db.execute('SELECT started FROM study').fetchone()[0]
    out['wall_seconds'] = min(out['wall_seconds'],allocation['limits']['wall_seconds']-(time.time()-start))
    out['storage_bytes'] = min(out['storage_bytes'],allocation['limits']['storage_bytes']-study_process.stored(queue.root))
    contract = auth['authorization']
    if contract['evaluator']=='clock':
        for k in out:
            out[k] = min(out[k],contract['reservation']['cost'][k])
    if any(v<0 for v in out.values()) or min(out[k] for k in ('wall_seconds','cpu_seconds','storage_bytes'))<=0:
        raise study_process.LimitExceeded('Resource limit reached '+str(out))
    return out


def _grant_count(queue, name, auth):
    count = sum(1+len(Split(**spec['split']).targets) for spec in auth['jobs'])
    count += sum(study_inspection.single_use(t) for t in auth['authorization'].get('batch',{}).values())
    for role,field in queue.db.execute("SELECT role,field FROM steps WHERE comparison=? AND state='committed'",(name,)):
        if role in ('fit','calibrate','infer') or (role=='inspect' and
                study_inspection.single_use(auth['authorization']['batch'][field])):
            count -= 1
    if count<0:
        raise ValueError('More numeric operations than authorized')
    return count


def _request(queue, lease, state, barrier):
    candidate = None
    if queue.config['agent_backend']=='codex':
        from . import study_backend
        candidate = study_backend.for_lease(queue.root,queue,lease)
    if lease['role']=='inspect':
        return study_inspection.inputs(queue,lease,state,candidate)
    return study_dispatch.request(queue,lease,candidate=candidate,locks=barrier)


def _assess(queue, lease, state, profile):
    prior = queue.db.execute('SELECT COALESCE(MAX(seq),0) FROM events').fetchone()[0]
    outcome,successors,decision = study_program.evaluate(queue,lease,state,queue.config['allocation'],profile)
    included = study_queue.empty_cost()
    for row, in queue.db.execute("SELECT detail FROM events WHERE seq>? AND kind='study_agent_cost'",(prior,)):
        data = json.loads(row)
        if data['comparison'] != lease['comparison']:
            raise ValueError('Foreign coding turn')
        for k,v in data['overlapping'].items():
            included[k] += v
    return outcome,dict(successors=successors,decision=decision),included


def _comparison(queue, name, profile):
    auth = queue.authorization(name)
    search,phase = auth['search'],auth['phase']
    before,start,cpu = study_process.stored(queue.root),time.monotonic(),time.process_time()
    barrier = study_program.locks(queue) if phase=='outer' else None
    state = (study_history.rebuild(queue,search) if phase in ('adaptive','confirmation') else dict(search=search))
    imported = study_cache.collect(queue,auth)
    needed = _grant_count(queue,name,auth)
    runtime = study_runtime.provision(queue.root,needed) if needed else nullcontext(iter(()))
    with runtime as grants:
        cost = study_history.usage(start,cpu,before,study_process.stored(queue.root))
        queue.ledger.event('study_overhead',dict(comparison=name,search=search,cost=cost,grants=needed,imports=imported))
        _log(queue,'comparison',name=name,phase=phase,search=search,isolated_calls=needed)
        while True:
            if queue.ledger.state()['state']!='running':
                return
            limits = remaining(queue,auth)
            lease = queue.lease()
            if not lease:
                if queue.ledger.state()['state']!='running':
                    return
                raise RuntimeError('No runnable work for '+name)
            if lease['comparison']!=name:
                raise RuntimeError('Unexpected comparison order')
            role = lease['role']
            _log(queue,'lease',step=lease['id'],attempt=lease['attempt'])
            before,start,cpu = study_process.stored(queue.root),time.monotonic(),time.process_time()
            try:
                if role=='assess':
                    result,kwargs,included = _assess(queue,lease,state,profile)
                    cost = study_history.usage(start,cpu,before,study_process.stored(queue.root))
                    cost = {k:max(0,v-included[k]) for k,v in cost.items()}
                    if any(cost[k]>limit for k,limit in limits.items()):
                        raise study_process.LimitExceeded('Assessment exceeded remaining study budget')
                    if not queue.commit(lease,result,cost,**kwargs):
                        raise RuntimeError('Assessment commit fenced out')
                    _log(queue,'assessed',name=name,failed=result['failed'],receipt=result['receipt'],
                         successors=[v['name'] for v in kwargs['successors']],
                         locked=kwargs['decision']['state'] if kwargs['decision'] else None)
                    return
                request = _request(queue,lease,state,barrier)
                numeric = role in ('fit','calibrate','infer') or (role=='inspect'
                                                               and study_inspection.single_use(request['task']))
                if role=='fit':
                    fitted = queue.db.execute("SELECT count(*) FROM steps WHERE role='fit' AND state='committed'").fetchone()[0]
                    if fitted>=queue.config['max_successful_fits']:
                        raise study_process.LimitExceeded('Successful fit limit exhausted')
                result = study_process.perform(queue,lease,request,runtime=next(grants) if numeric else None,
                                               limits=limits)
                _log(queue,'committed',step=lease['id'],receipt=result['receipt'])
            except BaseException as exc:
                if queue._matches(lease):
                    cost = study_history.usage(start,cpu,before,study_process.stored(queue.root))
                    queue.fail(lease,f'{type(exc).__name__}: {exc}'[:1700],cost)
                _log(queue,'failure',step=lease['id'],reason=str(exc)[:1400])
                if isinstance(exc,(study_process.LimitExceeded,study_process.Stopped,KeyboardInterrupt,SystemExit)):
                    raise
                if role=='assess':
                    raise
                # Close this grant set. A retry gets a fresh grant, including after a killed host.
                return


def _next(queue):
    row = queue.db.execute("""SELECT id FROM comparisons WHERE state IN ('running','assessing')
                            ORDER BY rowid LIMIT 1""").fetchone()
    return row[0] if row else None


def _run(queue, profile):
    study_process.reconcile(queue)
    study_runtime.recover(queue.root)
    queue.audit()
    queue.ledger.set_state('running')
    while queue.ledger.state()['state']=='running':
        if not study_program.start_next(queue,profile['receipt']):
            from .study_release import release
            return release(queue)
        name = _next(queue)
        _comparison(queue,name,profile)
    if queue.ledger.state()['state']=='pausing':
        queue.ledger.set_state('paused','Drained the active role')
    elif queue.ledger.state()['state']=='stopping':
        queue.ledger.set_state('stopped','Stopped by the operator')
    return 0


def run(study_id, config):
    root = root_for(study_id)
    root.mkdir(exist_ok=True,parents=True)
    with (root/'controller.lock').open('a+b') as lock, closing(Ledger(root/'ledger.sqlite')) as ledger:
        lock_controller(lock)
        profile = measured(config)
        ledger.init(study_id,config)
        queue = study_queue.Queue(ledger,config)
        if ledger.state()['state'] in ('complete','stopped','blocked'):
            _log(queue,'terminal',**ledger.state())
            return 0 if ledger.state()['state']=='complete' else 2
        study_runtime.atomic(root/'config.json',config)
        _log(queue,'controller',study=study_id,manifest=digest(config),measurement=profile['receipt'],pid=os.getpid())
        try:
            return _run(queue,profile)
        except study_process.Stopped:
            ledger.set_state('stopped','Stopped by the operator')
            return 0
        except study_process.LimitExceeded as exc:
            ledger.set_state('blocked',str(exc)[:800])
            raise
        except BaseException as exc:
            ledger.set_state('interrupted',f'{type(exc).__name__}: {exc}'[:800])
            raise
        finally:
            _log(queue,'controller exit',**ledger.state())
