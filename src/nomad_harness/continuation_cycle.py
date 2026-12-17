"""Commission recurring-loss research under a named allowance and one global investigator slot."""
import json

from . import continuation_design, continuation_research
from .cycle import Allocation, pin
from .investigator import choice, record, string
from .trial_control import PUBLIC, digest, read


def register(lane,review):
    from .cycle_runner import freeze_text
    from .match_trial import run
    d = continuation_design.design(lane.public,review)
    folder = PUBLIC/d['proposal']
    pin(folder/'design.json',d)
    v,source = review['findings'],d['source_trial']
    lines = [f"# Match training {d['match']} · {source}",'',
             f"[Original score](../{source}/results.json) · [Shared protocol](../../cycles/{lane.name}/continuations.md) · "
             f"[Investigator review](../../cycles/{lane.name}/continuations/{source}/review.json)",'',
             '## Trigger','',v['evidence'],'']
    for title,k in [('Evidence','finding'),('Limitations','limits'),('Prediction','prediction'),
                    ('Controls','control'),('Falsifier','reject_if')]:
        lines.extend(['## '+title,'',v[k],''])
    lines.extend(['The shared protocol determines the matched-rate decision. Higher equal-region Dice than '
                  'both the matched control and the local logistic refit is required. The investigator may '
                  'state stricter requirements for a proposed mechanism. The archive and original masks remain fixed.',''])
    freeze_text(folder/'protocol.md','\n'.join(lines))
    run(d['proposal'],'register')
    return dict(name=d['proposal'],registration=digest(read(folder/'registration.json')),objective=d['match'])


def evidence(r):
    names = [r['control'],'overlap-linear',r['reference'],'overlap-'+r['candidate'].removeprefix('matched-')]
    changes = {}
    for k in names:
        v = r['comparisons'][k]
        e = v['estimate']
        changes[k] = dict(gain=e['delta'],relative=e['relative'],wins=e['wins'],
                    regions={g:x['delta'] for g,x in e['regions'].items()},
                    diagnostic={m:v['metrics'][m] for m in ('R','F','P','Q10')},omission_nm=r['omissions_nm'][k])
    return dict(candidate=r['candidate'],control=r['control'],scores=r['comparisons'][r['reference']]['estimate']['candidate'],
                changes=changes,supported=r['prediction_met'],training=r['objective'],
                achieved={g:{a:{k:x[k] for k in ('target','residual')} for a,x in arms.items()}
                          for g,arms in r['training'].items()})


def interpret(lane,folder,entry,release):
    r = release['results']
    original = read(folder/'review.json')
    packet = dict(prior=original['findings'],measured=evidence(r))
    prompt = (
        'Review a completed follow-up for the same area in a lung TEM segmentation investigation. '
        'Training precision or recall was matched separately in every fold, using training fields only. '
        'Use these registered effects, fractions and omissions in nm. Higher omissions are worse. '
        'Compare the target and residual mismatch in training with the observed validation rate changes. '
        'Explain the fixed support decision, report at least one regional counterexample, and judge '
        'the original mechanism separately. Reconsider the screened method proposal. Keep it as written '
        'only if it is still justified, or explain why to discard or defer it. The training-rate comparison '
        'cannot select a new benchmark winner. No tools. No additional studies. Use at most 380 words.\n'
        +json.dumps(packet,separators=(',',':')))
    schema = record(finding=string,counterexample=string,interpretation=string,method=choice(['retain','discard','defer']),
                    next_experiment=string,control=string,reject_if=string)
    def validate(v):
        if (v['method']=='retain' and original['findings']['method']['action']!='propose'
                or any(not v[k].strip() for k in schema['required'])):
            raise ValueError('Unsupported continuation')
    answer,_ = lane.turn('interpret-'+entry['job']['name'],prompt,schema,validate)
    item = dict(registration=release['registration'],outcome=release['result_digest'],packet=digest(packet),
                prior=digest(original),review=answer['response'],response_digest=answer['response_digest'],
                turn=answer['request'],usage=answer['usage'],completed=answer['ended'])
    pin(folder/'report.json',item)
    return item


def pending(cycle):
    state = cycle.state.get('continuations',{})
    return {v['job']['name']:v['job']['registration'] for k,v in state.get('entries',{}).items()
            if k not in state['errors'] and 'job' in v and 'report' not in v}


def process(lane,spec,name,expected):
    folder = lane.public/'continuations'/name
    state = lane.state
    entry = state['entries'].setdefault(name,{})
    if entry.get('closed') or 'report' in entry:
        return
    if 'screening' not in entry:
        s = continuation_design.screen(lane.public,name)
        if s['report']!=expected:
            raise ValueError('Changed investigator report')
        pin(folder/'screening.json',s)
        entry.update(screening=digest(s),closed=not s['eligible'])
        lane.log('recurring loss check',trial=name,eligible=s['eligible'],reason=s['reason'])
    if entry['closed']:
        return
    s = read(folder/'screening.json')
    if digest(s)!=entry['screening']:
        raise ValueError('Changed follow-up eligibility')
    if 'proposal' not in entry:
        item = continuation_research.proposal(lane,s,folder)
        entry['proposal'] = digest(item)
        lane.log('area question',trial=name,evidence=item['hypotheses']['evidence'],match=item['hypotheses']['match'])
    if 'review' not in entry:
        item = read(folder/'proposal.json')
        if digest(item)!=entry['proposal']:
            raise ValueError('Changed Valency research plan')
        review = continuation_research.review(lane,spec,s,folder,item)
        entry['review'] = digest(review)
        v = review['findings']
        entry['closed'] = v['action']=='close'
        lane.log('area screening complete',trial=name,reviewed=len(v['screening']),
                 action=v['action'],proposal=v['method']['action'])
    if entry['closed']:
        return
    if 'job' not in entry:
        if sum('job' in v for v in state['entries'].values())>=spec['max_comparisons']:
            raise RuntimeError('Matched-rate allowance exhausted')
        review = read(folder/'review.json')
        if digest(review)!=entry['review']:
            raise ValueError('Changed area literature review')
        entry['job'] = register(lane,review)
        lane.log('rate comparison registered',trial=name,successor=entry['job']['name'])
    result = PUBLIC/entry['job']['name']/'results.json'
    if result.is_file():
        release = read(result)
        if release['registration']!=entry['job']['registration'] or digest(release['results'])!=release['result_digest']:
            raise ValueError('Wrong matched-rate release')
        report = interpret(lane,folder,entry,release)
        entry.update(report=digest(report),method=report['review']['method'])
        lane.log('rate comparison interpreted',trial=entry['job']['name'],action=entry['method'])


def advance(cycle):
    if not (cycle.public/'continuations.json').is_file():
        return
    spec,identity = continuation_design.rules(cycle.public)
    lane = Allocation(cycle,'continuations',identity,spec['review'])
    five = cycle.state.get('five',{})
    for parent,expected in sorted(five.get('reports',{}).items()):
        if (cycle.local/'pause').exists():
            return
        name = five['assignments'][parent]['name']
        if name in lane.state['errors']:
            continue
        try:
            process(lane,spec,name,expected)
        except Exception as error:
            lane.state['errors'][name] = str(error)[:650]
            lane.log('area investigation blocked',trial=name,reason=lane.state['errors'][name])
