"""Published comparison decisions and a separate read-only view of local progress."""
import json

from .valency import AREAS, digest, slug


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def points(value):
    return 'Unavailable' if value is None else f'{value*100:+.3f} pp'


def attach(topic, ideas):
    identifier = slug(topic['trial'])
    directory = AREAS.parent/'experiments'/identifier
    plan = read(directory/'registration.json')
    design = plan['design']
    idea = ideas[identifier]
    original = {k:v for k,v in idea.items() if k not in ('stage_label','round')}
    if (design!=read(directory/'design.json') or design['proposal']!=identifier
            or plan['review']['proposal']!=digest(original)
            or plan['protocol']!=digest((directory/'protocol.md').read_text(encoding='utf-8'))):
        raise ValueError('Trial registration and proposal disagree for '+identifier)
    idea.update(stage='registered',stage_label='Registered',result_thread=topic['id'])
    if identifier not in topic['proposals']:
        topic['proposals'].append(identifier)
    topic['registration'] = dict(design=design,identity=digest(plan))
    path = directory/'results.json'
    if not path.exists():
        return
    record = read(path)
    result = record['results']
    if record['registration']!=digest(plan) or record['result_digest']!=digest(result):
        raise ValueError('Changed trial outcome for '+identifier)
    topic['outcome'] = record
    if design['operator']=='contributors':
        measures = result['evidence']
        rows = []
        for k in ('all','contained','reflected'):
            summary = measures['scopes'][k]
            for group,r in [*summary['regions'].items(),('Mean',summary['mean'])]:
                rows.append([k.title(),group,points(r['marked']),points(r['unmarked']),
                             summary['signs'].get(group,summary['decision'])])
        topic['observations'] = dict(run=design['study'],evidence='grid-interventions.json',
            columns=['Input pairs','Region','Marked coverage','Unmarked avoided','Result'],
            rows=rows,note='Center relative to edge. Positive values mean more marked tissue recovered '
                           'or fewer unmarked predictions. These are class rates. No new mask was selected.')
        if not measures['release_weighting']:
            for name in topic['conditional_proposals']:
                ideas[name].update(stage='withheld',stage_label='Withheld',outcome=topic['decision'],
                                   result_thread=topic['id'])
    else:
        training(topic,design,result)
    idea.update(stage='measured',stage_label='Measured',outcome=topic['decision'])


def training(topic,design,result):
    name = topic['trial']
    candidate,control = result['candidate'], result['control']
    course = design['operator']=='course'
    scope = design['search']+' excluded · '+('Overlapping' if course else 'Original')+' grid'
    def add(label,paired,diagnostic=None,subtitle=scope):
        row = dict(name=label,run=name,evidence='results.json',trial=name,scope=subtitle,**paired)
        if diagnostic is not None:
            row['diagnostic'] = diagnostic
        topic['effects'].append(row)
    add(control.capitalize()+' vs parent',result['control_effect'])
    if course:
        for arm,stats in result['original_grid'].items():
            add(arm.capitalize()+' vs parent',stats,subtitle=design['search']+' excluded · Original grid')
        add(candidate.capitalize()+' vs '+control,result['original_control'],
            subtitle=design['search']+' excluded · Original grid')
    for comparator in (control,'parent'):
        v = result['comparisons'][comparator]
        add(candidate.capitalize()+' vs '+comparator,v['estimate'],v['metrics'])
    gains = result['comparisons']
    parent = gains['parent']['estimate']
    benefit = parent['delta']['dice']
    first = (f"{candidate.capitalize()} changed Dice by {points(benefit)} against the parent "
             f"({parent['relative']:+.2%} relative) and {points(gains[control]['estimate']['delta']['dice'])} "
             f"against {control}. ")
    if course:
        d = result['omission_mean_nm']
        second = f"Mean longest missed length changed by {d['parent']:+.1f} nm against the parent and {d[control]:+.1f} nm against permutation."
        rows = [[g,*[f"{result['omission_regions_nm'][k][g]:+.1f}" for k in ('parent',control)]]
                for g in result['omission_regions_nm']['parent']]
        topic['observations'] = dict(run=design['study'],evidence='grid-interventions.json',rows=rows,
            columns=['Region','vs uniform (nm)','vs permutation (nm)'],
            note='Negative values indicate shorter missed stretches. These are model omissions along the drawing.')
    elif design['operator']=='head':
        second = (f"Dice increased in {parent['wins']} of {len(parent['regions'])} regions versus the original "
                  f"classifier. Recall changed by {points(parent['delta']['recall'])}.")
    else:
        key,label = {'depth':('P','Route preference'),'examples':('precision','Precision'),
                     'intensity':('F','Faint reach')}[design['operator']]
        second = (f"{label} changed by {points(gains['parent']['metrics'][key])} against the parent "
                  f"and {points(gains[control]['metrics'][key])} against {control}.")
    topic['decision'] = first+second
    topic['status'] = ('Supported' if result['prediction_met'] else 'Mixed'
                       if result['mask_gain'] or result['mechanism_gain'] or benefit>0 else 'Discard')


