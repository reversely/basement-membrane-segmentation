"""Controller transitions from completed decisions to matched, finite jobs."""
import time
import subprocess
import sys

from . import (continuation_cycle, desk, five_policy, fusion_cycle, implementation_cycle, loss_cycle, matrix_cycle,
               objective_cycle, prompt_cycle, reference_cycle, refinement_cycle, repeat_trial, score_review, spatial_cycle,
               specificity_cycle, transfer_cycle)
from .cycle import Cycle, PLANS, SCOPES, pin
from .data import ROOT
from .trial_control import PUBLIC, digest, read, slug


def freeze_text(path,body):
    if path.exists():
        if path.read_text(encoding='utf-8')!=body:
            raise ValueError('Registered text changed '+str(path))
    else:
        with path.open('x',encoding='utf-8',newline='\n') as f:
            f.write(body)


def decision(cycle,parent):
    result = read(cycle.public/'decisions'/(parent+'.json'))
    plan,measured = score_review.outcome(parent)
    if (cycle.state['decisions'][parent]!=digest(result) or result['trial']!=parent
            or result['controller']!=cycle.identity or result['registration']!=digest(plan)
            or result['outcome']!=measured['result_digest']):
        raise ValueError('Unbound successor decision for '+parent)
    packet,pointers = score_review.packet(parent,result['history'],result['options'])
    verified = score_review.validate(packet,pointers,result['decision'])
    if verified!=result['evidence']:
        raise ValueError('Changed investigator evidence')
    return result


def repeat(cycle,parent,record):
    previous,prior = score_review.outcome(parent)
    d = previous['design']
    policy = cycle.plan['policy']
    if (not prior['results']['prediction_met'] or d['seed_offset'] or d['operator'] not in policy['replicate']):
        raise ValueError('The comparison is ineligible for a repeat')
    name = slug(parent+'-repeat')
    design = dict(d,proposal=name,repeat_of=parent,decision=digest(record),
                  seed_offset=policy['second_draw'],cycle=cycle.name)
    fits = design['limits']['max_fits']
    if cycle.used['fits']+fits>cycle.limits['additional_fits']:
        raise RuntimeError('Insufficient remaining fits to cover both arms')
    folder = PUBLIC/name
    pin(folder/'design.json',design)
    text = (PUBLIC/parent/'protocol.md').read_text(encoding='utf-8')
    # Preserve the original as an immutable source. Name exactly the authorized difference.
    lines = ['# Independent training draw for '+parent,'',
             f"[Original protocol](../{parent}/protocol.md) · [Original scores](../{parent}/results.json) · "
             f"[Decision](../../cycles/{cycle.name}/decisions/{parent}.json)",'',
             '## Why repeat it?','',record['decision']['rationale'],'',
             '## Locked comparison','',
             f"Apply the original design to the same images, excluding {d['search']}. "
             f"Change only the training-coordinate draw to the numeric field seed plus {design['seed_offset']}. "
             'Use the corresponding archived parent maps and cutoffs. Recompute training-dependent weights '
             'on those rows. Keep the same rules for calibration, validation, averaging and acceptance. '
             'The new draw measures sensitivity to training coordinates on already studied fields.','',
             '## What to inspect','',record['decision']['next_experiment'],'',
             '## Decision criterion','',score_review.reading(previous)[0]['reject'],'',
             'The original registered endpoints and controls decide support. Field-level observations '
             'explain a failure or motivate another study. They cannot change that decision.','',
             'Original protocol digest '+previous['protocol']+'.','']
    if digest(text)!=previous['protocol']:
        raise ValueError('Changed parent protocol')
    freeze_text(folder/'protocol.md','\n'.join(lines))
    repeat_trial.run(name,'register')
    return name,fits


def enqueue_successor(cycle,parent):
    record = decision(cycle,parent)
    action = record['decision']['action']
    if action=='replicate':
        name,fits = repeat(cycle,parent,record)
    elif action=='research':
        from .cycle_literature import investigate
        name,fits = investigate(cycle,parent,record)
    elif action=='close':
        name,fits = None,0
    else:
        raise ValueError('No registered successor transition')
    if name:
        if name in cycle.state['trials']:
            raise ValueError('Duplicate successor '+name)
        cycle.state['trials'][name] = digest(read(PUBLIC/name/'registration.json'))
        cycle.used['fits'] += fits
    cycle.state['successors'][parent] = name
    cycle.log('transition',parent=parent,action=action,successor=name,additional_fits=fits)


def active_trials(*, include_studies=False):
    """Count each numeric run once. Trial IDs cannot contain a slash."""
    rows = [r for r in desk.command_history(progress=False) if r['status'] in ('running','starting')]
    trials = {r['trial_id'] for r in rows if r.get('trial_id')}
    if include_studies:
        trials.update('study/'+r['study_id'] for r in rows if r.get('study_id'))
    return trials


