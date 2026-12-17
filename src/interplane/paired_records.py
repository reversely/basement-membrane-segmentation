"""Join the trigger, cost measurement, signed decision, paired scores and research response."""
from nomad_harness.cycle_records import checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, source
from nomad_harness.trial_records import points

from . import evidence_cycle, evidence_design, paired_assessment, paired_cycle, paired_design as design


def criteria(q):
    m,f = q['controls']
    lines = []
    for grid,x in q['grids'].items():
        lines.append(f"{grid.capitalize()} grid · Late average {x['late']['dice']:.2%} Dice. "
                     f"Change against the middle head {points(x['delta'][m])}, "
                     f"final head {points(x['delta'][f])} and split head {points(x['delta']['split'])}.")
    lines.append('Regions beating both constituents on both grids · '+(', '.join(q['common']) or 'none')+'.')
    return lines


def register(topic,path,d,q):
    name = topic['id']
    receipt = read(path)
    root = PUBLIC/name
    reg = read(root/'registration.json')
    if (receipt['name']!=name or receipt['fits']!=d['limits']['max_fits'] or receipt['registration']!=digest(reg)
            or receipt['trigger']!=d['trigger'] or reg['design']!=d or d!=read(root/'design.json')
            or reg['schedules']!=q['schedules'] or reg['pairing']!=q['paired']
            or reg['parent']!=q['registration'] or reg['outcome']!=q['result']
            or reg['protocol']!=source(root/'protocol.md')):
        raise ValueError('Inconsistent pairing trial identity')
    topic.update(trial=name,registration=dict(identity=digest(reg),design=d),status='Registered')
    return receipt,checked_result(name,digest(reg))


def report(t,release,columns,rows,note,append):
    name = t['id']
    cost = release['cost']
    t.update(outcome=release,observations=dict(run=name,source='experiments/'+name+'/results.json',
                                             rows=rows,columns=columns,note=note))
    lines = [t['decision'],note,' · '.join(columns),*[' · '.join(r) for r in rows],
             f"{cost['attempts']} attempts · {cost['cpu_seconds']:.1f} CPU seconds · "
             f"{cost['elapsed_seconds']:.1f} elapsed seconds · {cost['storage']:,} local bytes."]
    append(release['completed'],'Measured result',t['title'],[name,*t['related']],[name],lines,
           name+'-result',PUBLIC/name/'results.json')


def scored(t,release,append):
    r = release['results']
    s = r['summary']
    paired_assessment.validate(r['observations'],s)
    if (r['seal']!=digest(r['predictions']) or r['prediction_met']!=s['decision']['supported']
            or any({p:{f:rows[grid]['prediction'] for f,rows in fields.items()}
                    for p,fields in r['observations'].items()}!=r['predictions'] for grid in s['grids'])):
        raise ValueError('Paired scores do not share the complete prediction lock')
    a,d = s['attribution'],s['decision']
    lo,hi = a['interval']
    verdict = (f"Cross-depth pairing changed overlap Dice by {points(a['effect'])} ({a['relative']:+.2%} relative). "
               f"The paired 95% interval was {points(lo)} to {points(hi)}. ")
    blockers = d['failed']+d['unresolved']
    verdict += ('All advancement conditions passed.' if not blockers else 'Withheld for '+', '.join(blockers)+'.')
    t.update(decision=verdict,status='Supported' if d['supported'] else 'Mixed' if d['score_supported']
             else 'Unresolved' if a['effect']>0 else 'Discard',
             next='Review shared schedules, counterexamples and morphology before proposing another intervention.')
    rows = []
    for g,grid in s['grids'].items():
        for label,c in [*[(p,x[g]) for p,x in s['pairs'].items()],*grid['regions'].items(),('Mean',grid)]:
            v = c['arms']
            rows.append([g.capitalize(),label,*(f"{v[k]['dice']:.2%}" for k in ('u','v','c')),
                         points(c['comparisons'][paired_assessment.PRIMARY]['dice']),
                         points(c['comparisons']['c-minus-u']['matched_recall'])])
    report(t,release,['Grid','Pair or region','Two middle','Two final','Crossed','Balanced Δ','Matched recall Δ vs U'],
           rows,'The two crossed cells were scored separately. U uses two middle heads. The interval describes '
           'five schedule pairs on the same acquisitions. No individual seed enters the leaderboard.',append)


