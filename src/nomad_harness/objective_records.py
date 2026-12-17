"""Rebuild the objective comparisons from native counts for the investigator, journal and ranking."""
from statistics import mean

from . import objective_design, objective_measure
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def standalone(reg):
    d = reg['design']
    previous,prior = objective_design.released(d['objective'])
    if digest(previous)!=reg['objective']:
        raise ValueError('Different objective-alone registration')
    control = 'overlap-unchanged'
    item = prior['comparisons'][control]
    changes = {f:v['extra'][prior['candidate']]-v['extra'][control] for f,v in prior['fields'].items()}
    grouped = {g:mean(v for f,v in changes.items() if MARKED[f]['group']==g) for g in GROUPS}
    return dict(delta=item['estimate']['delta'],diagnostics={k:item['metrics'][k] for k in ('F','P','Err','Q10')},
                omission_nm=dict(field_mean=mean(changes.values()),region_mean=mean(grouped.values()),regions=grouped))


def findings(reg,r):
    d = reg['design']
    primary = key(d['primary'],'overlap')
    if (set(r['fields'])!=set(MARKED) or set(r['cases'])!={key(a,'overlap') for a in d['admitted']}
            or len(d['admitted'])!=len(r['cases']) or set(r['fits'])!=set(GROUPS)
            or any(set(v)!=set(d['arms']) for v in r['fits'].values())
            or r['candidate']!=primary or any(r[k]!=r['cases'][primary][k]
                for k in ('candidate','control','reference','comparisons','mask_gain','prediction_met'))):
        raise ValueError('Missing cells, fields, fits or incorrect primary')
    cases = {}
    for a in d['admitted']:
        name = key(a,'overlap')
        trial = r['cases'][name]
        for grid in GRIDS:
            v = trial if grid=='overlap' else trial['original']
            effects,report = objective_measure.contrasts(r['fields'],d,a,grid)
            if (any(v[k]!=x for k,x in report.items()) or set(v['comparisons'])!=set(effects)
                    or any(v['comparisons'][k]['estimate']!=x for k,x in effects.items())):
                raise ValueError('Published interaction differs from paired native measurements')
        ref = trial['reference']
        raw = trial['comparisons'][ref]['estimate']
        base = trial['untreated']
        summaries = {}
        for k in {ref,base,key(d['champion'],'overlap')}:
            item = trial['comparisons'][k]
            est = item['estimate']
            summaries[k] = dict(delta=est['delta'],relative=est['relative'],
                regions={g:j['delta'] for g,j in est['regions'].items()},
                diagnostics={m:item['metrics'][m] for m in ('F','P','Err','Q10','R')},
                omission_nm=trial['omissions'][k]['regions'],
                field_mean_nm=mean(trial['omissions'][k]['fields'].values()),
                region_mean_nm=trial['omissions'][k]['mean'])
        original = trial['original']
        cases[name] = dict(supported=trial['prediction_met'],scores=raw['candidate'],untreated=base,
            controls={k:row['estimate']['delta']['dice'] for k,row in trial['comparisons'].items()},
            interaction=trial['interaction'],original_interaction=original['interaction']['delta'],
            original_gain=original['comparisons'][original['reference']]['estimate']['delta']['dice'],
            comparisons=summaries)
    if sorted(r['supported'])!=sorted(k for k,v in cases.items() if v['supported']):
        raise ValueError('Unexpected supported objective case')
    return dict(primary=primary,champion=key(d['champion'],'overlap'),sites=d['sites'],
                objective_alone=standalone(reg),cases=cases)


