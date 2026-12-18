"""Reconstruct the scored question, command authority, field evidence and investigator follow-up."""
from . import fixed_board, frontier_design as design, frontier_measure
from .data import MARKED
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, source
from .trial_records import points


METHODS = dict(representation='Separate depth projections',sampling='Local teacher ranks',
               interaction='Depth and rank interaction')
READOUTS = dict(split='Split projection', reversed='Reversed assignment', early='Mean features',
                late='Mean scores', ordered='Sample-order ranks', spatial='Local ranks',
                combined='Split projection with local ranks')
CONTROLS = dict(
    representation='Keep 16 hidden units. Compare the split against both single depths, averaging before '
                   'the head and averaging two trained outputs. Reverse the split to check initialization.',
    sampling='Preserve every training row and weight. Compare ranking within image cores against the '
             'same group sizes in sample order, the original teacher ranks and removal of hard weighting.',
    interaction='Compare the joint change with both successful singles and their shared parent. Measure '
                'the difference between the observed joint gain and the sum of both individual gains.')


def evidence(q):
    if q['prior']:
        return [f"{k.capitalize()} changed Dice by {points(x['comparison']['delta']['dice'])}. "
                +('Every required comparison passed.' if x['comparison']['supported'] else
                  'The required comparisons failed against '+', '.join(x['comparison']['failed'])+'.')
                for k,x in q['prior'].items()]
    signal = q['signals']['depth' if q['branch']=='representation' else 'examples']
    with_loss,plain = (signal['contrasts'][k] for k in ('centerline','untreated'))
    return [
        f"The active model reached {q['score']['dice']:.2%} Dice on nine reused drawings in five regions. "
        f"Precision was {q['score']['precision']:.2%} and recall {q['score']['recall']:.2%}.",
        'Including the tested factor changed Dice by '+points(with_loss['delta']['dice'])+
        ' with centerline supervision and '+points(plain['delta']['dice'])+' without it.',
        'Recall fell in both comparisons in '+(', '.join(signal['regional_losses']) or 'no region')+'.',
        'Paired regional recall changes with and without centerline supervision. '+
        ' · '.join(g+' '+points(v['recall'])+' / '+points(plain['regions'][g]['recall'])
                   for g,v in with_loss['regions'].items())+'.']


