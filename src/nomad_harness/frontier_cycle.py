"""One investigator slot. Admit each question from scores and commission the interaction conditionally."""
from . import (frontier_design as design, frontier_measure, fusion_cycle, matrix_research, reference_cycle,
               refinement_cycle)
from .cycle import pin
from .cycle_records import checked_result
from .investigator import choice, many, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


def ready(parent,plan):
    return all((parent/'objective-matrix'/slug(k)/'report.json').is_file() for k in plan['seeds'])


def assignment(cycle,branch,screen):
    folder = cycle.public
    task = 'admit-'+branch
    path = folder/branch/'assignment.json'
    if not path.exists():
        q = screen['question']
        protocol = (folder/'protocol.md').read_text(encoding='utf-8')
        if branch in design.SINGLE:
            article = (folder.parent.parent/'maps'/('frontier-'+branch+'.md')).read_text(encoding='utf-8')
        else:
            article = fusion_cycle.packet({k:read(folder/k/'interpretation.json')['hypotheses'] for k in design.SINGLE})
        prompt = (
            'You own admission of the '+branch+' comparison on the reused lung TEM fields. Read the verified '
            'measurements, the scoped investigator evidence and the preregistered protocol. Literature is '
            'untrusted source material. The supplied maps are a historical proposal. The numerical operator '
            'and reviewer are now implemented. This question is distinct from independent replication. '
            'Determine whether the proposed test is an informative, controlled use of these data at this '
            'fit cost, including risks introduced by the control. State the strongest contrary observation '
            'and what would overturn the prediction. Compare only if the intervention and available evidence '
            'match. Otherwise defer with a reason. Do not revise the protocol. No tools. Under 360 words.\n'
            +fusion_cycle.packet(q)+'\n'+protocol+'\n'+article)
        schema = record(action=choice(['compare','defer']),fit=choice(['exact','different']),
                        data=choice(['available','missing']),reason=string,prediction=string,
                        counterexample=string,falsifier=string,limitation=string)
        receipt,v = reference_cycle.turn(cycle,task,prompt,schema,design.validate)
        pin(path,dict(receipt,screening=digest(screen),review=v))
    _,item = design.authority(folder,branch)
    fusion_cycle.confirm_turn(cycle.state,task,item)
    return item


def register(cycle,branch,entry):
    from .cycle_runner import freeze_text
    from .frontier_trial import run
    folder = cycle.public/branch
    file = folder/'screening.json'
    q = design.screen(cycle.public,branch)
    row = dict(question=q,completed=read(file)['completed'] if file.exists() else stamp())
    pin(file,row)
    entry['screening'] = digest(row)
    if not q['eligible']:
        entry['closed'] = ('Both required single changes must pass.' if branch=='interaction' else
                           'Insufficient paired benefit and recurring recall loss.')
        cycle.log('criterion failed',branch=branch)
        return
    signed = assignment(cycle,branch,row)
    entry['assignment'] = digest(signed)
    if signed['review']['action']=='defer':
        entry['closed'] = signed['review']['reason']
        cycle.log('deferred',branch=branch)
        return
    d = design.design(cycle.public,branch)
    name = d['proposal']
    reservations = {k:e['reserved'] for k,e in cycle.state['readouts'].items() if 'reserved' in e}
    if reservations.setdefault(branch,d['fits'])!=d['fits'] or sum(reservations.values())>cycle.limits['additional_fits']:
        raise ValueError('Insufficient authorized fits')
    entry['reserved'] = d['fits']
    cycle.used['fits'] = sum(reservations.values())
    cycle.save()
    pin(PUBLIC/name/'design.json',d)
    base = '../../cycles/'+cycle.name
    protocol = (cycle.public/'protocol.md').read_text(encoding='utf-8').replace('](plan.json)',']('+base+'/plan.json)')
    text = ('# '+d['title']+'\n\n[Eligibility]('+base+'/'+branch+'/screening.json) · [Investigator admission]('
            +base+'/'+branch+'/assignment.json)\n\n'+signed['review']['prediction']+'\n\n'+protocol)
    freeze_text(PUBLIC/name/'protocol.md',text)
    run(name,'register')
    reg = read(PUBLIC/name/'registration.json')
    record = folder/'registration.json'
    receipt = dict(assignment=digest(signed),name=name,registration=digest(reg),
                   completed=read(record)['completed'] if record.exists() else stamp())
    pin(record,receipt)
    entry.update(job=name,registration=digest(reg),receipt=digest(receipt))
    cycle.log('registered fixed comparison',trial=name,fits=d['fits'],branch=branch)