def attach(root,program,topics,by_area,append):
    if program['plan']['policy'].get('kind')!=design.KIND:
        return False
    if not (root/'trigger.json').exists():
        return True
    plan,spec,pilot = design.specification(root)
    q = design.trigger(root)
    prior = q['source_trial']
    trigger = read(root/'trigger.json')
    if trigger['trigger']!=q:
        raise ValueError('Changed late-average trigger')
    topic_id,trial = pilot['trial'],spec['trial']
    branch = root/'pairing'
    if topic_id in topics or trial in topics:
        raise ValueError('Duplicate pairing hypothesis')
    seed = dict(area=spec['area'],cycle=plan['id'],prior=prior,evidence_map=spec['evidence'])
    t = topics[topic_id] = dict(seed,id=topic_id,title=pilot['title'],method='Training-only cost and schedule check',
            prediction='The original heads should reproduce their own projections and cutoffs on training fields.',
            control='Check both grids against independent Dice and recall sweeps before any new fit.',
            related=[prior],effects=[],proposals=[],criterion=criteria(q),
            status='Review' if q['eligible'] else 'Closed',decision=' '.join(criteria(q)),
            next='Check the original schedules and costs.' if q['eligible'] else 'No qualifying score signal.')
    topics[prior]['related'].append(topic_id)
    by_area[spec['area']]['threads'].append(t)
    append(trigger['completed'],'Evidence review',t['title'],[topic_id,prior],[prior],t['criterion'],
           topic_id+'-trigger',root/'trigger.json')
    path = root/'pilot'/'registration.json'
    if not path.exists():
        return True
    records = program['pairing'] = dict(trigger=trigger)
    receipt,release = register(t,path,design.design(root,True,q),q)
    records['pilot'] = receipt
    append(receipt['completed'],'Registration',t['title'],[topic_id,prior],[topic_id],
           ['Ten archived heads and six training maps. No held prediction or new fit.'],topic_id+'-registered',path)
    if not release:
        return True
    question = design.screening(root,q)
    budget = question['forecast']
    m = release['results']['measurement']
    eligible = budget['eligible']
    decision = (f"The rehearsal verified {m['timing']['units']['reference_arm_grids']} operating points. "
                f"The projected {budget['fits']} fits and {budget['held_planes']} held score planes "
                +('fit within the allowance.' if eligible else 'exceed the allowance.'))
    t.update(decision=decision,status='Measured' if eligible else 'Withheld',
             next='Require an investigator decision.' if eligible else 'Hold training at zero fits.')
    rows = []
    for k,label,scale in [('cpu_seconds','CPU hours',3600),('wall_seconds','Elapsed hours',3600),('bytes','GB',1e9)]:
        rows.append([label,*[f"{budget[v][k]/scale:.2f}" for v in ('estimates','request','caps')]])
    report(t,release,['Resource','Estimate','With margin','Allowance'],rows,
           f"Projected from {m['fold']} training only. Extrapolated storage includes ledger and receipt copies. "
           'The first training field supplies the measured proposal and assessment sizes.',append)
    path = branch/'screening.json'
    if not path.exists():
        return True
    screen = read(path)
    if screen['question']!=question:
        raise ValueError('Different cost forecast for admission')
    entry = program.setdefault('evidence',{})['pairing'] = dict(screening=screen)
    new = topics[trial] = dict(seed,id=trial,title=spec['title'],method='Equal training budget across depths',
                status='Review' if eligible else 'Withheld',prediction='The independent depth pairing should beat '
                'the same-depth pairs and preserve continuity.',control='Keep both orientations and both grids. '
                'Compare equal numbers of heads with identical training mass and the same two schedules.',
                next=t['next'],effects=[],proposals=[],decision=decision,related=[prior,topic_id],
                criterion=[*criteria(q),decision])
    by_area[spec['area']]['threads'].append(new)
    for k in new['related']:
        topics[k]['related'].append(trial)
    tags = [trial,prior,topic_id]
    append(screen['completed'],'Cost review',new['title'],tags,[topic_id],new['criterion'],trial+'-screen',path)
    assignment = branch/'assignment.json'
    if not assignment.exists():
        return True
    item = entry['assignment'] = read(assignment)
    v = item['review']
    evidence_design.validate(v)
    if not question['eligible'] or item['screening']!=digest(screen) or item['response_digest']!=digest(v):
        raise ValueError('Different depth pairing review')
    t['next'] = v['reason']
    new.update(status='Approved' if v['action']=='compare' else 'Deferred',decision=v['reason'],
               prediction=v['prediction'],caution=v['counterexample'],next=v['falsifier'])
    append(item['completed'],'Investigator',new['title'],tags,[topic_id],
           [v[k] for k in ('reason','prediction','counterexample','falsifier','limitation')],
           trial+'-review',assignment)
    path = branch/'registration.json'
    if not path.exists():
        return True
    receipt,release = register(new,path,design.design(root,False,q),q)
    entry['registration'] = receipt
    append(receipt['completed'],'Registration',new['title'],tags,[trial],
           [f"{budget['fits']} reserved fits and {q['steps']:,} updates. Ten fixed schedules.",
            f"{budget['training_cutoffs']} training cutoffs and {budget['held_planes']} sealed planes.",
            'The original schedule contributes no estimate. All outer groups must finish before scoring.'],
           trial+'-registered',path)
    if not release:
        return True
    scored(new,release,append)
    path = branch/'interpretation.json'
    if path.exists():
        item = entry['interpretation'] = read(path)
        packet = paired_cycle.measurement(release['results']['summary'])
        v = item['hypotheses']
        evidence_cycle.validate_interpretation(v)
        if (item['outcome']!=release['result_digest'] or item['packet']!=digest(packet)
                or item['response_digest']!=digest(v)):
            raise ValueError('Pairing interpretation belongs to different scores')
        new['next'] = v['question']
        append(item['completed'],'Interpretation',new['title'],tags,[trial],
               [v[k] for k in ('finding','counterexample','mechanism','limitation','question')],
               trial+'-interpretation',path)
    follow = branch/'followup'/'review.json'
    if follow.exists():
        report_row = entry['review'] = read(follow)
        v = report_row['review']
        if report_row['response_digest']!=digest(v) or report_row['interpretation']!=digest(entry['interpretation']):
            raise ValueError('Review belongs to a different paired result')
        new['next'] = v['action'].capitalize()+' · '+v['change']
        append(report_row['completed'],'Literature review',new['title'],tags,[trial],
               [v[k] for k in ('finding','limitation','change','control','prediction','reject_if','prerequisites')],
               trial+'-literature',follow)
    return True
