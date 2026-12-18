"""Two independent admissions. The supervisor reserves two fits and then at most eight more."""
from nomad_harness import fusion_cycle, refinement_cycle
from nomad_harness.cycle import pin
from nomad_harness.trial_control import PUBLIC, digest, read, stamp

from . import evidence_cycle, paired_cycle, spatial_design as design, spatial_trial


def ready(parent,plan):
    return evidence_cycle.ready(parent,plan)


def reserve(cycle,folder,entry,assignment):
    from nomad_harness.cycle_runner import freeze_text
    d = design.authorized(cycle.public,folder.name)
    name = d['proposal']
    path = PUBLIC/name
    fits = d['limits']['max_fits']
    allowance = cycle.limits['additional_fits']
    prior = 0 if folder.name==design.PILOT else allowance-fits
    if cycle.used['fits'] not in (prior,prior+fits) or prior+fits>allowance or d['assignment']!=digest(assignment):
        raise ValueError('The timed fold must be charged exactly once')
    pin(path/'design.json',d)
    link = '../../cycles/'+cycle.name
    protocol = (cycle.public/'protocol.md').read_text(encoding='utf-8')
    text = protocol.replace('](plan.json)',']('+link+'/plan.json)')
    freeze_text(path/'protocol.md',text+'\n[Signed admission]('+link+'/'+folder.name+'/assignment.json)\n')
    spatial_trial.run(name,'register')
    identity = digest(read(path/'registration.json'))
    receipt = folder/'registration.json'
    record = dict(name=name,assignment=digest(assignment),registration=identity,
                  completed=read(receipt)['completed'] if receipt.exists() else stamp())
    pin(receipt,record)
    entry.update(job=name,registration=identity,receipt=digest(record))
    cycle.used['fits'] = prior+fits
    cycle.log('reserved residual fits',trial=name,fits=fits,total=cycle.used['fits'])


def advance(cycle):
    if cycle.state['errors']:
        cycle.status('blocked',reason='Residual comparison dispatch attempts exhausted')
        return
    _,specs = design.specification(cycle.public)
    evidence = cycle.state.setdefault('evidence',{})
    branch = design.MAIN if evidence.get(design.PILOT,{}).get('eligible') else design.PILOT
    spec = specs[branch]
    folder = cycle.public/branch
    row = evidence.setdefault(branch,{})
    if 'registration' not in row:
        path = folder/'screening.json'
        q = design.question(cycle.public,branch)
        record = dict(question=q,completed=read(path)['completed'] if path.exists() else stamp())
        pin(path,record)
        row['screening'] = digest(record)
        if not q['eligible']:
            cycle.status('complete',reason='Score recurrence or resource check failed')
            return
        assignment = evidence_cycle.admit(cycle,folder,spec,record)
        row['assignment'] = digest(assignment)
        if assignment['review']['action']!='compare':
            cycle.status('complete',reason=assignment['review']['reason'])
            return
        reserve(cycle,folder,row,assignment)
        return
    release = paired_cycle.pending(cycle,row,folder)
    if release is None:
        return
    name = row['job']
    if read(PUBLIC/name/'registration.json')['design']!=design.authorized(cycle.public,branch):
        raise ValueError('Altered residual assignment')
    r = release['results']
    if branch==design.PILOT:
        question = design.question(cycle.public,design.MAIN)
        row['eligible'] = question['eligible']
        if not row['eligible']:
            cycle.status('complete',trial=name,reason='Measured cost exceeds the registered ceiling',
                         failed=question['forecast']['failed'])
        else:
            cycle.log('cost accepted for review',trial=name,request=question['forecast']['request'])
        return
    item = evidence_cycle.interpret(cycle,folder,name,release)
    row['interpretation'] = digest(item)
    report = refinement_cycle.review(cycle,folder,dict(parent=name),item,
        subject='learned spatial filtering versus matched pointwise mixing and fixed smoothing in lung TEM')
    fusion_cycle.confirm_turn(cycle.state,'research-'+name,report)
    row.update(action=report['review']['action'],report=digest(report))
    cycle.status('complete',trial=name,action=row['action'],supported=r['prediction_met'])


def step(cycle):
    return evidence_cycle.step(cycle,transition=advance)
