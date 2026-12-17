"""Public localization thread with separate diagnostic and frozen operating points."""
from . import directional_cycle as owner, directional_design as design
from .trial_control import PUBLIC, digest, read, source
from .trial_records import points


def signed(value):
    return 'Unavailable' if value is None else f'{value:+.4f}'


def measured(t, d, outcome):
    name = t['id']
    r = outcome['results']
    owner.check_result(d,r)
    failures = []
    for i,v in enumerate(r['draws'].values(),1):
        if v['tests'] is None:
            continue
        tests = v['tests']
        reasons = ['higher or equal profile error against '+k+' ('+signed(v['matched'][k]['error']['delta'])+')'
                   for k,ok in tests['profile'].items() if not ok]
        if not tests['dice']:
            reasons.append('lower Dice than block 6')
        reasons.extend('higher error than block 6 on '+f for f,ok in tests['guard'].items() if not ok)
        if reasons:
            failures.append('Draw '+str(i)+' had '+', '.join(reasons)+'.')
    text = ('Insufficient common support. The mechanism is unresolved.' if not r['available']
            else 'The aligned operator passed both draws and the field consistency check.' if r['eligible']
            else ' '.join(failures)+' The filter stays out of the five-region comparison.')
    t.update(status='Supported' if r['eligible'] else 'Discard' if r['prediction_met'] is False else 'Mixed',
             outcome=outcome,decision=text,next='Interpret both draws and investigate the strongest counterexample.')
    lines, rows = [text],[]
    for index, item in enumerate(d['draws'],1):
        trial = item['trial']
        if trial not in r['draws']:
            continue
        record = r['draws'][trial]
        if record['missing']:
            lines.append(f"Draw {index} has insufficient support on "+', '.join(record['missing'])+'.')
        for mode,label in (('matched','Equal recall'),('deployed','Frozen cutoff')):
            if mode not in record:
                continue
            for arm,v in sorted(record[mode].items(), key=lambda it:it[0]==d['reference']):
                t['effects'].append(dict(name='Aligned vs '+arm,scope=f'Draw {index} · {label}',run=name,
                                         trial=name,evidence='results.json',**v['estimate']))
                rows.append([str(index),label,arm,signed(v['mean']['Err']),points(v['mean']['reach']),
                             *[signed(v['changes'][f]['Err']) for f in d['guard']]])
            main = record[mode][d['reference']]
            effect = main['estimate']
            relative = f" ({effect['relative']:+.2%} relative)" if effect['relative'] is not None else ''
            lines.append(f"Draw {index} · {label} against block 6. Mean field error changed "
                         f"{signed(main['mean']['Err'])} grey levels, mean profile reach "
                         f"{points(main['mean']['reach'])} and equal-region Dice {points(effect['delta']['dice'])}"
                         f"{relative}. "+' · '.join(f+" error "+signed(main['changes'][f]['Err']) for f in d['guard'])+'.')
    if rows:
        t['observations'] = dict(run=name,evidence='results.json',
            columns=['Draw','Threshold','Comparator','Error Δ','Reach Δ',*[f+' error Δ' for f in d['guard']]],
            rows=rows,note='Aligned minus comparator. Lower contrast error is better. Equal recall uses the drawing. '
                           'Only the frozen cutoff can be applied to clean fields.')
    return lines


