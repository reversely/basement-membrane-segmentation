"""Score-triggered, independently costed comparison under the shared workspace controller."""
from nomad_harness import fusion_cycle, refinement_cycle
from nomad_harness.cycle import pin
from nomad_harness.cycle_records import checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, source, stamp

from . import evidence_cycle, paired_design as design, paired_pilot, paired_trial


def ready(parent,plan):
    return parent.name==plan['policy']['predecessor']


def register(cycle,folder,entry,pilot):
    from nomad_harness.cycle_runner import freeze_text
    d = design.design(cycle.public,pilot)
    name = d['proposal']
    path = PUBLIC/name
    pin(path/'design.json',d)
    link = '../../cycles/'+cycle.name
    protocol = (cycle.public/'protocol.md').read_text(encoding='utf-8')
    note = ('[Numerical trigger]('+link+'/trigger.json)' if pilot else
            '[Investigator admission]('+link+'/pairing/assignment.json)')
    freeze_text(path/'protocol.md',protocol.replace('](plan.json)',']('+link+'/plan.json)')+'\n'+note+'\n')
    module = paired_pilot if pilot else paired_trial
    module.run(name,'register')
    identity = digest(read(path/'registration.json'))
    receipt = folder/'registration.json'
    row = dict(name=name,registration=identity,trigger=d['trigger'],fits=d['limits']['max_fits'],
               completed=read(receipt)['completed'] if receipt.exists() else stamp())
    pin(receipt,row)
    if not pilot:
        if cycle.used['fits'] not in (0,row['fits']) or row['fits']!=cycle.limits['additional_fits']:
            raise ValueError('A complete pairing reservation is required')
        cycle.used['fits'] = row['fits']
    entry.update(job=name,registration=identity,receipt=digest(row))
    cycle.log('registered pairing rehearsal' if pilot else 'reserved paired fits',trial=name,fits=row['fits'])


def pending(cycle,entry,folder):
    from nomad_harness.cycle_runner import active_trials, dispatch
    name = entry['job']
    identity = entry['registration']
    if digest(read(folder/'registration.json'))!=entry['receipt']:
        raise ValueError('Different pairing registration')
    path = PUBLIC/name
    if not (path/'results.json').is_file():
        dispatch(cycle,active_trials(include_studies=True),only={name:identity})
        return None
    reg = read(path/'registration.json')
    if digest(reg)!=identity or source(path/'protocol.md')!=reg['protocol']:
        raise ValueError('Different pairing experiment')
    result = checked_result(name,identity)
    entry['result'] = result['result_digest']
    return result


def measurement(summary):
    grids = {}
    for grid,x in summary['grids'].items():
        names = ('c','balanced','u','v','m','f','shared','cross-ab','cross-ba')
        grids[grid] = dict(arms={k:x['arms'][k] for k in names},balanced_effect=x['comparisons']['c-minus-balanced'],
                           regions={g:v['comparisons']['c-minus-balanced'] for g,v in x['regions'].items()},
                           fields={f:v['comparisons']['c-minus-balanced'] for f,v in x['fields'].items()},
                           leave_one_out=x['leave_one_out'])
    return dict(attribution=summary['attribution'],decision=summary['decision'],grids=grids,
                missing={k:v['count'] for k,v in summary['unresolved'].items()})


def advance(cycle):
    state = cycle.state
    if state['errors']:
        cycle.status('blocked',reason='Paired comparison dispatch allowance exhausted')
        return
    _,spec,pilot = design.specification(cycle.public)
    folder = cycle.public/'pairing'
    row = state.setdefault('pairing',{})
    first = row.setdefault('pilot',{})
    if 'registration' not in first:
        path = cycle.public/'trigger.json'
        q = design.trigger(cycle.public)
        checkpoint = dict(trigger=q,completed=read(path)['completed'] if path.exists() else stamp())
        pin(path,checkpoint)
        row['trigger'] = digest(checkpoint)
        if not q['eligible']:
            cycle.status('complete',reason='The preregistered cross-grid score trigger failed')
            return
        register(cycle,cycle.public/'pilot',first,True)
        return
    if 'registration' not in row:
        release = pending(cycle,first,cycle.public/'pilot')
        if release is None:
            return
        q = design.trigger(cycle.public)
        question = design.screening(cycle.public,q)
        path = folder/'screening.json'
        screen = dict(question=question,completed=read(path)['completed'] if path.exists() else stamp())
        pin(path,screen)
        row['screening'] = digest(screen)
        if not question['eligible']:
            cycle.status('complete',reason='Measured cost with margin exceeds the separate allocation')
            return
        item = evidence_cycle.admit(cycle,folder,spec,screen)
        row['assignment'] = digest(item)
        if item['review']['action']!='compare':
            cycle.status('complete',reason=item['review']['reason'])
            return
        register(cycle,folder,row,False)
        return
    release = pending(cycle,row,folder)
    if release is None:
        return
    name = row['job']
    if read(PUBLIC/name/'registration.json')['design']!=design.design(cycle.public,False):
        raise ValueError('Altered paired schedule authorization')
    r = release['results']
    design.paired_assessment.validate(r['observations'],r['summary'])
    item = evidence_cycle.interpret(cycle,folder,name,release,packet=measurement(r['summary']))
    row['interpretation'] = digest(item)
    report = refinement_cycle.review(cycle,folder,dict(parent=name),item,
                    subject='cross-depth versus same-depth paired ensembles for thin structures in TEM')
    fusion_cycle.confirm_turn(state,'research-'+name,report)
    row.update(action=report['review']['action'],report=digest(report))
    cycle.status('complete',trial=name,action=row['action'],supported=r['prediction_met'])


def step(cycle):
    from nomad_harness.cycle_runner import publish
    if cycle.state['status'] in ('complete','paused','blocked','exhausted'):
        return False
    if cycle.state['status']=='created':
        cycle.status('running')
    if (cycle.local/'pause').exists():
        cycle.status('paused')
    elif not cycle.limits_ok():
        cycle.status('exhausted',reason='Depth pairing time limit')
    else:
        try:
            advance(cycle)
        except Exception as error:
            cycle.state['errors']['pairing'] = str(error)[:600]
            cycle.status('blocked',reason=str(error)[:600])
    publish(cycle)
    return cycle.state['status']=='running'
