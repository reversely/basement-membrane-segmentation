"""A signed, score-triggered comparison with one writer and bounded investigation."""
from . import (directional_design as design, directional_scores, directional_sources, fusion_cycle,
               matrix_research, reference_cycle, refinement_cycle)
from .cycle import pin
from .cycle_records import checked_result
from .investigator import choice, many, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


def ready(parent, plan):
    p = plan['policy']
    target = slug(p['request'])
    return ((parent/'refinements'/target/'followup'/'review.json').is_file()
            and (parent/'fusion-controls'/target/'report.json').is_file())


def assign(cycle, screen):
    folder = cycle.public
    task = 'admit-'+cycle.name
    path = folder/'assignment.json'
    if not path.exists():
        sources = {k:v.record['receipt_digest'] for k,v in directional_sources.open_pair().items()}
        evidence = dict(screen=screen['question'], verified_frozen_sources=sources,
                        protocol=(folder/'protocol.md').read_text(encoding='utf-8'))
        prompt = (
            'Decide whether to spend the single registered comparison on the localization question. '
            'Read the signed proposal, later fusion controls and exact planned test. Check every required '
            'control, attainable measurements, valid training separation and counterevidence. The listed '
            'frozen ledgers and source products have been verified. No new output exists. Support at the '
            'registered target must be measured after registration. Do not assume success. Approve only '
            'if the test addresses the signed question with the available data and merits its cost. '
            'Otherwise defer and give the concrete reason. No design changes or tools. Under 340 words.\n'
            +fusion_cycle.packet(evidence))
        schema = record(action=choice(['compare','defer']),fit=choice(['exact','different']),
                        data=choice(['available','missing']),reason=string,prediction=string,
                        counterexample=string,limitation=string)
        receipt, v = reference_cycle.turn(cycle,task,prompt,schema,design.validate)
        pin(path,dict(receipt,screening=digest(screen),sources=sources,review=v))
    _, signed = design.authority(folder)
    fusion_cycle.confirm_turn(cycle.state,task,signed)
    return signed


def activate(cycle, state):
    from .cycle_runner import freeze_text
    from .directional_trial import run
    folder = cycle.public
    path = folder/'screening.json'
    q = design.screen(folder)
    screen = dict(question=q,completed=read(path)['completed'] if path.exists() else stamp())
    pin(path,screen)
    state['screening'] = digest(screen)
    if not q['eligible']:
        state['closed'] = 'No joint signed proposal and failed fusion control'
        return
    signed = assign(cycle,screen)
    state['assignment'] = digest(signed)
    if signed['review']['action'] == 'defer':
        state['closed'] = signed['review']['reason']
        return
    d = design.design(folder)
    name = d['proposal']
    pin(PUBLIC/name/'design.json',d)
    text = (folder/'protocol.md').read_text(encoding='utf-8')
    text = text.replace('](../model-investigations/','](../../cycles/model-investigations/')
    freeze_text(PUBLIC/name/'protocol.md',text)
    run(name,'register')
    reg = read(PUBLIC/name/'registration.json')
    if {k:v['receipt_digest'] for k,v in reg['inputs'].items()} != signed['sources']:
        raise ValueError('Signed source products changed before registration')
    registry = folder/'registrations.json'
    jobs = {name:digest(reg)}
    row = dict(assignment=digest(signed),jobs=jobs,completed=read(registry)['completed'] if registry.exists() else stamp())
    pin(registry,row)
    state.update(jobs=jobs,registration=digest(row))
    cycle.log('registered localization controls',trial=name,draws=len(d['draws']),fits=0)


def check_result(d, r):
    if r['unresolved']:
        missing = [dict(region=g,trial=k) for k,v in r['training'].items() for g,t in v.items()
                   if t['selection'] is None]
        if (not missing or sorted(missing,key=lambda m:(m['region'],m['trial'])) != r['unresolved']
                or r['fields'] or r['draws'] or r['available'] or r['eligible']
                or r['prediction_met'] is not None or r['consistent'] is not None):
            raise ValueError('An incomplete training comparison cannot claim an effect')
    else:
        checks = directional_scores.summarize(d,r['fields'])
        if any(r[k] != v for k,v in checks.items()):
            raise ValueError('The release disagrees with paired field measurements')