_exported_edition = None


def publish(cycle,*,retry_failed=False):
    """Only the controller writes generated pages. A failed export does not invalidate a fit."""
    global _exported_edition
    from .research_map import publication_version
    state = cycle.state
    allowed = ('decisions','successors',*SCOPES,'proposals','errors','trials','paired','localization',
               'readouts','recognition','evidence','sources','source_error','prerequisite','pairing')
    public = {k:state[k] for k in allowed if k in state}
    released = {f.parent.name:f.stat().st_mtime_ns for f in PUBLIC.glob('*/results.json')}
    version = digest(dict(study=public,results=released))
    if state.get('published')==version or (
            not retry_failed and state.get('publication_error',{}).get('version')==version):
        return
    try:
        # Every child publishes the *same* complete journal. Share a successful
        # export only while all its source files are unchanged. A release that
        # arrives during rendering invalidates the cache for the next child.
        edition = publication_version()
        reuse = edition==_exported_edition and not retry_failed
        if not reuse:
            subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts'/'publish_research.py')],
                           cwd=ROOT,timeout=90,check=True)
            _exported_edition = edition if publication_version()==edition else None
        state['published'] = version
        state.pop('publication_error',None)
        cycle.log('journal current' if reuse else 'journal published',releases=len(released))
    except (OSError,subprocess.SubprocessError) as error:
        state['publication_error'] = dict(version=version,reason=str(error))
        cycle.log('publication blocked',reason=str(error))


def targets(cycle):
    """Dispatch and completion must use the same ordered set of funded registrations."""
    result = {}
    for owner in (objective_cycle,transfer_cycle,spatial_cycle,matrix_cycle,five_policy,None,
                  continuation_cycle,loss_cycle,specificity_cycle,prompt_cycle,refinement_cycle,fusion_cycle):
        jobs = owner.pending(cycle) if owner is not None else cycle.state['trials']
        for name,identity in jobs.items():
            if result.setdefault(name,identity)!=identity:
                raise ValueError('Conflicting registrations for '+name)
    return result


def dispatch(cycle,running,*,only=None):
    room = cycle.limits['active_trials']-len(running)
    state = cycle.state
    admitted = targets(cycle) if only is None else only
    pending = {name:identity for name,identity in admitted.items()
               if name not in running and name not in state['errors'] and name not in state['decisions']
               and not (PUBLIC/name/'results.json').exists()}
    # Record the actual admission order independently of active numeric ledgers.
    queue = dict(list(pending.items())[max(0,room):])
    if state.get('numeric_queue',{})!=queue:
        state['numeric_queue'] = queue
        cycle.log('capacity queue',trials=list(queue),occupied=len(running),limit=cycle.limits['active_trials'])
    if room<=0:
        return
    for name,expected in pending.items():
        if (name in state['errors'] or name in running or (PUBLIC/name/'results.json').exists()
                or name in state['decisions']):
            continue
        if expected!=digest(read(PUBLIC/name/'registration.json')):
            raise ValueError('Changed pending registration for '+name)
        attempts = state['dispatches'].get(name,0)
        if attempts>=cycle.limits['dispatch_attempts']:
            state['errors'][name] = 'Numeric dispatch allowance exhausted'
            cycle.log('blocked trial',trial=name)
            continue
        state['dispatches'][name] = attempts+1
        cycle.log('dispatch',trial=name,attempt=attempts+1)
        if desk.dispatch(['trial','--id',name,'execute'],wait=False):
            cycle.log('trial command failed',trial=name)
            continue
        room -= 1
        if room==0:
            return


def completed_parent(cycle):
    """A finished allocation can still supervise independently funded child studies."""
    state = cycle.state
    closed = next((row for row in reversed(state['events']) if row['event']=='complete'), None)
    if (not closed or closed.get('errors')!={} or closed.get('used')!=cycle.used
            or state['errors'] or any(state.get(scope,{}).get('errors') for scope in SCOPES)
            or state.get('agent') or state.get('publication_error') or cycle.ready()):
        return False
    settled = state.get('successors',{})
    if set(state['decisions'])!=set(settled) or loss_cycle.waiting_decode(cycle):
        return False
    return set(targets(cycle))<=settled.keys()