def measured(t,d,release):
    r = release['results']
    if r.get('unresolved'):
        if r['fields'] or r['fits'] or r['prediction_met'] is not None:
            raise ValueError('Unresolved evidence carries an efficacy claim')
        text = 'The training manipulation failed in '+', '.join(r['unresolved'])+'. No model was fitted.'
        t.update(status='Unresolved',decision=text)
        return [text]
    frontier_measure.validate(d,r)
    lines,rows = [],[]
    t['outcome'] = release
    t['arm_scores'] = []
    for grid in GRIDS:
        scores = r if grid=='overlap' else r[grid]
        primary,base = (key(d[k],grid) for k in ('primary','baseline'))
        scope = 'Five regions · '+grid.capitalize()
        if grid=='overlap':
            for arm in d['arms']:
                label = key(arm,grid)
                role = 'Primary' if label==primary else 'Diagnostic' if arm in d['diagnostics'] else 'Control'
                effect = fixed_board.paired(r['fields'],label,base)
                prior = scores['comparisons'][base if label==primary else label]['estimate']
                if effect['candidate']!=prior['candidate' if label==primary else 'parent']:
                    raise ValueError('Arm score differs from registered comparison')
                t['arm_scores'].append(dict(arm=label,role=role,title=READOUTS[arm],scores=effect['candidate'],
                                            delta=effect['delta'],relative=effect['relative'],wins=effect['wins']))
        for c,item in sorted(scores['comparisons'].items(),key=lambda pair:pair[0]==base):
            t['effects'].append(dict(name=primary+' vs '+c,scope=scope,trial=t['id'],run=t['id'],
                                     evidence='results.json',diagnostic=item['metrics'],**item['estimate']))
        effect = scores['comparisons'][base]['estimate']
        detail = scores['details']
        lines.append(f"{grid.capitalize()} Dice {effect['parent']['dice']:.2%} → {effect['candidate']['dice']:.2%} "
                     f"({points(effect['delta']['dice'])}, {effect['relative']:+.2%} relative). "
                     f"Precision {points(effect['delta']['precision'])} and recall {points(effect['delta']['recall'])}. "
                     f"Mean longest omission changed by {detail['omissions']['mean']:+.2f} nm.")
        for f,v in sorted(detail['fields'].items()):
            other = detail['matched']['fields'][f]
            rows.append([grid.capitalize(),MARKED[f]['group'],f,points(v['dice']),points(v['precision']),
                         points(v['recall']),points(other['recall']),f"{detail['omissions']['fields'][f]:+.2f}"])
        lines.append(f"{grid.capitalize()} regional Dice changes. "+' · '.join(
            g+' '+points(row['delta']['dice']) for g,row in effect['regions'].items())+'.')
    test = r['decision']
    status = 'Supported' if test['supported'] else 'Mixed' if test['delta']['dice']>0 else 'Discard'
    outcome = ('The primary beat every required overlap comparator.' if test['supported']
               else 'The primary did not beat '+', '.join(test['failed'])+'.')
    if d['branch']=='representation':
        late = next(x for x in t['arm_scores'] if x['arm']==key('late','overlap'))
        outcome += (f" Averaging the two single-depth scores reached {late['scores']['dice']:.2%} Dice "
                    f"({points(late['delta']['dice'])} vs the parent). It was a registered control. "
                    "All three trained arms inherited the original weights, so no weight reassignment was required.")
        outcome += ' Recovery '+('passed' if test['recovery'] else 'failed')+' the field and region checks.'
        outcome += ' Reversing the initialized columns changed Dice by '+points(test['swapped']['dice'])+'.'
    if d['branch']=='sampling':
        flags = [k for k,v in test['tradeoffs'].items() if v]
        outcome += ' The recall prediction '+('passed.' if test['recovery'] else 'failed.')
        if flags:
            outcome += ' Trade-offs include '+', '.join(flags)+'.'
    if d['branch']=='interaction':
        outcome += ' The Dice interaction was '+points(test['interaction']['dice'])+'.'
    t.update(status=status,decision=lines[2]+' '+outcome,next='Review the measured counterexamples.',
             observations=dict(run=t['id'],evidence='results.json',rows=rows,
                  columns=['Grid','Region','Field','Dice Δ','Precision Δ','Recall Δ','Matched recall Δ','Gap Δ nm'],
                  note='Changes use the active joint classifier as control. Matched recall uses a second training-only '
                       'cutoff. Negative gap changes indicate shorter omissions. Fields are reused.'))
    cost = release['cost']
    return [outcome,*lines,f"{cost['elapsed_seconds']/60:.1f} elapsed minutes across {cost['attempts']} job attempts."]