def effects(t,r,packet):
    rows = []
    for a in sorted(r['cases'],key=lambda k:(k==r['candidate'],k)):
        case = r['cases'][a]
        for grid,v in [('Original',case['original']),('Overlap',case)]:
            for k in sorted(v['control'],key=lambda k:(k==v['reference'],k)):
                item = v['comparisons'][k]
                t['effects'].append(dict(name=v['candidate']+' vs '+k,scope='Fixed · Five regions · '+grid,
                    run=t['id'],trial=t['id'],evidence='results.json',diagnostic=item['metrics'],**item['estimate']))
        s = packet['cases'][a]
        metrics = s['scores']
        contrast = s['comparisons'][case['reference']]
        hardest = min(s['controls'],key=lambda k:(s['controls'][k],k))
        rows.append(f"{a} · {metrics['dice']:.2%} Dice, {metrics['precision']:.2%} precision, "
                    f"{metrics['recall']:.2%} recall. {points(contrast['delta']['dice'])} against archive "
                    f"({contrast['relative']:+.2%} relative). {points(s['controls'][hardest])} against {hardest}. "
                    f"Interaction {points(s['interaction']['delta']['dice'])}. "
                    +('Passed all controls.' if s['supported'] else 'Did not pass all controls.'))
    t['status'] = 'Supported' if r['prediction_met'] else 'Mixed' if r['supported'] or r['mask_gain'] else 'Discard'
    t['decision'] = f"Primary · {rows[-1]} {len(r['supported'])} of {len(rows)} passed."
    winner = min(r['supported'],key=lambda k:(-packet['cases'][k]['scores']['dice'],k),default=r['candidate'])
    s = packet['cases'][winner]
    main = s['comparisons'][packet['champion']]
    return [t['decision'],*rows[:-1],
        winner+' against '+packet['champion']+' · '+', '.join(
            f"{g} Dice {points(delta['dice'])}, recall {points(delta['recall'])}, longest omission "
            f"{main['omission_nm'][g]:+.1f} nm" for g,delta in main['regions'].items())+'.',
        'Recovery '+points(main['diagnostics']['R'])+', faint reach '+points(main['diagnostics']['F'])+
        ', route preference '+points(main['diagnostics']['P'])+', ten-slot retrieval '+points(main['diagnostics']['Q10'])+
        '. Original-grid interaction '+points(s['original_interaction']['dice'])+'.']


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result
    program['objective_matrix'] = []
    for path in sorted((root/'objective-matrix').glob('*/screening.json')):
        folder = path.parent
        name = slug(folder.name)
        screen = read(path)
        q = screen['question']
        parent,sites = q['parent'],q['sites']
        if (name!=objective_design.study_name(parent,sites) or name in topics
                or q!=objective_design.screen(root,parent,sites)):
            raise ValueError('Unbound objective matrix question')
        history = dict(screening=screen)
        program['objective_matrix'].append(history)
        related = [q['base'],q['objective'],q['implementation']]
        tags = [name,*related]
        title = 'Can '+sites+' supervision improve the joint classifier?'
        prefix = root.name+'-interaction-'+name
        t = dict(id=name,area=q['area'],title=title,method='Objective interaction',prior=q['base'],related=related,
                 effects=[],proposals=[],decision=q['reason'],status='Investigating' if q['eligible'] else 'Closed',
                 prediction='The objective improves the strongest untreated classifier after matching all modifiers.',
                 control='Compare the same combinations with and without the objective.',
                 next='Review the registered interaction.' if q['eligible'] else 'No new fits authorized.')
        topics[name] = t
        by_area[q['area']]['threads'].append(t)
        for topic in related:
            topics[topic]['related'].append(name)
        append(screen['completed'],'Eligibility',title,tags,related[:2],
               [q['reason'],'Objective alone · '+', '.join(k+' '+points(v) for k,v in q['objective_changes'].items()),
                q['objective_verdict']['next_experiment'],q['interaction_verdict']['next_experiment']],
               prefix+'-screen',path)
        path = folder/'proposal.json'
        if not path.is_file():
            continue
        proposal = history['proposal'] = read(path)
        v = proposal['hypotheses']
        if not q['eligible'] or proposal['screening']!=digest(screen) or proposal['response_digest']!=digest(v):
            raise ValueError('Changed investigator question')
        t.update(prediction=v['interaction'],decision=v['question'],next='Review both explanations with Valency.')
        append(proposal['completed'],'Investigator',title,tags,related[:2],
               [v[k] for k in ('question','interaction','alternative','risk')]+v['queries'],prefix+'-plan',path)
        path = folder/'review.json'
        if not path.is_file():
            continue
        _,response = objective_design.decision(root,parent,sites)
        history['review'] = response
        v = response['review']
        t.update(control=v['control'],prediction=v['prediction'],decision=v['reason'],
                 status='Approved' if v['action']=='compare' else 'Deferred',next=v['reject_if'])
        append(response['completed'],'Valency review',title+' · '+v['action'],tags,related[:2],
               [v[k] for k in ('finding','limitation','reason','prediction','control','reject_if')]+[
                f"{len(v['screening'])} works screened. Included IDs · "+(', '.join(v['sources']) or 'none')+'.'],
               prefix+'-review',path)
        path = folder/'job.json'
        if not path.is_file():
            continue
        job = history['job'] = read(path)
        experiment = PUBLIC/name
        reg = read(experiment/'registration.json')
        d = objective_design.design(root,parent,sites)
        if (reg['design']!=d or d!=read(experiment/'design.json') or name!=job['name']
                or job['registration']!=digest(reg) or reg['protocol']!=source(experiment/'protocol.md')
                or reg['screening']!=digest(q) or reg['parent']!=q['registered'] or reg['objective']!=q['loss_registration']):
            raise ValueError('Changed registered objective matrix')
        t.update(status='Registered',trial=name,registration=dict(design=d,identity=digest(reg)),
                 next='Evaluate all combinations and their controls after all predictions are sealed.')
        baseline = standalone(reg)['omission_nm']
        append(job['created'],'Controlled comparison',title,tags,[name],[v['prediction'],v['control'],
            f"Objective alone · longest omission {baseline['field_mean']:+.2f} nm across fields, "
            f"{baseline['region_mean']:+.2f} nm across regions. Each support type must qualify separately.",
            f"Primary · {d['primary']}. {len(d['admitted'])} comparisons, {len(d['arms'])} distinct new models, "
            f"{d['fits']} fits across five regions. Use the original grid as a secondary measurement."],
            prefix+'-registered',path)
        outcome = checked_result(name,digest(reg))
        if not outcome:
            continue
        t['outcome'] = outcome
        r = outcome['results']
        data = findings(reg,r)
        lines = effects(t,r,data)
        t['next'] = 'Review interactions, reversals and missed sections of membrane.'
        append(outcome['completed'],'Measured result',title,tags,[name],lines,prefix+'-results',experiment/'results.json')
        path = folder/'report.json'
        if path.is_file():
            report = history['report'] = read(path)
            objective_design.verify(reg,r,report,data)
            v = report['review']
            t['next'] = v['action'].capitalize()+' · '+v['next_experiment']
            append(report['completed'],'Investigator',title+' · '+v['action'],tags,[name],
                   [v[k] for k in ('finding','interaction','contrary','risk','limitation','next_experiment',
                                    'control','reject_if')],prefix+'-report',path)