def advance(cycle,*,resume=False):
    """One workspace lock and investigator slot across independently funded questions."""
    from . import directional_cycle, frontier_cycle, replication_cycle
    from interplane import capacity_review, evidence_cycle, paired_cycle, prerequisite_cycle, serial_cycle, successor
    from interplane import route_review, spatial_cycle as residual
    owners = {m.design.KIND:m for m in (replication_cycle,directional_cycle,frontier_cycle,
                                        serial_cycle,evidence_cycle,prerequisite_cycle,paired_cycle,residual)}
    owners[capacity_review.KIND] = capacity_review
    owners[route_review.KIND] = route_review
    own = owners.get(cycle.plan['policy'].get('kind'))
    if resume and cycle.state.get('publication_error'):
        publish(cycle,retry_failed=True)
    if own:
        while own.step(cycle):
            time.sleep(3)
        successor.review_completed(cycle,resume=resume)
        return
    plans = []
    for path in sorted(PLANS.glob('*/plan.json')):
        plan = read(path)
        policy = plan['policy']
        if policy.get('predecessor') == cycle.name and policy.get('kind') in owners:
            plans.append((plan,owners[policy['kind']]))
    children = {}

    def step_children():
        pending = False
        ready = []
        for plan,owner in plans:
            name = plan['id']
            if (cycle.local/'pause').exists():
                if name in children and children[name].state['status']=='running':
                    children[name].status('paused',reason='Workspace admission paused')
                continue
            if name not in children:
                if not all((PUBLIC/slug(k)/'results.json').is_file() for k in plan['seeds']):
                    continue
                if not owner.ready(cycle.public,plan):
                    continue
                child = children[name] = Cycle(name)
                # A finished scientific decision can still have an unpublished journal.
                # Rebuild once per explicit resume without repeating any job or investigator turn.
                if resume and child.state.get('publication_error'):
                    publish(child,retry_failed=True)
                if not (child.local/'pause').exists() and child.state['status'] not in ('complete','exhausted'):
                    if resume:
                        child.recheck()
                    if child.state['status']=='paused' or resume and child.state['status']=='blocked':
                        child.status('running')
            ready.append((children[name],owner))
        # Give previously admitted work the next free slot before a sibling
        # starts a potentially long interpretation or literature review.
        ready.sort(key=lambda row:not row[0].state.get('numeric_queue'))
        for child,owner in ready:
            if (cycle.local/'pause').exists():
                if child.state['status']=='running':
                    child.status('paused',reason='Workspace admission paused')
                continue
            if owner.step(child):
                pending = True
            else:
                successor.review_completed(child,resume=resume)
        return pending

    if resume and not cycle.limits_ok() and completed_parent(cycle):
        # Reconnecting to pending children must not spend or renew the
        # parent's allocation, or report its earlier completion as a failure.
        cycle.status('complete',errors={},used=cycle.used,reason='Resuming child studies only')
    else:
        _advance(cycle,step_children)
    if cycle.state['status'] in ('complete','exhausted'):
        while step_children():
            time.sleep(3)


def _advance(cycle,step_children):
    state = cycle.state
    state.setdefault('successors',{})
    state.pop('agent',None)
    idle = None
    while cycle.limits_ok():
        if (cycle.local/'pause').exists():
            step_children()
            cycle.status('paused')
            return
        for name in list(state['decisions']):
            if name in state['successors'] or name in state['errors']:
                continue
            try:
                enqueue_successor(cycle,name)
            except Exception as error:
                state['errors'][name] = str(error)[:600]
                cycle.log('blocked transition',trial=name,reason=state['errors'][name])
        five_policy.admit(cycle)
        if cycle.state.get('five'):
            five_policy.assess(cycle)
        matrix_cycle.advance(cycle)
        transfer_cycle.advance(cycle)
        continuation_cycle.advance(cycle)
        room = cycle.limits['active_trials']-len(active_trials(include_studies=True))
        reference_cycle.advance(cycle,room)
        implementation_cycle.advance(cycle,room)
        loss_cycle.advance(cycle)
        specificity_cycle.advance(cycle)
        objective_cycle.advance(cycle)
        prompt_cycle.advance(cycle)
        refinement_cycle.advance(cycle)
        fusion_cycle.advance(cycle)
        spatial_cycle.advance(cycle)
        publish(cycle)
        if (cycle.local/'pause').exists():
            continue
        running = active_trials(include_studies=True)
        dispatch(cycle,running)
        step_children()
        ready = cycle.ready()
        if ready:
            name = ready[0]
            try:
                cycle.review(name)
            except Exception as error:
                attempts = len(state['attempts'].get('evaluate-'+name,[]))
                if not attempts or attempts>=cycle.limits['attempts_per_review']:
                    state['errors'][name] = str(error)[:600]
                    cycle.log('blocked investigation',trial=name,reason=state['errors'][name])
                else:
                    cycle.log('review needs another attempt',trial=name,reason=str(error)[:500])
            continue
        pending = sorted(set(targets(cycle))-state['errors'].keys()-state['successors'].keys())
        pending += loss_cycle.waiting_decode(cycle)
        if not pending:
            blocked = dict(state['errors'])
            for scope in SCOPES:
                blocked.update(state.get(scope,{}).get('errors',{}))
            cycle.status('blocked' if blocked else 'complete',errors=blocked,used=cycle.used)
            return
        if pending!=idle:
            idle = pending
            cycle.log('waiting for matched conclusions',trials=pending)
        time.sleep(3)
    cycle.status('exhausted',reason='Elapsed time limit')