def attach(root, program, topics, by_area, append):
    if program['plan']['policy'].get('kind') != design.KIND:
        return False
    from .cycle_records import checked_result
    if not (root/'screening.json').is_file():
        return True
    name = program['plan']['policy']['trial']
    screen = read(root/'screening.json')
    if (root/'assignment.json').is_file():
        q, assignment = design.authority(root)
    else:
        q, assignment = design.screen(root), None
    if q != screen['question'] or name in topics:
        raise ValueError('Changed direction proposal or duplicate topic')
    related = [*program['plan']['seeds'],*q['controls']['outcomes']]
    for other in related:
        topics[other]['related'].append(name)
    request = q['proposal']
    t = dict(id=name,area=q['area'],title='Does following local tangents improve profile localization?',
             prior=related[0],related=related,method='Directional propagation',effects=[],proposals=[],
             status='Review' if q['eligible'] else 'Closed',decision=request['finding'],
             prediction=request['prediction'],control=request['control'],next=request['reject_if'])
    topics[name] = t
    by_area[q['area']]['threads'].append(t)
    tags = [name,*related]
    history = program['localization'] = dict(screening=screen)
    append(screen['completed'],'Evidence review',t['title'],tags,related,
           [q['interpretation']['finding'],request['change'],request['prediction'],request['reject_if']],
           name+'-screen',root/'screening.json')
    if not assignment:
        return True
    history['assignment'] = assignment
    v = assignment['review']
    t.update(decision=v['reason'],status='Approved' if v['action']=='compare' else 'Deferred')
    append(assignment['completed'],'Investigator','Assess the directional hypothesis',tags,related,
           [v[k] for k in ('reason','prediction','counterexample','limitation')],
           name+'-assignment',root/'assignment.json')
    if not (root/'registrations.json').is_file():
        return True
    registry = read(root/'registrations.json')
    registration = read(PUBLIC/name/'registration.json')
    d = design.bind(root,q,assignment)
    identity = digest(registration)
    if (registry['assignment'] != digest(assignment) or registry['jobs'] != {name:identity}
            or registration['design'] != d or read(PUBLIC/name/'design.json') != d
            or registration['protocol'] != source(PUBLIC/name/'protocol.md')
            or {k:v['receipt_digest'] for k,v in registration['inputs'].items()} != assignment['sources']):
        raise ValueError('Unbound directional registration')
    t.update(status='Registered',trial=name,registration=dict(identity=identity,design=d))
    append(registry['completed'],'Registration','Lock both draws and every control',tags,[name],[
        f"Match marked recall at {d['policy']['target']:.0%}. Compare the aligned filter with four matched "
        'controls and both original references. Use the frozen training cutoffs for a second reading.',
        'All settings come from training fields. Predictions for both draws must finish before measurement.',
        request['prerequisites']],name+'-registered',root/'registrations.json')
    outcome = checked_result(name,identity)
    if not outcome:
        return True
    lines = measured(t,d,outcome)
    append(outcome['completed'],'Measured result',t['title'],tags,[name],lines,name+'-measured',PUBLIC/name/'results.json')
    if not (root/'interpretation.json').is_file():
        return True
    item = history['interpretation'] = read(root/'interpretation.json')
    h = item['hypotheses']
    if (item['packet'] != digest(owner.packet(d,outcome['results'])) or item['response_digest'] != digest(h)
            or item['outcome'] != outcome['result_digest']):
        raise ValueError('Different evidence for directional interpretation')
    t['next'] = h['question']
    append(item['completed'],'Interpretation','Reconcile placement and coverage',tags,[name],
           [h[k] for k in ('finding','counterexample','mechanism','limitation','question')],
           name+'-interpretation',root/'interpretation.json')
    path = root/'followup'/'review.json'
    if path.is_file():
        report = history['review'] = read(path)
        v = report['review']
        if report['response_digest'] != digest(v) or report['interpretation'] != digest(item):
            raise ValueError('Unbound localization follow-up')
        t['next'] = v['action'].capitalize()+' · '+v['change']
        append(report['completed'],'Valency review','Screen the next localization question',tags,[name],
               [v[k] for k in ('finding','limitation','change','prediction','control','reject_if','prerequisites')],
               name+'-research',path)
        disposition = root/'disposition.json'
        if disposition.is_file():
            decision = history['disposition'] = read(disposition)
            if decision['review'] != digest(report) or decision['action'] != 'defer':
                raise ValueError('Unbound scope decision')
            t['next'] = decision['reason']
            append(decision['recorded'],'Scope decision','Defer the perturbation proposal',tags,[name],
                   [decision['reason'],decision['reopen']],name+'-scope',disposition)
    return True
