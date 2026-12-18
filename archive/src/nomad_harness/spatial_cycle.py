"""Reconstruct two-draw gains, assign every qualifying common comparison and review every release."""
import json

from . import reference_cycle, spatial_design, spatial_trial
from .cycle import Allocation, pin
from .investigator import choice, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


def register(lane,folder,s):
    from .cycle_runner import freeze_text
    d = spatial_design.design(lane.public,s)
    path = PUBLIC/d['proposal']
    pin(path/'design.json',d)
    q = lane.public/'refinements'/s['prior']
    v = read(q/'assignment.json')['decision']
    prefix = '../../cycles/'+lane.name
    lines = ['# Common comparison · '+d['recipe']['operator'],'',
        f"[Protocol]({prefix}/spatial-transfer.md) · [Both draws]({prefix}/spatial/{s['prior']}/screening.json) · "
        f"[Single-factor parent](../{d['source_trial']}/results.json)",'','## Development evidence','',v['reason'],'']
    for name,draw in s['draws'].items():
        effects = ', '.join(f'{k} {change*100:+.3f} pp' for k,change in draw['deltas'].items())
        lines.extend([f"[{name}](../{name}/results.json) · {effects}.",''])
    lines.extend(['## Controls and falsifier','',v['control'],'',v['refutation'],'',v['risk'],'',
                  'Keep the original grid as a secondary observation. The common primary test compares '
                  f"overlap {d['primary']} with each of {', '.join(d['controls'])}. Require a strictly "
                  f"positive unrounded mean Dice gain over every one. Reserve {s['fits']} new fits.",''])
    freeze_text(path/'protocol.md','\n'.join(lines))
    spatial_trial.run(d['proposal'],'register')
    receipt = folder/'job.json'
    job = dict(name=d['proposal'],registration=digest(read(path/'registration.json')),
               created=read(receipt)['created'] if receipt.exists() else stamp())
    pin(receipt,job)
    return job


def pending(cycle):
    state = cycle.state.get('spatial',{})
    return {v['job']['name']:v['job']['registration'] for t,v in state.get('entries',{}).items()
            if t not in state['errors'] and 'job' in v and 'report' not in v}


def evidence(d,r):
    scores = {}
    for k,v in r['comparisons'].items():
        e = v['estimate']
        scores[k] = dict(delta=e['delta'],relative=e['relative'],regions={g:x['delta'] for g,x in e['regions'].items()},
                         mean_omissions_nm=v['omissions_nm'],region_omissions_nm=v['omission_regions'],
                         diagnostics={m:v['metrics'][m] for m in ('F','P','Err','Q10')})
    return dict(recipe=d['recipe'],target=d['region'],candidate=r['candidate'],supported=r['prediction_met'],
                contrasts=scores,mechanism=r['mechanism'],original_gains=r['original_grid']['gains'],
                grid_interactions=r['grid_interactions'],common_recall={k:v['delta'] for k,v in r['matched'].items()})


def assess(lane,folder,job):
    name = slug(job['name'])
    reg,outcome = (read(PUBLIC/name/(k+'.json')) for k in ('registration','results'))
    if (digest(reg)!=job['registration'] or outcome['registration']!=digest(reg)
            or outcome['result_digest']!=digest(outcome['results']) or reg['protocol']!=source(PUBLIC/name/'protocol.md')):
        raise ValueError('Unbound common study')
    packet = evidence(reg['design'],outcome['results'])
    prompt = (
        'You own the common five-region interpretation for this lung TEM intervention. Read the fixed scores '
        'without changing any endpoint. Gains are candidate minus control, in fractions. Effects in nm refer '
        'to the longest omission, lower is better. F, P and Q10 are higher-is-better, Err lower. '
        'Distinguish segmentation, mechanism, target region, grid dependence and the strongest contrary '
        'finding. Spell out a decisive future test with matched control and falsifier, or a reason to stop. '
        'This material cannot enter a development search. No outside tools. Under 470 words.\n'
        +json.dumps(packet,separators=(',',':')))
    schema = record(finding=string,mechanism=string,counterexample=string,limitations=string,
                    action=choice(['close','defer','propose']),next_experiment=string,control=string,reject_if=string)
    def validate(v):
        if any(not x.strip() for x in v.values()):
            raise ValueError('Incomplete common-study interpretation')
    receipt,v = reference_cycle.turn(lane,'score-'+name,prompt,schema,validate)
    report = dict(receipt,review=v,packet=digest(packet),outcome=outcome['result_digest'],registration=digest(reg))
    pin(folder/'report.json',report)
    return report


def process(lane,p,parent,source_entry):
    folder = lane.public/'spatial'/slug(parent)
    entry = lane.state['entries'].setdefault(parent,{})
    if entry.get('closed') or 'report' in entry:
        return
    if 'job' not in entry:
        s = spatial_design.screen(lane.public,parent)
        if s['decision']!=source_entry['decision'] or s['eligible']!=source_entry['eligible']:
            raise ValueError('Unbound advancement decision')
        path = folder/'screening.json'
        record = dict(screening=s,completed=read(path)['completed'] if path.exists() else stamp())
        pin(path,record)
        if 'screening' not in entry:
            if lane.used.get('fits',0)+s['fits']>p['max_fits']:
                raise ValueError('Insufficient paired-fit reservation')
            lane.used['fits'] = lane.used.get('fits',0)+s['fits']
            entry.update(screening=digest(record),closed=not s['eligible'],fits=s['fits'])
            lane.log('common transfer screen',trial=parent,eligible=s['eligible'],fits=s['fits'])
        if entry['screening']!=digest(record):
            raise ValueError('Changed common screen')
        if entry['closed']:
            return
        entry['job'] = register(lane,folder,s)
        lane.log('common spatial trial registered',trial=entry['job']['name'],fits=entry['fits'])
    job = entry['job']
    if (PUBLIC/job['name']/'results.json').is_file():
        result = assess(lane,folder,job)
        entry.update(report=digest(result),action=result['review']['action'])
        lane.log('common spatial results reviewed',trial=job['name'],action=entry['action'])


def advance(cycle):
    if not (cycle.public/'spatial-transfer.json').exists():
        return
    p,h = spatial_design.rules(cycle.public)
    lane = Allocation(cycle,'spatial',h,p['review'])
    for parent,prior in cycle.state.get('refinements',{}).get('entries',{}).items():
        if (cycle.local/'pause').exists():
            return
        if parent in lane.state['errors'] or 'decision' not in prior:
            continue
        try:
            process(lane,p,parent,prior)
        except Exception as error:
            lane.state['errors'][parent] = str(error)[:650]
            lane.log('common refinement blocked',trial=parent,reason=lane.state['errors'][parent])
