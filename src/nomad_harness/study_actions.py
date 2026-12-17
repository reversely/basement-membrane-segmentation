"""Assemble one private decision from complete, independently evaluated results."""
from . import (study_encoder_plan, study_inspection, study_native_plan, study_policy, study_queue,
               study_sampling_plan, study_worklist_plan)
from .data import GROUPS, MARKED
from .research import digest
from .study_roles import Split, seal, verify


def _contrast(origin, training, products, probes):
    """Freeze the two trained brightness arms and the actual parent before contrast testing."""
    verify(origin)
    if origin['brief'] != digest(training):
        raise ValueError('The brightness assignment changed')
    search, parent = origin['search'],origin['parent']
    methods = [*origin['arms'],parent]
    folds = origin['folds']
    fields = {g:sorted(f for f,v in MARKED.items() if v['group']==g) for g in folds}
    jobs = {m:{g:study_queue.identity(Split(search,g,'inner' if m==parent else 'adaptive'),m)
               for g in folds} for m in methods}
    heads, receipts = {},{}
    for m in methods:
        heads[m],receipts[m] = {},{}
        for g in folds:
            row = products[g][m]
            verify(row)
            record = row['record']
            heads[m][g],receipts[m][g] = record['fit'],digest(record)
            if m==parent and receipts[m][g]!=origin['parent_receipts'][g]:
                raise ValueError('Mismatched contrast control')
            if m!=parent and record['source_digest']!=origin['operations'][m]:
                raise ValueError('Changed brightness training')
    changes = {m+'@half':dict(method=m,probe='half_contrast') for m in methods}
    operations = {k:digest(dict(method=k,transformation=spec,source=origin['reference'],
                               implementation=origin['receipt'])) for k,spec in changes.items()}
    specs = {m:dict(kind='map',operation=v,units={g:len(targets) for g,targets in fields.items()})
             for m,v in operations.items()}
    specs.update({m:dict(kind='reuse',receipts=receipts[m]) for m in methods})
    pairs = [[arm,spec['method']] for arm,spec in changes.items()]
    pairs.extend([[a+'@half',b+'@half'] for i,a in enumerate(methods) for b in methods[i+1:]])
    identifier = origin['id']+'-contrast'
    common = {k:training[k] for k in ('search','family','parent','reference','primary','mechanism_check',
                                      'predictions','compatible','support','splits','changes')}
    brief = dict(common,id=identifier,inputs=dict(fits=digest(receipts),source=origin['receipt']),
                 evidence=digest(heads),mandatory=True,arms=specs,comparisons=pairs,
                 prerequisites=dict(original_training='passed'),
                 probes={op:probes[op] for op in operations.values() if op in probes})
    plan = seal(dict(id=identifier,search=search,parent=parent,family='B',stage='contrast',fits=0,
                     trigger=brief['evidence'],arms=list(changes),methods=methods,probes=changes,
                     source_plan=origin,operations=operations,fields=fields,folds=folds,
                     heads=heads,controls=methods,control_jobs=jobs,control_receipts=receipts,brief=digest(brief)))
    return plan,brief


def _available(config, state, probes):
    from . import study_placement_plan
    original = state['original']
    search = state['search']
    verify(original)
    diagnostics,native = original['diagnostics'],original['native']
    common = dict(native=native,probes=probes)
    options = [
        study_native_plan.proposals(search,diagnostics,backend=config['agent_backend'],accepted=state['accepted'],
                                    removals=state['removals'],**common),
        study_encoder_plan.proposals(search,diagnostics,grid=state.get('grid'),**common),
        study_sampling_plan.proposals(search,diagnostics,frozen=state.get('sampling'),**common),
        study_placement_plan.proposals(search,diagnostics,smoothing=state.get('smoothing'),
                                       placements=state['placements'],**common),
        study_worklist_plan.proposals(search,diagnostics,reviews=original['reviews'],
                                       completed=state['worklists'],smoothing=state.get('smoothing'),**common)]
    briefs, plans, declined, pending = {}, {}, [], []
    for option in options:
        verify(option)
        if option['search'] != search:
            raise ValueError('Foreign activation')
        declined.extend(option.get('excluded',[]))
        pending.extend(option.get('pending',[]))
        for brief in option['briefs']:
            key = brief['id']
            plan = option['plans'][key]
            verify(plan)
            if key in briefs or plan['brief'] != digest(brief):
                raise ValueError('Duplicate or unbound action')
            briefs[key],plans[key] = brief,plan
    for item in state['brightness']:
        plan,brief = _contrast(**item,probes=probes)
        briefs[plan['id']],plans[plan['id']] = brief,plan
    return dict(plans=plans,briefs=briefs,declined=declined,pending=pending,tasks=options[0]['tasks'])


