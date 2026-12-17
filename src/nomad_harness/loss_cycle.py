"""Consume accepted source revisions, dispatch them in the common queue, and adjudicate the results."""
import json

from . import implementation_cycle, implementation_design
from .cycle import pin
from .data import GROUPS
from .investigator import choice, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


def register(lane,parent,entry):
    from .cycle_runner import freeze_text
    from .loss_trial import run
    origin = lane.public/'implementations'/slug(parent)
    assignment = read(origin/'assignment.json')
    validation = read(origin/'validation.json')
    if (entry['validation']!=digest(validation) or entry['assignment']!=digest(assignment)
            or entry['submission']!=digest(read(origin/'submission.json'))):
        raise ValueError('Mismatch between implementation and accepted queue')
    d = implementation_design.design(lane.public,assignment,validation)
    folder = PUBLIC/d['proposal']
    pin(folder/'design.json',d)
    v,q = assignment['decision'],assignment['question']
    paths = '../../cycles/'+lane.name
    case = paths+'/implementations/'+parent
    lines = ['# '+v['operator'].replace('-',' ').capitalize()+' · '+parent,'',
        f"[Scientific protocol]({paths}/implementation.md) · [Assignment]({case}/assignment.json) · "
        f"[Submitted code]({case}/submission.json) · [Independent checks]({case}/validation.json)",'',
        '## Why test this change?','',v['reason'],'',q['proposal']['change'],'',
        '## Prediction and controls','',v['prediction'],'',v['control'],'',
        'The primary endpoint is mean Dice across five acquisition groups, weighting groups equally. '
        'Report change against archived W+E, the fresh logistic fit, the original trained parent and the '
        'zero-weight reimplementation. Admission requires a positive difference against every comparator '
        'on the overlap grid. Control and parent predictions must be identical. Also report the original grid, '
        'precision, recall, longest missed stretches and routing diagnostics.','',
        '## Risk and rejection','',v['risk'],'',v['reject_if'],'',q['proposal']['reject_if'],'',
        f"Reserve {len(GROUPS)*len(d['arms'])} fits. No result can be used to update a sealed adaptive search.",'']
    freeze_text(folder/'protocol.md','\n'.join(lines))
    run(d['proposal'],'register')
    binding = dict(name=d['proposal'],registration=digest(read(folder/'registration.json')))
    path = origin/'job.json'
    if not path.is_file():
        pin(path,dict(binding,created=stamp()))
    result = read(path)
    if result!=dict(binding,created=result['created']):
        raise ValueError('Changed matched job binding')
    return result


def rebind(lane,parent,job):
    """A failed transport is a separate inference registration with zero new fits."""
    from . import loss_transport
    from .cycle_runner import freeze_text
    old = slug(job['name'])
    reg = read(PUBLIC/old/'registration.json')
    if digest(reg)!=job['registration'] or reg['design']['source_trial']!=parent:
        raise ValueError('Wrong transport parent')
    proof,_ = loss_transport.inspect(old,reg)
    d = loss_transport.design(reg['design'],proof)
    name = d['proposal']
    folder = PUBLIC/name
    pin(folder/'design.json',d)
    pin(folder/'transport.json',proof)
    counts = ', '.join(f"{g} {x['differing']} logits (largest change {x['max_absolute']:.6g})"
                       for g,x in proof['failed'][0].items())
    lines = ['# Reproduce checkpoint layout after numeric transport','',
             f"[Original scientific protocol](../{old}/protocol.md) · [Failure and fit receipts](transport.json)",'',
             f"Prediction stopped on {proof['field']} before evaluation. First failed comparison by grid · {counts}.",
             'All trained parameter values in the zero-weight heads matched. The isolated process transmits '
             'only C-contiguous arrays. The original first affine map uses a transposed weight matrix. '
             'Different strides can change floating-point reduction order.','',
             'Keep all fits and attempts under the original registration. Restore the exact parameter '
             'layout from the trained architecture on both arms without changing any parameter bytes in '
             'logical order. Verify the control checkpoint hash in every fold. Recompute all calibration '
             'maps and predictions for both arms. Require exact parent thresholds and raw map hashes '
             'before evaluation on both grids. Apply the original controls, endpoints and decision.','',
             f"Original work consumed {proof['cpu_seconds']:.2f} CPU seconds over {proof['elapsed_seconds']:.2f} "
             'elapsed job seconds. This registration charges all additional work separately and permits zero fits.','']
    freeze_text(folder/'protocol.md','\n'.join(lines))
    loss_transport.run(name,'register')
    path = lane.public/'implementations'/parent/'transport.json'
    binding = dict(name=name,registration=digest(read(folder/'registration.json')),prior=job,proof=digest(proof))
    record = dict(binding,created=read(path)['created'] if path.exists() else stamp())
    pin(path,record)
    return record


