"""Publish the combination decision, assignment, matched outcomes and investigator report."""
from . import transfer_design
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result
    from .transfer_cycle import brief, findings
    program['transfers'] = []
    for path in sorted((root/'transfers').glob('*/screening.json')):
        parent = slug(path.parent.name)
        s = read(path)
        if s!=transfer_design.screen(parent):
            raise ValueError('Changed transfer screening evidence')
        item = dict(screening=s)
        program['transfers'].append(item)
        child = 'five-'+parent
        related = [parent,'interactions',*s['singles'].values()]
        eligible = s['admitted']
        base = topics[parent]
        detail = [k+' gained at least '+points(s['eligible'][k]['minimum'])+
                  ' against the best single and each one-factor removal.' for k in eligible]
        if not detail:
            detail = ['No combination beat the strongest single and every single-factor removal. '
                      'This comparison cannot authorize a five-region combination.']
        append(base['outcome']['completed'],'Eligibility','Combination eligibility · '+parent,
               [parent,'interactions'],[parent],detail,'transfer-screen-'+parent,path)
        assignment = path.parent/'assignment.json'
        if not assignment.is_file():
            continue
        a = item['assignment'] = read(assignment)
        _,policy = transfer_design.policy(root)
        review = a['review']
        if (a['screening']!=s or a['policy']!=policy or digest(review)!=a['response_digest']
                or a['packet']!=digest(brief(s)) or review['primary']!=s['primary']):
            raise ValueError('Unbound transfer interpretation')
        title = 'Five regions · Which combinations transfer?'
        t = dict(id=child,title=title,area=base['area'],method='Joint training',status='Assigned',
                 prior=parent,related=related,prediction=review['prediction'],control=review['control'],
                 decision=f"{len(eligible)} candidates. The primary is {s['primary']}. "
                          f"{s['fits']} fits are required after all single-factor results are released.",
                 next=review['reject_if'],effects=[],proposals=[])
        topics[child] = t
        for k in related:
            if k in topics and child not in topics[k]['related']:
                topics[k]['related'].append(child)
        by_area[t['area']]['threads'].append(t)
        append(a['completed'],'Five-region assignment','Assess combinations on all regions · '+parent,
               [child,parent],[parent],[t['decision'],review['prediction'],review['alternative'],
               review['counterexample'],review['control'],review['reject_if']],'transfer-plan-'+parent,assignment)
        folder = PUBLIC/child
        if not (folder/'registration.json').is_file():
            continue
        plan = read(folder/'registration.json')
        d = plan['design']
        if (d!=transfer_design.design(root,a) or d!=read(folder/'design.json')
                or plan['protocol']!=source(folder/'protocol.md')):
            raise ValueError('Changed transfer registration')
        t.update(trial=child,registration=dict(design=d,identity=digest(plan)),status='Registered')
        release = checked_result(child,digest(plan))
        if not release:
            continue
        r = release['results']
        packet = findings(s,r)
        t['outcome'] = release
        details = []
        supported = [arm for arm,v in packet['cases'].items() if v['supported']]
        if (set(supported)!=set(r['supported']) or len(supported)!=len(r['supported'])
                or (r['candidate'] in supported)!=r['prediction_met']):
            raise ValueError('Joint decisions differ from the registered comparisons')
        for arm,case in sorted(r['cases'].items(),key=lambda kv:(kv[0]==r['candidate'],kv[0])):
            for grid,v in [('Original',case['original']),('Overlap',case)]:
                for other in sorted(v['control'],key=lambda k:(k==v['reference'],k)):
                    contrast = v['comparisons'][other]
                    t['effects'].append(dict(name=v['candidate']+' vs '+other,scope='Fixed · Five regions · '+grid,
                        run=child,trial=child,evidence='results.json',diagnostic=contrast['metrics'],**contrast['estimate']))
            x = case['comparisons'][case['reference']]['estimate']
            effects = packet['cases'][arm]
            closest = min(effects['gains'],key=lambda k:(effects['gains'][k],k))
            details.append(f"{arm} reached {x['candidate']['dice']:.2%} Dice. "
                           f"{points(x['delta']['dice'])} against archive ({x['relative']:+.2%} relative). "
                           f"{x['wins']} regions improved. {points(effects['gains'][closest])} against "
                           f"the strongest required comparison, {closest}.")
        t['decision'] = f"Primary result · {details[-1]} {len(r['supported'])} of {len(eligible)} combinations supported."
        if supported:
            top = min(supported,key=lambda a:(-packet['cases'][a]['scores']['dice'],a))
            result = packet['cases'][top]
            scores = result['scores']
            if top!=r['candidate']:
                t['decision'] += (f" Best supported secondary · {top} at {scores['dice']:.2%} Dice, "
                                  f"{scores['precision']:.2%} precision and {scores['recall']:.2%} recall.")
            details.insert(-1,top+' against archived overlap · '+', '.join(
                f"{g} Dice {points(v['dice'])}, recall {points(v['recall'])}, "
                f"longest omission {result['omission_change_nm'][g]:+.1f} nm" for g,v in result['regions'].items())+'.')
            details.insert(-1,top+' · '+', '.join(f"{k} {points(result['diagnostics'][k])}"
                for k in ('R','F','P','Q10'))+'. Original-grid gain '+points(result['original_gain'])+
                '. Change in gain after overlap '+points(result['grid_interaction'])+'.')
        t['status'] = 'Supported' if r['prediction_met'] else 'Mixed' if r['supported'] or r['mask_gain'] else 'Discard'
        append(release['completed'],'Measured result','Results · '+title,[child,parent],[child],
               [t['decision'],*details[:-1]],'transfer-result-'+parent,folder/'results.json')
        path = assignment.parent/'report.json'
        if path.is_file():
            report = item['report'] = read(path)
            if (report['packet']!=digest(packet) or report['outcome']!=release['result_digest']
                    or report['registration']!=digest(plan) or report['screening']!=s or report['policy']!=policy
                    or report['response_digest']!=digest(report['review'])):
                raise ValueError('Unbound five-region combination report')
            t['next'] = report['review']['next_experiment']
            append(report['completed'],'Five-region interpretation','Interpret · '+title,[child,parent],[child],
                   list(report['review'].values()),'transfer-report-'+parent,path)