def choose(config, state, allocation, profile):
    from .study_meter import forecast
    estimates = forecast(profile)
    proposed = _available(config,state,{})
    # Time one clean image at most. Hold the measured largest complete protected split
    # during this probe. Only the recorded cost is subsequently charged to the search.
    envelope = {k:max(p[k] for p in estimates['phases'].values()) for k in study_policy.RESOURCES}
    envelope['wall_seconds'] = min(envelope['wall_seconds'],allocation['timeout'])
    limits = {}
    for plan in proposed['plans'].values():
        for operation in plan['operations'].values():
            limits[operation] = envelope
    proposed = _available(config,state,limits)
    briefs = list(proposed['briefs'].values())
    decision = study_policy.schedule(state['search'],allocation,briefs,attempts=state['attempts'],
                                     completed=state['completed'],timings=state['timings'])
    proposal = seal(dict(decision=decision,briefs=briefs,declined=proposed['declined'],pending=proposed['pending']))
    return proposal,proposed['plans'],proposed['tasks']


def admit(proposal, plans):
    """A timing grant carries just one field. A funded trial carries every missing arm."""
    verify(proposal)
    decision = proposal['decision']
    study_policy._verify(decision)
    reservation = decision['reservation']
    if decision['state'] != 'reserve' or not reservation:
        raise ValueError('Missing reserve')
    plan = plans[reservation['action']]
    verify(plan)
    batch = study_inspection.batch(plan,reservation)
    timing = reservation['kind']=='timing'
    brief, = [v for v in proposal['briefs'] if v['id']==plan['id']]
    auth = dict(evaluator='clock' if timing else 'adaptive',plan=plan,brief=brief,reservation=reservation,
                proposal=proposal['receipt'],batch=batch)
    if timing:
        name = plan['id']+'-time-'+digest(reservation)
        jobs = []
    else:
        name = plan['id']
        if plan['stage'] in ('sampling','contrast') or plan['family'] in ('T','V') or plan.get('placement_only'):
            jobs = []
        else:
            from . import study_placement_plan
            planner = {'B':study_native_plan,'D':study_native_plan,'G':study_encoder_plan,
                       'N':study_encoder_plan,'S':study_sampling_plan,'M':study_placement_plan}[plan['family']]
            jobs = planner.jobs(plan)
            expected = {t['arm']+'/'+t['fold'] for t in reservation['tasks'].values()}
            if ({v['method']+'/'+v['split']['fold'] for v in jobs} != expected
                    or len(jobs)!=len(expected) or sum(not v['reuse'] for v in jobs)!=reservation['cost']['fits']):
                raise ValueError('Reserved work differs from the registered procedures')
    return dict(name=name,search=plan['search'],phase='adaptive',authorization=auth,jobs=jobs)


def initial(search, benchmark, assessed):
    verify(assessed)
    if assessed['search'] != search or search not in GROUPS:
        raise ValueError('Wrong private search')
    return dict(search=search,original=assessed,benchmark=benchmark,accepted={},removals={},placements={},
                worklists={},brightness=[],attempts=[],timings=[],completed=[],choices={},outstanding=[])