def packet(d,r):
    data = {k:r[k] for k in ('available','unresolved','eligible','consistent','prediction_met')}
    data.update(target=d['policy']['target'],guard=d['guard'],draws={})
    for name,v in r['draws'].items():
        draw = dict(tests=v['tests'],missing=v['missing'])
        for mode in ('matched','deployed'):
            if mode not in v:
                continue
            draw[mode] = {k:dict(error=m['error'],dice=m['estimate']['delta']['dice'],
                                 recall=m['estimate']['delta']['recall'],reach=m['mean']['reach'])
                          for k,m in v[mode].items()}
            anchor = v[mode][d['reference']]
            draw[mode+'_vs_anchor'] = anchor['changes']
        draw['shared_vs_anchor'] = {f:{k:row[name]['shared'][d['reference']][k] for k in ('count','difference')}
                                    for f,row in r['fields'].items()}
        data['draws'][name] = draw
    return data


def interpret(cycle, d, release):
    folder, task = cycle.public, 'interpret-'+cycle.name
    path = folder/'interpretation.json'
    r = release['results']
    data = packet(d,r)
    if not path.exists():
        prompt = (
            'Own the next step for profile localization. Read the complete paired measurements on reused lung '
            'TEM drawings. Changes are aligned minus comparator. Error is grey-level contrast error, lower is '
            'better. Dice and reach are fractions. Matched uses the drawing to set recall. Only deployed uses '
            'frozen thresholds. The guard tests both T40 fields, with field-level deltas supplied against the '
            'middle anchor. Separate aggregate success, field consistency, site coverage and shared-site '
            'sensitivity. State the strongest measured counterexample on each draw, or explain missing support. '
            'Do not promote rejected or unresolved results. Propose a distinct question addressing the most '
            'important remaining error and two contrasting public Valency queries, 28-320 characters each. '
            'No local identifiers, scores, filenames or private text in queries. No tools. Under 460 words.\n'
            +fusion_cycle.packet(data))
        schema = record(finding=string,counterexample=string,mechanism=string,limitation=string,
                        question=string,queries=many(string))
        def validate(v):
            qs = v['queries']
            if (len(qs)!=2 or len({' '.join(x.lower().split()) for x in qs})!=2
                    or any(not matrix_research.public_query(x) for x in qs)
                    or any(not t.strip() for t in v.values() if isinstance(t,str))):
                raise ValueError('Two distinct public searches and a complete interpretation are required')
        receipt, v = reference_cycle.turn(cycle,task,prompt,schema,validate)
        pin(path,dict(receipt,packet=digest(data),outcome=release['result_digest'],hypotheses=v))
    item = read(path)
    fusion_cycle.confirm_turn(cycle.state,task,item)
    if (item['response_digest'] != digest(item['hypotheses']) or item['packet'] != digest(data)
            or item['outcome'] != release['result_digest']):
        raise ValueError('Unbound localization interpretation')
    return item


def tick(cycle):
    from .cycle_runner import active_trials, dispatch
    state = cycle.state.setdefault('localization',{})
    if not state.get('jobs') and not state.get('closed'):
        activate(cycle,state)
    if state.get('closed'):
        cycle.status('complete',reason=state['closed'])
        return
    registry = read(cycle.public/'registrations.json')
    if (state['jobs'] != registry['jobs'] or digest(registry) != state['registration']
            or registry['assignment'] != state['assignment'] or len(registry['jobs'])!=1):
        raise ValueError('Changed registered comparison')
    (name, identity), = registry['jobs'].items()
    if cycle.state['errors']:
        cycle.status('blocked',reason='Required localization job could not be dispatched')
        return
    release = checked_result(name,identity)
    if not release:
        dispatch(cycle,active_trials(include_studies=True),only=state['jobs'])
        return
    d = design.design(cycle.public)
    reg = read(PUBLIC/name/'registration.json')
    if (digest(reg) != identity or d != reg['design'] or source(PUBLIC/name/'protocol.md') != reg['protocol']):
        raise ValueError('Registration differs from signed protocol')
    check_result(d,release['results'])
    item = interpret(cycle,d,release)
    report = refinement_cycle.review(cycle,cycle.public,dict(parent=cycle.name),item)
    fusion_cycle.confirm_turn(cycle.state,'research-'+cycle.name,report)
    state.update(outcome=release['result_digest'],interpretation=digest(item),report=digest(report),
                 action=report['review']['action'])
    cycle.status('complete',reason='Both draws assessed and next question screened')


def step(cycle):
    from .cycle_runner import publish
    if cycle.state['status'] in ('complete','paused','blocked','exhausted'):
        return False
    if cycle.state['status']=='created':
        cycle.status('running')
    if (cycle.local/'pause').exists():
        cycle.status('paused')
    elif not cycle.limits_ok():
        cycle.status('exhausted',reason='Localization elapsed time limit')
    else:
        try:
            tick(cycle)
        except Exception as exc:
            cycle.state['errors']['localization'] = str(exc)[:600]
            cycle.status('blocked',reason=str(exc)[:600])
    publish(cycle)
    return cycle.state['status'] == 'running'