def pending(cycle):
    group = cycle.state.get('implementation',{})
    return {v['job']['name']:v['job']['registration'] for parent,v in group.get('entries',{}).items()
            if 'job' in v and 'report' not in v and parent not in group['errors']}


def needs_decode(cycle,entry):
    job = entry.get('job',{})
    return (job.get('name') in cycle.state['errors'] and 'prior' not in job
            and entry.get('operator')=='skeleton-recall')


def waiting_decode(cycle):
    group = cycle.state.get('implementation',{})
    return [v['job']['name'] for parent,v in group.get('entries',{}).items()
            if needs_decode(cycle,v) and 'report' not in v and parent not in group['errors']]


def packet(assignment,registered,results):
    measurements = {}
    for control in registered['controls']:
        data = results['comparisons'][control]
        e = data['estimate']
        measurements[control] = dict(delta=e['delta'],relative=e['relative'],wins=e['wins'],
            regions={g:r['delta'] for g,r in e['regions'].items()},
            diagnostics={m:data['metrics'][m] for m in ('R','F','P','Q10')},
            omissions_nm={k:v['extra'][results['candidate']]-v['extra'][control] for k,v in results['fields'].items()})
    return dict(original=assignment['question']['proposal'],test=assignment['decision'],
                candidate=results['comparisons'][results['reference']]['estimate']['candidate'],
                measurements=measurements,positive_all=results['prediction_met'],
                grid_interactions=results['interactions'])


def adjudicate(lane,folder,entry):
    name = entry['job']['name']
    reg,release = (read(PUBLIC/name/(k+'.json')) for k in ('registration','results'))
    if (entry['job']['registration']!=digest(reg) or reg['protocol']!=source(PUBLIC/name/'protocol.md')
            or release['registration']!=digest(reg) or release['result_digest']!=digest(release['results'])):
        raise ValueError('Changed training results')
    evidence = packet(read(folder/'assignment.json'),reg,release['results'])
    prompt = (
        'You own the follow-up to a real scored implementation in lung TEM. Review the supplied five-region '
        'results. The figures are fractions except omission length changes in nm, where increases are harmful. '
        'Report primary Dice against archive and all controls, precision and recall, relative Dice and at least '
        'one important region. Equal-area R is course recovery, F faint reach, P route preference, Q10 retrieval. '
        'Parent and zero-weight control should agree. State separately whether the method-specific mechanism '
        'survived the preregistered rejection rule and why. Give one falsifier and an actionable next comparison '
        'with a matched control. No independent replication claim, new labels or tools. Under 440 words.\n'+
        json.dumps(evidence,ensure_ascii=False,separators=(',',':')))
    schema = record(finding=string,regional_risk=string,mechanism=choice(['supported','rejected','unresolved']),
                    reasoning=string,next_experiment=string,control=string,reject_if=string)
    def validate(v):
        if not all(x.strip() for x in v.values()):
            raise ValueError('Incomplete scientific interpretation')
    answer,_ = lane.turn('review-'+name,prompt,schema,validate)
    result = dict(registration=digest(reg),outcome=release['result_digest'],packet=digest(evidence),
                  review=answer['response'],response_digest=answer['response_digest'],turn=answer['request'],
                  usage=answer['usage'],completed=answer['ended'])
    pin(folder/'report.json',result)
    return result


def advance(cycle):
    if 'implementation' not in cycle.state:
        return
    lane,_ = implementation_cycle.allocation(cycle)
    for parent,entry in lane.state['entries'].items():
        if (cycle.local/'pause').exists():
            return
        if 'validation' not in entry or 'report' in entry or parent in lane.state['errors']:
            continue
        try:
            if 'job' not in entry:
                entry['job'] = register(lane,parent,entry)
                lane.log('accepted job set registered',trial=entry['job']['name'],revision=entry['revision'])
            name = entry['job']['name']
            if needs_decode(cycle,entry):
                replacement = rebind(lane,parent,entry['job'])
                entry['retired'] = dict(name=name,reason=cycle.state['errors'].pop(name))
                entry['job'] = replacement
                lane.log('registered model layout restoration',trial=name,successor=replacement['name'])
                continue
            if (PUBLIC/name/'results.json').is_file():
                report = adjudicate(lane,lane.public/'implementations'/parent,entry)
                entry['report'] = digest(report)
                lane.log('implemented training comparison reviewed',trial=name,mechanism=report['review']['mechanism'])
        except Exception as error:
            lane.state['errors'][parent] = str(error)[:700]
            lane.log('training study blocked',trial=parent,reason=lane.state['errors'][parent])
