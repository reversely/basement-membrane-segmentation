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


def pending(cycle):
    group = cycle.state.get('implementation',{})
    return {v['job']['name']:v['job']['registration'] for parent,v in group.get('entries',{}).items()
            if 'job' in v and 'report' not in v and parent not in group['errors']}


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
            if (PUBLIC/name/'results.json').is_file():
                report = adjudicate(lane,lane.public/'implementations'/parent,entry)
                entry['report'] = digest(report)
                lane.log('implemented training comparison reviewed',trial=name,mechanism=report['review']['mechanism'])
        except Exception as error:
            lane.state['errors'][parent] = str(error)[:700]
            lane.log('training study blocked',trial=parent,reason=lane.state['errors'][parent])