def replacements(record):
    """Only a verified successor to this exact registration can retire an earlier failure."""
    return {(t['trial'],t['registration']['identity']):t['superseded_by']
            for a in record['areas'] for t in a['threads'] if t.get('superseded_by') and 'outcome' not in t}


def classify(trials,running,successors):
    for task in trials:
        successor = successors.get((task['id'],task['registration']))
        if task['status']=='blocked' and successor:
            task.update(ledger_status='blocked',status='superseded',superseded_by=successor)
        elif task['status']=='running' and task['id'] not in running:
            task.update(ledger_status='running',status='interrupted')


def capacity_queue(programs,cycles,commands,trials):
    """Show capacity waits only while the owning controller and registration are current."""
    active = [j for j in commands if j['status'] in ('running','starting')]
    owners = {j['cycle_id'] for j in active if j.get('cycle_id')}
    occupied = {j[key] for j in active for key in ('trial_id','study_id') if j.get(key)}
    seen = occupied | {r['id'] for r in trials}
    plans = {p['id']:p['plan'] for p in programs}
    waiting = []
    for cycle in cycles:
        parent = plans[cycle['id']]['policy'].get('predecessor')
        if cycle['status']!='running' or not owners.intersection((cycle['id'],parent)):
            continue
        for name,identity in cycle.get('numeric_queue',{}).items():
            root = AREAS.parent/'experiments'/slug(name)
            if name in seen or (root/'results.json').exists():
                continue
            reg = read(root/'registration.json')
            if digest(reg)!=identity or reg['design']['cycle']!=cycle['id'] or reg['design']['proposal']!=name:
                raise ValueError('Numeric queue is disconnected from the registered trial')
            seen.add(name)
            waiting.append(dict(id=name,registration=identity,cycle=cycle['id'],occupied=len(occupied),
                                capacity=cycle['limits']['active_trials']))
    return waiting


def live(record, *, commands=None):
    """Show live stage counts without writing workstation state into the published map."""
    from .desk import command_history,trial_status
    trials = trial_status()
    if commands is None:
        commands = command_history(progress=False)
    running = {r['trial_id'] for r in commands
               if 'trial_id' in r and r['status'] in ('starting','running')}
    classify(trials,running,replacements(record))
    # Overlay only live fields. Published papers and numeric receipts stay read-only.
    output = dict(record,areas=[dict(a,threads=[dict(t) for t in a['threads']]) for a in record['areas']])
    output['trials'] = trials
    from .cycle_records import local_status
    output['cycle_status'] = local_status(output['cycles'])
    output['trial_queue'] = capacity_queue(output['cycles'],output['cycle_status'],commands,trials)
    waiting = {r['id']:r['registration'] for r in output['trial_queue']}
    by_name = {r['id']:r for r in trials}
    for area in output['areas']:
        for topic in area['threads']:
            if (topic.get('trial') in waiting and 'outcome' not in topic
                    and topic['registration']['identity']==waiting[topic['trial']]):
                topic['status'] = 'Queued'
            task = by_name.get(topic.get('trial'))
            if not task or 'outcome' in topic or task['registration']!=topic['registration']['identity']:
                continue
            state = task['status']
            if state=='superseded':
                continue
            topic['status'] = state.capitalize()
            if task['stages'] and not topic.get('trigger'):
                last = task['stages'][-1]
                topic['decision'] = (f"{last['phase'].capitalize()} · {last['done']} of {last['total']} complete. "
                                     +topic['decision'])
    return output