def ranked(topics,archive):
    for t in topics.values():
        d = t.get('registration',{}).get('design',{})
        if d.get('operator')!='objective-matrix' or 'outcome' not in t:
            continue
        release = t['outcome']
        r = release['results']
        if d['search']!='all' or d['study']!=archive['run'] or d['parent']!='W+E' or set(r['fields'])!=set(MARKED):
            raise ValueError('Different objective comparison scope')
        sources = {k:topics[d[k]]['outcome']['results']['fields'] for k in ('source_trial','objective')}
        for arm,case in r['cases'].items():
            for f,row in r['fields'].items():
                ref = row['metrics'][case['reference']]['whole']
                if (any(ref[k]!=archive['fields'][f]['changed'][k] for k in ('painted','predicted','intersection'))
                        or any(ref['painted']!=row['metrics'][k]['whole']['painted'] for k in [arm,*case['control']])):
                    raise ValueError('Different drawings or archive mask')
                for k in case['control']:
                    base = k.removeprefix('overlap-')
                    if base in d['parents']:
                        continue
                    old = 'overlap-penalty' if base=='centerline' else k
                    prior = sources['objective' if base==d['sites'] else 'source_trial'][f]
                    if any(row[m][k]!=prior[m][old] for m in ('metrics','extra','thresholds')):
                        raise ValueError('Changed reference for a published objective crossing')
            gains = {k:v['estimate']['delta']['dice'] for k,v in case['comparisons'].items()}
            ref = case['comparisons'][case['reference']]
            e = ref['estimate']
            if e['parent']!=archive['estimate']['candidate'] or (min(gains.values())>0)!=case['prediction_met']:
                raise ValueError('Different baseline or support')
            yield dict(trial=t['id'],title=t['title'],arm=arm,completed=release['completed'],controls=gains,
                       supported=case['prediction_met'],primary=arm==r['candidate'],reference=e['parent'],
                       diagnostics=ref['metrics'],**{k:v for k,v in e.items() if k!='parent'})
