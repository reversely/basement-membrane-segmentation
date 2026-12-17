"""Expose the original comparator, the missing controls and both signed decisions together."""
from . import fusion_cycle, fusion_design
from .trial_control import PUBLIC, digest, read, slug
from .trial_records import points


def measured(t,v,d):
    name = t['id']
    candidate,control,ref = v['candidate'],v['control'],v['reference']
    lines = []
    for k in sorted(v['comparisons'],key=lambda x:(x==ref,x)):
        row = v['comparisons'][k]
        e = row['estimate']
        t['effects'].append(dict(name=candidate+' vs '+k,scope=d['search']+' excluded · offset '+str(d['seed_offset']),
                                 run=name,trial=name,evidence='results.json',diagnostic=row['metrics'],**e))
        lines.append(k+' · Dice '+points(e['delta']['dice'])+f" ({e['relative']:+.2%} relative), precision "+
                     points(e['delta']['precision'])+', recall '+points(e['delta']['recall'])+
                     '. Matched training recall · Dice '+points(v['matched'][k]['delta']['dice'])+'.')
    e = v['comparisons'][ref]['estimate']
    mask = min(v['gains'].values())>0
    mechanism = v['matched'][control]['delta']['dice']>0
    t['status'] = 'Supported' if mask and mechanism else 'Mixed' if mask or mechanism else 'Discard'
    t['decision'] = (f"{e['candidate']['dice']:.2%} Dice. {points(e['delta']['dice'])} over block 6. "
                     f"Native mask comparisons {'passed' if mask else 'failed'}. "
                     f"Matched uniform comparison {'passed' if mechanism else 'failed'}.")
    t['next'] = 'Check both training draws before any five-region assignment.'
    lines.append('Against uniform mixing · '+', '.join(
        g+' Dice '+points(value['delta']['dice'])+', recall '+points(value['delta']['recall'])
        for g,value in v['comparisons'][control]['estimate']['regions'].items())+'.')
    return [t['decision'],*lines]


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result
    program['fusion_controls'] = []
    for path in sorted((root/fusion_design.LANE).glob('*/screening.json')):
        folder = path.parent
        parent = slug(folder.name)
        screen = read(path)
        q = screen['question']
        if q!=fusion_design.question(root,parent):
            raise ValueError('Unbound adjacent block evidence')
        history = dict(screening=screen)
        program['fusion_controls'].append(history)
        old = [x['trial'] for x in q['draws']]
        related = [*old,*(x['source_trial'] for x in q['draws'])]
        new = ['controls-'+n for n in old]
        tags = [*new,*related]
        uid = root.name+'-adjacent-'+parent
        title = 'Does spatial weighting improve block 6 and 9 fusion?'
        lines = [q['reason']]
        for name,draw in zip(new,q['draws'],strict=True):
            if name in topics:
                raise ValueError('Duplicate fusion study')
            topic = dict(id=name,area=q['area'],title=title+' · offset '+str(draw['draw']),method='Depth fusion',
                         prior=draw['trial'],related=[k for k in tags if k!=name],effects=[],proposals=[],
                         status='Investigating' if q['eligible'] else 'Closed',decision=q['reason'],
                         prediction='Local weights improve Dice at matched training recall.',
                         control='Compare both single blocks, uniform mixing and spatially shuffled weights.',
                         next='Assign the competing explanations.' if q['eligible'] else 'No fits authorized.')
            topics[name] = topic
            by_area[q['area']]['threads'].append(topic)
            for previous in related:
                topics[previous]['related'].append(name)
            c = draw['changes']['middle']
            lines.append(f"Offset {draw['draw']} · against block 6, Dice {points(c['delta']['dice'])} "
                         f"({c['relative']:+.2%} relative). Matched training recall "
                         f"{points(draw['matched']['middle']['delta']['dice'])}. "
                         +', '.join(g+' '+points(x['dice']) for g,x in c['regions'].items())+'.')
        append(screen['completed'],'Eligibility',title,tags,old,lines,uid+'-screen',path)
        path = folder/'proposal.json'
        if not path.is_file():
            continue
        item = history['proposal'] = read(path)
        v = item['hypotheses']
        fusion_design.validate_plan(v)
        if not q['eligible'] or item['screening']!=digest(screen) or item['response_digest']!=digest(v):
            raise ValueError('Unbound investigator hypothesis')
        for name in new:
            topics[name].update(prediction=v['explanation'],decision=v['question'],next='Review with Valency.')
        append(item['completed'],'Investigator',title,tags,old,
               [v[k] for k in ('question','explanation','alternative','risk')]+v['queries'],uid+'-plan',path)
        path = folder/'review.json'
        if not path.is_file():
            continue
        _,review = fusion_design.authority(root,parent)
        history['review'] = review
        v = review['review']
        for name in new:
            topics[name].update(prediction=v['prediction'],control=v['control'],decision=v['reason'],
                                status='Deferred' if v['action']=='defer' else 'Approved',next=v['reject_if'])
        append(review['completed'],'Valency review',title+' · '+v['action'],tags,old,
               [v[k] for k in ('finding','limitation','reason','prediction','control','reject_if')]+[
                f"{len(v['screening'])} works screened. Included IDs · "+(', '.join(v['sources']) or 'none')+'.'],
               uid+'-review',path)
        path = folder/'jobs.json'
        if not path.is_file():
            continue
        jobs = history['jobs'] = read(path)
        plans = fusion_cycle.registrations(root,parent,jobs)
        if jobs['order']!=new:
            raise ValueError('Wrong draw order')
        append(jobs['created'],'Controlled comparison',title,tags,new,
               [v['prediction'],v['control'],f"Reserve {q['fits']} fits across two draws. "
                'Keep the gated and single-block predictions fixed. Fit uniform and shuffled weighting.'],
               uid+'-registered',path)
        values = {}
        for name,reg in plans.items():
            d = reg['design']
            t = topics[name]
            t.update(status='Registered',trial=name,registration=dict(design=d,identity=digest(reg)),
                     next='Seal both controls in all four folds before scoring.')
            release = checked_result(name,digest(reg))
            if release:
                v = fusion_cycle.verify_result(reg,release)
                t['outcome'] = values[name] = release
                append(release['completed'],'Measured result',t['title'],[name,*related],[name],
                       measured(t,v,d),uid+'-result-'+name,PUBLIC/name/'results.json')
        path = folder/'decision.json'
        if not path.is_file():
            continue
        decision = history['decision'] = read(path)
        if dict(fusion_cycle.verdict(jobs,values),completed=decision['completed'])!=decision:
            raise ValueError('Changed two-draw decision')
        label = 'Eligible for five-region review.' if decision['eligible'] else 'Five-region promotion closed.'
        for name in new:
            topics[name]['next'] = label
        append(decision['completed'],'Paired decision',title,tags,new,[label,
               'Native controls on both draws · '+('pass' if decision['mask_eligible'] else 'fail')+'.',
               'Uniform controls after recall matching · '+('pass' if decision['mechanism'] else 'fail')+'.'],
               uid+'-decision',path)
        path = folder/'report.json'
        if path.is_file():
            report = history['report'] = read(path)
            v = report['review']
            data = fusion_cycle.evidence(q,values,decision)
            if (digest(v)!=report['response_digest'] or digest(decision)!=report['decision']
                    or digest(data)!=report['packet'] or report['evidence']!=fusion_cycle.citations(v,data)):
                raise ValueError('Unbound investigator assessment')
            for name in new:
                topics[name]['next'] = label+' '+v['next_experiment']
            append(report['completed'],'Investigator',title+' · '+v['action'],tags,new,
                   [v[k] for k in ('finding','mechanism','counterexample','limitation','next_experiment',
                                    'control','reject_if')],uid+'-report',path)