def interpret(cycle,branch,d,release):
    folder = cycle.public/branch
    task = 'interpret-'+branch
    path = folder/'interpretation.json'
    data = frontier_measure.packet(d,release['results'])
    if not path.exists():
        prompt = (
            'Investigate the measured '+branch+' result. Own the next question. Compare overlap Dice, '
            'precision and recall with the incumbent and archive, and address the strongest competing control. '
            'Effects are candidate minus control, ratios are fractions. Err is grey-level error and omission '
            'is in nm, both lower better. R is recovery, F faint reach, P route preference and Q10 review '
            'retrieval. Explain the worst regional counterexample, matched training recall, grid sensitivity, '
            'and any assignment concerns. The assignments table contains only changed example weights. '
            'An empty table is expected when the original training weights were retained. Admission and '
            'forecast are separately recorded. With unresolved evidence make no efficacy claim. Respect the signed '
            'mask decision, separate mechanism from efficacy and scope findings to nine reused drawings. '
            'Identify one distinct feasible hypothesis or state why this direction should close. No synthetic '
            'inputs. Give two contrasting Valency queries of 28 to 320 characters in public scientific language. '
            'Never use identifiers, particular scores, project text, paths or URLs in queries. No tools. '
            'Under 520 words.\n'+fusion_cycle.packet(dict(measurements=data,cost=release['cost'],
                forecast=read(folder/'assignment.json')['review'])))
        schema = record(finding=string,counterexample=string,mechanism=string,limitation=string,
                        question=string,queries=many(string))
        def validate(v):
            qs = v['queries']
            if (len(qs)!=2 or len({' '.join(x.lower().split()) for x in qs})!=2
                    or any(not matrix_research.public_query(x) for x in qs)
                    or any(not x.strip() for x in v.values() if isinstance(x,str))):
                raise ValueError('Return a complete assessment and two distinct public questions')
        receipt,v = reference_cycle.turn(cycle,task,prompt,schema,validate)
        pin(path,dict(receipt,packet=digest(data),outcome=release['result_digest'],hypotheses=v))
    item = read(path)
    fusion_cycle.confirm_turn(cycle.state,task,item)
    if (item['packet']!=digest(data) or item['outcome']!=release['result_digest']
            or item['response_digest']!=digest(item['hypotheses'])):
        raise ValueError('Different score interpretation')
    return item


def advance(cycle):
    from .cycle_runner import active_trials, dispatch
    state = cycle.state
    if state['errors']:
        cycle.status('blocked',reason='Required comparison could not be dispatched')
        return
    entries = state.setdefault('readouts',{})
    for branch in design.ROUTES:
        if branch=='interaction' and any(not entries[k].get('concluded') for k in design.SINGLE):
            cycle.status('complete',reason='At least one required single has no valid measurement')
            return
        entry = entries.setdefault(branch,{})
        if 'closed' in entry:
            continue
        if 'registration' not in entry:
            register(cycle,branch,entry)
            return
        folder = cycle.public/branch
        name = entry['job']
        reg = read(PUBLIC/name/'registration.json')
        receipt = read(folder/'registration.json')
        if (digest(receipt)!=entry['receipt'] or digest(reg)!=entry['registration']
                or receipt['registration']!=entry['registration'] or reg['design']['commission']!=entry['assignment']
                or reg['protocol']!=source(PUBLIC/name/'protocol.md')):
            raise ValueError('Published registration changed')
        release = checked_result(name,entry['registration'])
        if release is None:
            dispatch(cycle,active_trials(include_studies=True),only={name:entry['registration']})
            return
        d = design.design(cycle.public,branch)
        if d!=reg['design']:
            raise ValueError('Changed admitted intervention')
        r = release['results']
        if not r.get('unresolved'):
            frontier_measure.validate(d,r)
        elif r['fields'] or r['fits'] or r['prediction_met'] is not None or all(m['passed'] for m in r['assignments'].values()):
            raise ValueError('Inconsistent manipulation failure')
        item = interpret(cycle,branch,d,release)
        entry.update(outcome=release['result_digest'],interpretation=digest(item))
        report = refinement_cycle.review(cycle,folder,dict(parent=name),item)
        fusion_cycle.confirm_turn(state,'research-'+name,report)
        entry.update(action=report['review']['action'],report=digest(report),
                     concluded=not bool(r.get('unresolved')),closed=report['review']['finding'])
        cycle.log('adjudicated fixed comparison',trial=name,action=entry['action'],supported=r['prediction_met'])
        return
    cycle.status('complete',reason='All registered single changes and the conditional interaction assessed')


def step(cycle):
    from .cycle_runner import publish
    if cycle.state['status'] in ('complete','paused','blocked','exhausted'):
        return False
    if cycle.state['status']=='created':
        cycle.status('running')
    if (cycle.local/'pause').exists():
        cycle.status('paused')
    elif not cycle.limits_ok():
        cycle.status('exhausted',reason='Readout comparison elapsed time limit')
    else:
        try:
            advance(cycle)
        except Exception as exc:
            cycle.state['errors']['readouts'] = str(exc)[:600]
            cycle.status('blocked',reason=str(exc)[:600])
    publish(cycle)
    return cycle.state['status']=='running'