def branch_record(root,program,topics,by_area,append,branch,spec):
    from .cycle_records import checked_result
    path = root/branch
    screen = read(path/'screening.json')
    q = design.screen(root,branch)
    name = spec['trial']
    if screen['question']!=q or name in topics:
        raise ValueError('Changed trigger or duplicate joint question')
    related = [q['source_trial'],*(v['trial'] for v in q['prior'].values())]
    for other in related:
        topics[other]['related'].append(name)
    lines = evidence(q)
    signal = q['signals']['depth' if branch=='representation' else 'examples'] if not q['prior'] else None
    t = dict(id=name,title=spec['title'],area=spec['area'],method=METHODS[branch],prior=related[0],
             related=related,effects=[],proposals=[],decision=' '.join(lines),
             status='Review' if q['eligible'] else 'Closed',control=CONTROLS[branch],
             trigger=dict(current=q['score'],archive=q['archive'],evidence=lines,signal=signal,
                          arms=q['arms'],fits=q['fits'],branch=branch),
             prediction='Beat every required control on equal-region overlap Dice.',
             next='Assess cost and fit to the evidence.' if q['eligible'] else 'The admission criterion failed.')
    topics[name] = t
    by_area[t['area']]['threads'].append(t)
    tags = [name,*related]
    events = program.setdefault('readouts',{}).setdefault(branch,dict(screening=screen))
    append(screen['completed'],'Evidence review',t['title'],tags,related,lines,
           name+'-screening',path/'screening.json')
    if not (path/'assignment.json').is_file():
        return
    _,assignment = design.authority(root,branch)
    events['assignment'] = assignment
    v = assignment['review']
    approve = v['action']=='compare'
    t.update(status='Approved' if approve else 'Deferred',prediction=v['prediction'],decision=v['reason'],
             falsifier=v['falsifier'],caution=v['counterexample'],
             next='Register all folds and controls.' if approve else v['falsifier'])
    append(assignment['completed'],'Investigator','Review the '+branch+' comparison',tags,related,
           [v[k] for k in ('reason','prediction','counterexample','falsifier','limitation')],
           name+'-admit',path/'assignment.json')
    if not (path/'registration.json').is_file():
        return
    registry = read(path/'registration.json')
    registration = read(PUBLIC/name/'registration.json')
    d = design.design(root,branch)
    identity = digest(registration)
    if (registry['registration']!=identity or registry['name']!=name or registration['design']!=d
            or d!=read(PUBLIC/name/'design.json') or registration['protocol']!=source(PUBLIC/name/'protocol.md')
            or registration['parent']!=q['registration'] or registry['assignment']!=digest(assignment)):
        raise ValueError('Changed signed readout registration')
    t.update(trial=name,status='Registered',registration=dict(identity=identity,design=d),
             next='Complete every fit and seal both prediction grids before measuring agreement.')
    append(registry['completed'],'Registration',METHODS[branch]+' · '+str(d['fits'])+' fits',tags,[name],[
        'Locked primary '+d['primary']+'. Newly scored arms include '+', '.join(d['arms'])+'.',
        'Active comparator '+d['baseline']+'. The unchanged model, archived overlap and registered removals '
        'keep their original fitted states and training cutoffs.',v['falsifier']],name+'-registered',path/'registration.json')
    release = checked_result(name,identity)
    if not release:
        return
    append(release['completed'],'Measured result',t['title'],tags,[name],measured(t,d,release),
           name+'-measured',PUBLIC/name/'results.json')
    if not (path/'interpretation.json').is_file():
        return
    item = events['interpretation'] = read(path/'interpretation.json')
    v = item['hypotheses']
    if (item['packet']!=digest(frontier_measure.packet(d,release['results'])) or digest(v)!=item['response_digest']
            or item['outcome']!=release['result_digest']):
        raise ValueError('Investigator reviewed a different outcome')
    t['next'] = v['question']
    append(item['completed'],'Interpretation','Review the '+branch+' result',tags,[name],
           [v[k] for k in ('finding','counterexample','mechanism','limitation','question')],
           name+'-interpret',path/'interpretation.json')
    follow = path/'followup'/'review.json'
    if follow.is_file():
        report = events['review'] = read(follow)
        v = report['review']
        if report['response_digest']!=digest(v) or report['interpretation']!=digest(item):
            raise ValueError('Unbound readout literature review')
        t['next'] = v['action'].capitalize()+' · '+v['change']
        append(report['completed'],'Valency review','Follow the '+branch+' evidence',tags,[name],
               [v[k] for k in ('finding','limitation','change','prediction','control','reject_if','prerequisites')],
               name+'-followup',follow)


def attach(root,program,topics,by_area,append):
    policy = program['plan']['policy']
    if policy.get('kind')!=design.KIND:
        return False
    for k,spec in policy['experiments'].items():
        if (root/k/'screening.json').is_file():
            branch_record(root,program,topics,by_area,append,k,spec)
    return True


def ranked(topics,archive):
    for t in topics.values():
        d = t.get('registration',{}).get('design',{})
        if d.get('operator')!=design.KIND or 'outcome' not in t:
            continue
        r = t['outcome']['results']
        if d['search']!='all' or d['study']!=archive['run'] or d['parent']!='W+E':
            raise ValueError('Wrong fixed comparison scope')
        anchor = topics[d['source_trial']]['outcome']['results']
        previous = {v['arm']:topics[v['trial']]['outcome']['results'] for v in d['prior'].values()}
        for f,row in r['fields'].items():
            counts = row['metrics'][r['reference']]['whole']
            if any(counts[k]!=archive['fields'][f]['changed'][k] for k in ('painted','intersection','predicted')):
                raise ValueError('Different archive reference')
            for arm in set(d['controls'])-set(d['arms']):
                old = previous.get(arm,anchor)['fields'][f]
                for grid in GRIDS:
                    label = key(arm,grid)
                    if any(row[k][label]!=old[k][label] for k in ('metrics','thresholds','extra')):
                        raise ValueError('Different single change or control in fixed comparison')
        scores = {k:v['estimate']['delta']['dice'] for k,v in r['comparisons'].items()
                  if k.removeprefix('overlap-') not in d['diagnostics']}
        archived = r['comparisons'][r['reference']]
        e = archived['estimate']
        if (e['parent']!=archive['estimate']['candidate'] or (min(scores.values())>0)!=r['prediction_met']
                or fixed_board.paired(r['fields'],r['candidate'],r['reference'])!=e):
            raise ValueError('Different archive gain or decision')
        yield dict(trial=t['id'],title=t['title'],arm=r['candidate'],completed=t['outcome']['completed'],
                   controls=scores,supported=r['prediction_met'],primary=True,reference=e['parent'],
                   diagnostics=archived['metrics'],**{k:v for k,v in e.items() if k!='parent'})
