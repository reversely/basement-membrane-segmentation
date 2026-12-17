"""Reduce complete private comparisons to scoped evidence for the next decision."""
from . import (contrast_probe, study_actions, study_assessment, study_contrasts, study_encoder_plan,
               study_history, study_inspection, study_placement_plan, study_probe, study_products,
               study_queue, study_sampling_plan, study_worklist_plan)
from .research import digest
from .study_roles import Split, seal, verify


def failures(queue, name):
    return [dict(row) for row in queue.db.execute("""
        SELECT s.id,s.job,s.role,s.field,s.attempt,a.reason FROM steps s
        JOIN attempts a ON a.step=s.id AND a.attempt=s.attempt
        WHERE s.comparison=? AND s.state='blocked' ORDER BY s.id""",(name,))]


def baseline(queue, name):
    auth = queue.authorization(name)
    search = auth['search']
    if auth['phase'] != 'inner' or auth['authorization']['evaluator'] != 'native':
        raise ValueError('Unregistered benchmark')
    evidence = study_assessment.diagnose(search,queue.observations(name),queue.products(name))
    state = study_actions.initial(search,name,evidence)
    change = dict(baseline=evidence,attempts=study_history.protected(queue,name,'inner'))
    return state,change


def _removal(plan, report, native, products):
    arm, = plan['arms']
    records = {}
    for g in plan['folds']:
        for m in plan['controls']:
            key = plan['control_jobs'][m][g]
            records[key] = native[key]
        key = study_queue.identity(Split(plan['search'],g,'adaptive'),arm)
        records[key] = study_products.compact(products[g][arm])
    return dict(assessment=report['cases'][arm],native=records)


def _contrast(queue, state, plan, rows):
    original = plan['source_plan']
    verify(original)
    training, = [b for b in state['brightness'] if b['origin']['receipt']==original['receipt']]
    fields = {}
    for g,group in rows.items():
        fields[g] = {}
        for f,values in group.items():
            predictions = {m:checks['half_contrast'] for m,checks in values.items()}
            if set(predictions) != set(plan['methods']):
                raise ValueError('Missing trained arm or parent in contrast probe')
            fields[g][f] = study_contrasts.contrast(queue.config,queue.root,original,g,f,
                                                    training['products'][g],predictions)
    effects = contrast_probe.summarize(fields,dict(search=plan['search'],methods=original['arms'],
                                                   parent=original['parent']))
    return seal(dict(search=plan['search'],plan=plan['receipt'],fields=fields,effects=effects))


def assess(queue, name, state, auth, rows):
    """Return the full finding and only the changes allowed to activate another branch."""
    plan = auth['plan']
    verify(plan)
    search,stage = plan['search'],plan['stage']
    if state['search'] != search or name != plan['id'] or digest(auth['brief']) != plan['brief']:
        raise ValueError('Unmatched comparison authorization')
    if stage=='sampling':
        result = study_sampling_plan.assess(queue.config,queue.root,plan,
                                            products=queue.products(state['benchmark']),predictions=rows)
        return result,dict(sampling=result)
    if stage=='contrast':
        return _contrast(queue,state,plan,rows),{}
    if plan['family'] in ('T','V'):
        result = study_worklist_plan.assessment(plan,rows,completed=state['worklists'])
        return result,dict(worklists={name:result})
    if plan.get('placement_only'):
        result = study_placement_plan.placement_effect(plan,rows,smoothing=state['smoothing'])
        return result,dict(placements={name:result})
    products = queue.products(name)
    if stage=='smoothing':
        result = study_placement_plan.assess(plan,rows,native_products=queue.products(state['benchmark']),
                                             products=products)
        return result,dict(smoothing=result,smoothing_name=name)
    result = study_contrasts.assess(plan,rows)
    if stage=='grid':
        grid = study_encoder_plan.grid_result(queue.config,queue.root,search,state['original']['diagnostics'],
                                              native_products=queue.products(state['benchmark']),products=products)
        return result,dict(grid=grid)
    update = dict(choices={name:result})
    if stage=='remove_500':
        update.update(removals={name:_removal(plan,result,state['original']['native'],products)})
    if stage=='brightness':
        original = queue.products(state['benchmark'])
        parent = plan['parent']
        matched = {g:{**arms,parent:original[g][parent]} for g,arms in products.items()}
        update.update(brightness=dict(origin=plan,training=auth['brief'],products=matched))
    return result,update


def adaptive(queue, name, state, profile, blocked):
    """A failed attempt is retained. A successful cost probe conveys no efficacy."""
    auth = queue.authorization(name)['authorization']
    plan,request = auth['plan'],auth['reservation']
    if request['search'] != state['search'] or request['action'] != plan['id']:
        raise ValueError('Unmatched adaptive authorization')
    attempts,jobs = study_history.funded(queue,name,complete=not blocked)
    change = dict(attempts=attempts)
    if blocked:
        reason = 'Required observation exhausted its authorized attempts'
        result = dict(blocked=blocked,plan=plan['receipt'])
        change['outstanding'] = [dict(comparison=name,reason=reason,failures=blocked)]
        outcome = 'retired'
    else:
        rows = study_inspection.results(queue,name)
        if auth['evaluator']=='clock':
            task, = request['tasks'].values()
            change['timings'] = [study_probe.projection(profile,plan,task,rows,attempts[0]['cost'])]
            return change
        result,update = assess(queue,name,state,auth,rows)
        change.update(update=update)
        # These are dispositions of a measurement. Effect sign and advancement are
        # separate, fixed comparisons made on the archived, paired field estimates.
        outcome,reason = 'accepted','Complete observations admitted to independent assessment'
    change.update(assessment=result,completed=[dict(search=state['search'],key=request['key'],outcome=outcome,
                                                     reason=reason,jobs=jobs,receipt=digest(result))])
    return change
