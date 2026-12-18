"""Rebuild each two-draw question from the proposal, job pair, full release and investigator response."""
from . import refinement_cycle, refinement_design, refinement_trial
from .comparisons import compare
from .data import MARKED
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def topic_result(topic,d,result):
    v = result['results']
    if v['candidate']!=d['primary'] or v['reference']!=d['recipe']['parent']:
        raise ValueError('Unexpected refinement endpoint')
    checks = refinement_trial.decide(d,v['comparisons'],v['matched'],v['fields'])
    if any(v[k]!=x for k,x in checks.items()):
        raise ValueError('Invalid comparison decision')
    scope = f"{d['search']} excluded · training offset {d['seed_offset']}"
    for other,item in sorted(v['comparisons'].items(),key=lambda pair:pair[0]==v['reference']):
        def masks(k):
            return {f:row['metrics'][k]['whole'] for f,row in v['fields'].items()}
        e = item['estimate']
        if compare(masks(other),masks(v['candidate']),e['regions'])!=e:
            raise ValueError('Refinement scores do not agree with pixel counts')
        topic['effects'].append(dict(name=v['candidate']+' vs '+other,run=topic['id'],scope=scope,
                  evidence='results.json',trial=topic['id'],diagnostic=item['metrics'],**e))
    main = topic['effects'][-1]
    support = 'Passed' if v['prediction_met'] else 'Failed'
    status = 'Supported' if v['mask_gain'] and v['prediction_met'] else 'Mixed' if v['mask_gain'] else 'Discard'
    target = d['region']
    costs = [m for m in ('F','P','Q10','Err') if main['diagnostic'][m] is not None
             and main['diagnostic'][m]*(1 if m=='Err' else -1)>0]
    detail = (f"{main['candidate']['dice']:.2%} Dice, {points(main['delta']['dice'])} versus {v['reference']} "
              f"({main['relative']:+.2%} relative). Precision {points(main['delta']['precision'])}, "
              f"recall {points(main['delta']['recall'])}. {main['wins']} of {len(main['regions'])} regions improved. "
              f"{support} the registered mechanism test.")
    if costs:
        detail += ' Worse on '+', '.join(costs)+'.'
    topic.update(status=status,decision=detail,outcome=result)
    rows = []
    for f,r in v['fields'].items():
        if MARKED[f]['group']!=target:
            continue
        for a in d['arms']:
            row = r['metrics'][a]['whole']
            rows.append([f,a,*[f'{row[k]:.2%}' if row[k] is not None else 'Unavailable'
                                for k in ('dice','precision','recall')]])
    topic['observations'] = dict(run=d['study'],source='experiments/'+topic['id']+'/results.json',
        columns=['Field','Decision','Dice','Precision','Recall'],rows=rows,
        note=f"Every field in {target}, the region selected by the recurring-loss rule. "
             'These fields have equal weight within their region.')
    lines = [detail,'Required Dice changes · '+', '.join(k+' '+points(x) for k,x in v['gains'].items()),
             'Mechanism checks · '+', '.join(k+(' passed' if x else ' failed') for k,x in v['tests'].items()),
             'Regional Dice against '+v['reference']+' · '+', '.join(g+' '+points(x['delta']['dice'])
             for g,x in main['regions'].items())]
    if v['matched']:
        lines.append('Adjusted to the training recall target · '+
                     ', '.join(k+' '+points(x['delta']['dice']) for k,x in v['matched'].items()))
        lines.append('Block 12 specificity '+('supported.' if v['observations']['block_specific'] else 'failed.'))
    else:
        lines.append('Recall shortfall in '+target+' against the corresponding identity head · '+
                     points(v['observations']['original_deficit'])+' before and '+
                     points(v['observations']['remaining_deficit'])+' after local calibration.')
    return lines


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result
    program['refinements'] = []
    for path in sorted((root/'refinements').glob('*/screening.json')):
        folder = path.parent
        parent = slug(folder.name)
        screen = read(path)
        q = screen['question']
        if q!=refinement_design.screen(root,parent):
            raise ValueError('Changed development reversal')
        history = dict(screening=screen)
        program['refinements'].append(history)
        base = q['base']
        tags = [parent,base]
        uid = root.name+'-paired-'+parent
        notes = [q['reason']]
        if q['eligible']:
            target = q['region']
            for draw in q['draws']:
                ref = q['recipe']['regional_control']
                delta = draw['changes'][ref]['regions'][target]
                notes.append(f"Offset {draw['draw']} · {target} against {ref}. "
                             f"Dice {points(delta['dice'])}, recall {points(delta['recall'])}.")
            notes.append('Recurring field losses · '+(', '.join(q['fields']) or 'none')+'.')
        append(screen['completed'],'Eligibility' if q['eligible'] else 'Deferred',
               'Two training draws · '+parent,tags,tags,notes,uid+'-screen',path)
        path = folder/'assignment.json'
        if not path.is_file():
            continue
        assignment = history['assignment'] = read(path)
        v = assignment['decision']
        prior = refinement_design.proposal(root,parent)['review']
        if assignment['question']!=q or digest(v)!=assignment['response_digest']:
            raise ValueError('Changed proposal assignment')
        refinement_design.validate(q,v,prior)
        append(assignment['completed'],'Investigator','Proposal fit · '+v['decision']+' · '+parent,tags,tags,
               [v[k] for k in ('reason','control','risk','refutation')],uid+'-assigned',path)
        path = folder/'jobs.json'
        if not path.exists():
            continue
        jobs = history['jobs'] = read(path)
        if jobs['assignment']!=digest(assignment) or len(jobs['order'])!=2 or set(jobs['order'])!=set(jobs['jobs']):
            raise ValueError('Malformed two-draw order')
        name = ('Boundary calibration' if q['family']=='head' else 'Local contrast fusion')
        studies = jobs['order']
        linked = tags+studies
        for before in tags:
            topics[before]['related'].extend(studies)
        append(jobs['created'],'Controlled comparison',name+' · both draws',linked,studies,
               [prior['method'],prior['control'],prior['prediction'],prior['reject_if'],
                f"{q['fits']} new fits. Both draws must beat every required Dice control for transfer."],
               uid+'-registered',path)
        for trial,draw in zip(studies,q['draws'],strict=True):
            reg = read(PUBLIC/slug(trial)/'registration.json')
            d = reg['design']
            if (trial in topics or digest(reg)!=jobs['jobs'][trial] or d['proposal']!=trial
                    or d!=refinement_design.design(root,assignment,draw['trial'])
                    or d!=read(PUBLIC/trial/'design.json') or reg['protocol']!=source(PUBLIC/trial/'protocol.md')
                    or reg['parent']!=draw['registration'] or reg['outcome']!=draw['outcome']):
                raise ValueError('Invalid paired registration')
            row = dict(id=trial,trial=trial,area=q['area'],title=name+' · offset '+str(draw['draw']),
                       method=q['recipe']['operator'],prior=draw['trial'],related=[k for k in linked if k!=trial],
                       prediction=prior['prediction'],control=prior['control'],status='Registered',
                       decision=prior['method'],next=prior['reject_if'],effects=[],proposals=[],
                       registration=dict(design=d,identity=digest(reg)))
            topics[trial] = row
            by_area[q['area']]['threads'].append(row)
            result = checked_result(trial,digest(reg))
            if result:
                lines = topic_result(row,d,result)
                append(result['completed'],'Measured result',row['title'],[trial,draw['trial']],[trial],
                       lines,uid+'-result-'+trial,PUBLIC/trial/'results.json')
        path = folder/'decision.json'
        if not path.exists():
            continue
        decision = history['decision'] = read(path)
        values = refinement_cycle.released(jobs)
        if (not values or decision['jobs']!=digest(jobs)
                or decision['outcomes']!={k:v['result_digest'] for k,v in values.items()}
                or decision['eligible']!=all(r['results']['mask_gain'] for r in values.values())
                or decision['mechanism']!=all(r['results']['prediction_met'] for r in values.values())):
            raise ValueError('Wrong refinement decision')
        message = ('Admit a common five-region test.' if decision['eligible'] else
                   'Stop promotion. At least one draw failed to beat every required Dice control.')
        append(decision['completed'],'Decision',name+' · common comparison',linked,studies,
               [message,*[topics[t]['decision'] for t in studies]],uid+'-decision',path)
        for trial in studies:
            topics[trial]['next'] = message
        path = folder/'interpretation.json'
        if not path.exists():
            continue
        item = history['interpretation'] = read(path)
        h = item['hypotheses']
        if (item['packet']!=digest(refinement_cycle.packet(q,values)) or item['response_digest']!=digest(h)
                or item['decision']!=digest(decision)):
            raise ValueError('Changed paired interpretation')
        append(item['completed'],'Investigator',name+' · interpret both draws',linked,studies,
               [h[k] for k in ('finding','counterexample','mechanism','limitation','question')]+h['queries'],
               uid+'-interpretation',path)
        path = folder/'followup'/'review.json'
        if path.exists():
            report = history['report'] = read(path)
            v = report['review']
            if report['interpretation']!=digest(item) or digest(v)!=report['response_digest']:
                raise ValueError('Changed second-stage development review')
            for trial in studies:
                topics[trial]['next'] = message+' '+v['action'].capitalize()+' · '+v['change']
            append(report['completed'],'Literature review',name+' · '+v['action'],linked,studies,
                   [v[k] for k in ('finding','limitation','change','prerequisites','control','prediction','reject_if')],
                   uid+'-followup',path)
