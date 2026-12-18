"""Publish transfer observations outside of the five-region TEM leaderboard."""
from nomad_harness.cycle_records import checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, source

from . import serial_design, serial_trial


def _pct(x):
    return f'{x:.2%}' if x is not None else 'No selected pixels'


def _points(x):
    return f'{100*x:+.2f} pp' if x is not None else 'Undefined'


def attach(root, program, topics, by_area, append):
    policy = program['plan']['policy']
    if policy.get('kind')!=serial_trial.KIND:
        return False
    folder = root/'recognition'
    if not (folder/'screening.json').exists():
        return True
    screen = read(folder/'screening.json')
    q = serial_design.question(root)
    spec = policy['experiments']['recognition']
    name, seed = q['name'], q['source_trial']
    if name in topics or screen['question']!=q:
        raise ValueError('Duplicate serial question or changed source comparison')
    events = program['recognition'] = dict(screening=screen)
    paired = q['evidence'][q['counterpart']]
    baseline = q['serial_baseline']
    lines = [
        f"The frozen TEM primary scored {_pct(paired['candidate']['dice'])} on five regions. "
        f"Reading the middle block changed Dice by {_points(paired['delta']['dice'])} against the final block.",
        'Individual TEM regions · '+', '.join(g+' '+_points(row['delta']['dice'])
                                                for g,row in paired['regions'].items())+'.',
        f"The earlier serial detector scored {_pct(baseline['dice'])} on face {q['held']}, "
        f"with {_pct(baseline['precision'])} precision and {_pct(baseline['recall'])} recall.",
        'Only one serial drawing is available. The other planes support coverage measurements only.']
    t = dict(id=name, area=spec['area'], title=spec['title'], prior=seed, related=[seed],
             effects=[],proposals=[],status='Review' if q['eligible'] else 'Closed',
             method='Frozen TEM heads on native serial images', decision=' '.join(lines),
             prediction='The middle-block overlap ensemble will beat its three controls on the marked face.',
             control='Hold every source cutoff fixed. Cross both encoder readouts with both tile layouts. '
                     'Open the single drawing only after all clean predictions are sealed.',
             next='Review the prior result, anatomical uncertainty and the registered controls.')
    topics[name] = t
    topics[seed]['related'].append(name)
    by_area[t['area']]['threads'].append(t)
    tags = [name,seed]
    append(screen['completed'],'Evidence review',t['title'],tags,[seed],lines,
           name+'-screening',folder/'screening.json')
    if not (folder/'assignment.json').is_file():
        return True
    assignment = events['assignment'] = read(folder/'assignment.json')
    v = assignment['review']
    serial_design.validate(v)
    if assignment['screening']!=digest(screen) or assignment['response_digest']!=digest(v):
        raise ValueError('Unbound serial recognition assignment')
    approve = v['action']=='compare'
    t.update(status='Approved' if approve else 'Deferred',prediction=v['prediction'],decision=v['reason'],
             next='Verify the frozen pairs and commission all clean planes.' if approve else v['falsifier'],
             caution=v['counterexample'],falsifier=v['falsifier'])
    append(assignment['completed'],'Investigator','Admit a transfer test on the serial stack',tags,[seed],
           [v[k] for k in ('reason','prediction','counterexample','falsifier','limitation')],
           name+'-assignment',folder/'assignment.json')
    if not (folder/'registration.json').exists():
        return True
    receipt = events['registration'] = read(folder/'registration.json')
    path = PUBLIC/name
    reg = read(path/'registration.json')
    identity = digest(reg)
    d = serial_design.authorized(root)
    if (receipt['registration']!=identity or receipt['assignment']!=digest(assignment)
            or receipt['name']!=name or reg['design']!=d or d!=read(path/'design.json')
            or reg['protocol']!=source(path/'protocol.md') or reg['models']['release']!=q['origin']
            or reg['inputs']['batch']!=q['batch']):
        raise ValueError('Unbound serial recognition registration')
    count = len(reg['inputs']['planes'])
    t.update(trial=name,status='Registered',registration=dict(identity=identity,design=d),
             next=f'Freeze every decision across {count} serial planes before opening the drawing.')
    append(receipt['completed'],'Registration','Transfer both readouts without adaptation',tags,[name],
           [t['next'],t['control'],'Source training cutoffs remain fixed. Each fold votes once. '
            'Vote fractions are not calibrated probabilities.'],name+'-registered',folder/'registration.json')
    release = checked_result(name,identity)
    if not release:
        return True
    result = release['results']
    primary = d['primary']
    values = result['scores']
    if (result['candidate']!=primary or result['held']!=q['held']
            or set(values)!={'prior',*d['arms']} or result['seal']!=digest(result['receipts'])
            or set(result['receipts'])!={plane['name'] for plane in reg['inputs']['planes']}
            or any(values['prior'][k]!=baseline[k] for k in ('dice','precision','recall'))
            or result['prediction_met']!=all(values[primary]['dice']>values[k]['dice'] for k in result['controls'])):
        raise ValueError('Inconsistent marked-face release')
    rows = []
    for key in ('prior',*d['arms']):
        scores = values[key]
        change = result['comparisons'].get(key+'-vs-prior')
        rel = change['relative']['dice'] if change else None
        rows.append([key,*[_pct(scores[k]) for k in ('dice','precision','recall')],
                     _points(change['delta']['dice']) if change else 'Reference',
                     f'{rel:+.2%}' if rel is not None else '—',str(scores['tp']),str(scores['fp']),str(scores['fn'])])
    outcome = (f"Face {q['held']} · {_pct(values[primary]['dice'])} primary Dice. "
               + ('All three Dice comparisons improved.' if result['prediction_met'] else 'The primary missed its joint rule.'))
    t.update(status='Measured',outcome=release,decision=outcome,
             observations=dict(run=name,source='experiments/'+name+'/results.json',
             columns=['Arm','Dice','Precision','Recall','Dice Δ','Relative','TP','FP','FN'],rows=rows,
             note='Single marked SBF-SEM face. Changes are against the prior serial detector. '
                  'These arms are separate from the five-region TEM ranking.'),
             next='Inspect the strongest counterexample and assess transfer limits.')
    changes = [key+' · Dice '+_points(v['delta']['dice'])+f" · {v['recovered']:,} marked pixels recovered, "
               f"{v['lost']:,} lost." for key,v in result['comparisons'].items()]
    append(release['completed'],'Measured result',t['title'],tags,[name],[outcome,*changes,t['observations']['note']],
           name+'-measured',path/'results.json')
    if not (folder/'interpretation.json').exists():
        return True
    item = events['interpretation'] = read(folder/'interpretation.json')
    v = item['hypotheses']
    if digest(v)!=item['response_digest'] or item['outcome']!=release['result_digest']:
        raise ValueError('Serial interpretation refers to another outcome')
    t['next'] = v['question']
    append(item['completed'],'Interpretation','Where did recognition transfer?',tags,[name],
           [v[k] for k in ('finding','counterexample','mechanism','limitation','question')],
           name+'-interpret',folder/'interpretation.json')
    follow = folder/'followup'/'review.json'
    if follow.is_file():
        report = events['review'] = read(follow)
        v = report['review']
        if report['response_digest']!=digest(v) or report['interpretation']!=digest(item):
            raise ValueError('Unbound recognition follow-up')
        t['next'] = v['change']
        append(report['completed'],'Literature review','Serial recognition · '+v['action'],tags,[name],
               [v[k] for k in ('finding','limitation','change','control','prediction','reject_if','prerequisites')],
               name+'-followup',follow)
    return True
