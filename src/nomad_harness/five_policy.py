"""One auditable admission rule for every complete first-draw intervention."""
import json
from . import score_review
from .comparisons import compare
from .cycle import pin
from .investigator import many, record, string
from .trial_control import PUBLIC, digest, read, slug, source


def screen(parent):
    plan,row = score_review.outcome(parent)
    d,r = plan['design'],row['results']
    if d['seed_offset']!=0 or [r['control'],r['candidate']]!=d['arms']:
        raise ValueError('Requires a first-draw paired intervention')
    def scores(arm):
        values = {}
        for field,report in r['fields'].items():
            raw = report['metrics'][arm]['whole']
            p,q,k = (raw[key] for key in ('painted','predicted','intersection'))
            if not (p>0 and 0<=k<=min(p,q)):
                raise ValueError('Invalid released counts')
            values[field] = dict(dice=2*k/(p+q),precision=k/q if q else None,recall=k/p)
        return values
    gains = {}
    for key in ('parent',r['control']):
        paired = compare(scores(key),scores(r['candidate']),plan['inputs'])
        if paired!=r['comparisons'][key]['estimate']:
            raise ValueError('Region comparison differs from the native field counts')
        gains[key] = paired['delta']['dice']
    return dict(parent=parent,area=d['area'],outcome=row['result_digest'],registration=digest(plan),
                candidate=r['candidate'],control=r['control'],gains=gains,minimum_gain=min(gains.values()),
                qualifies=min(gains.values())>0,mechanism=r['mechanism_gain'])


def priorities(screenings):
    return [x['parent'] for x in sorted(screenings,key=lambda s:(-s['minimum_gain'],s['parent'])) if x['qualifies']]


def rules(cycle):
    path = cycle.public/'five-region.json'
    if not path.is_file():
        return
    policy = read(path)
    identity = digest(dict(policy=policy,protocol=source(cycle.public/'five-region.md')))
    if (policy['version']!=1 or policy['admit']!='positive-against-both' or
            policy['order']!='largest-minimum-gain' or policy['reference']!='W+E'):
        raise ValueError('Unsupported fixed-score admission policy')
    previous = cycle.state.get('five')
    if not previous:
        cycle.state['five'] = dict(identity=identity,assessments={},assignments={},reports={},errors={},fits=0)
        cycle.log('five-region policy bound',identity=identity)
    elif identity!=previous['identity']:
        raise ValueError('Cannot change a bound five-region policy')
    return policy


def assignment(cycle,parent,screening):
    """Keep the same area and prior decisions, while giving the worker no access to fixed outcomes."""
    original = read(cycle.public/'decisions'/(parent+'.json'))
    if digest(original)!=cycle.state['decisions'][parent]:
        raise ValueError('Changed area decision')
    context = [dict(thread=parent,action=original['decision']['action'],rationale=original['decision']['rationale'])]
    options = dict(evaluate='Commission the common five-region comparison under the mandatory matched design.')
    packet,pointers = score_review.packet(parent,context,options)
    prompt = (
        'You own the '+screening['area']+' research thread. A deterministic rule has admitted your change '
        'to the common five-region fixed exploratory comparison. It passed both Dice comparisons. '
        'Design the interpretation before any new measurement. Your action must be evaluate. '
        'Test the same candidate and active control plus fresh W+E fitted on four groups, validating '
        'on the fifth, rotating all five. Evaluate original and overlapping grids, each calibrated on '
        'the training groups. The primary comparison is overlapping candidate vs archived W+E overlap. '
        'The specific method claim also requires the candidate to beat fresh W+E and the active control '
        'on overlap. Preserve counterexamples and distinguish auxiliary outcomes. Identify which field '
        'loss would change your interpretation. The development repeat is a separate task. No literature '
        'query here. Cite unadorned score keys exactly. Your comparison is already authorized.\n'
        +score_review.request(packet))
    answer,evidence = cycle.turn('five-'+parent,prompt,score_review.decision_schema(packet),
                                  lambda v:score_review.validate(packet,pointers,v))
    assignment = dict(area=screening['area'],cycle=cycle.name,policy=cycle.state['five']['identity'],
                    screening=screening,previous=digest(original),decision=answer['response'],evidence=evidence,
                    turn={k:answer[k] for k in ('started','ended','elapsed_seconds','usage','request','response_digest')})
    pin(cycle.public/'assignments'/(parent+'.json'),assignment)
    return assignment


def design_for(cycle,policy,parent,assignment):
    d = read(PUBLIC/parent/'design.json')
    name = slug('five-'+parent)
    return dict(proposal=name,operator='five-region',area=d['area'],study=policy['benchmark'],
                training=policy['original'],grid_study=policy['feature_source'],search='all',seed_offset=0,
                parent=policy['reference'],source_trial=parent,cycle=cycle.name,assignment=digest(assignment),
                factor=d['operator'],arms=['linear',*d['arms']],primary=d['arms'][1],control=d['arms'][0],
                limits=policy['limits'])


def register(cycle,policy,parent,assignment):
    from .cycle_runner import freeze_text
    design = design_for(cycle,policy,parent,assignment)
    folder = PUBLIC/design['proposal']
    pin(folder/'design.json',design)
    worker = assignment['decision']
    lines = ['# Five-region comparison for '+parent,'',
             f"[Source trial](../{parent}/protocol.md) · [Development scores](../{parent}/results.json) · "
             f"[Assignment](../../cycles/{cycle.name}/assignments/{parent}.json) · "
             f"[Shared protocol](../../cycles/{cycle.name}/five-region.md)",'',
             'The common protocol fixes admission, training, controls, endpoints and reporting for every area. '
             'This investigator interpretation was recorded before fitting.','']
    for title,k in [('Evidence','rationale'),('Alternative explanation','alternative'),
                    ('Investigation','next_experiment'),('Prediction','prediction'),
                    ('Matched control','matched_control'),('Rejection rule','reject_if')]:
        lines.extend(['## '+title,'',worker[k],''])
    freeze_text(folder/'protocol.md','\n'.join(lines))
    operator(design)(design['proposal'],'register')
    return dict(name=design['proposal'],registration=digest(read(folder/'registration.json')),
                assignment=digest(assignment),priority=assignment['screening']['minimum_gain'])


def operator(design):
    if design['factor']=='depth':
        from .five_depth import run
    else:
        from .five_trial import run
    return run


def admit(cycle):
    policy = rules(cycle)
    if not policy:
        return
    state = cycle.state['five']
    for parent in cycle.plan['seeds']:
        if parent not in cycle.state['decisions'] or parent in state['assessments']:
            continue
        evidence = screen(parent)
        if evidence['registration']!=cycle.state['trials'][parent]:
            raise ValueError('Changed study for five-region admission')
        state['assessments'][parent] = evidence
        cycle.log('five-region eligibility',trial=parent,qualified=evidence['qualifies'],gains=evidence['gains'])
    for parent in priorities(state['assessments'].values()):
        if parent in state['assignments'] or parent in state['errors']:
            continue
        try:
            if state['fits']+policy['limits']['max_fits']>policy['max_fits']:
                raise ValueError('Insufficient remaining five-region fits')
            job = assignment(cycle,parent,state['assessments'][parent])
            entry = register(cycle,policy,parent,job)
            state['assignments'][parent] = entry
            state['fits'] += policy['limits']['max_fits']
            cycle.log('five-region assignment',trial=parent,area=job['area'],successor=entry['name'])
        except Exception as error:
            state['errors'][parent] = str(error)[:650]
            cycle.log('five-region block',trial=parent,error=state['errors'][parent])


def pending(cycle):
    state = cycle.state.get('five',{})
    entries = state.get('assignments',{})
    return {entries[k]['name']:entries[k]['registration']
            for k in sorted(entries,key=lambda x:(-entries[x]['priority'],x))
            if k not in state['reports'] and k not in state['errors']}


def assess(cycle):
    state = cycle.state['five']
    for parent,entry in state['assignments'].items():
        path = PUBLIC/entry['name']/'results.json'
        if parent in state['reports'] or parent in state['errors'] or not path.is_file():
            continue
        release = read(path)
        result = release['results']
        if entry['registration']!=release['registration'] or digest(result)!=release['result_digest']:
            raise ValueError('A fixed score belongs to another comparison')
        primary = result['comparisons'][result['reference']]['estimate']
        candidate,control = result['candidate'],result['control']
        packet = dict(area=state['assessments'][parent]['area'],primary=candidate,control=control,
                  reference=result['reference'],comparison=primary,interaction=result['interactions'],
                  effects={k:v['metrics'] for k,v in result['comparisons'].items()},
                  fields={f:{k:{m:s['whole'][m] for m in ('dice','precision','recall')}
                           for k,s in r['metrics'].items() if k in (candidate,control,result['reference'])}
                          for f,r in result['fields'].items()},
                  omissions_nm={f:r['extra'][candidate]-r['extra'][result['reference']]
                                for f,r in result['fields'].items()})
        prompt = ('You are the area investigator for this completed exploratory five-region lung TEM comparison. '
                  'Use only this packet. No tools. Primary effect is candidate minus archived overlap, '
                  'equal region weights. Values are fractions. Also inspect matched active control and '
                  'refit, region reversals, precision and recall, route preference P and faint reach F. '
                  'Greater omission length is harmful. Give a concise account of what helped, a counterexample '
                  'and the most useful controlled next question. Keep any inference separate from measurements. '
                  'This is a previously studied collection. No independent or clinical claims. Do not change '
                  'any other study. Use at most 350 words.\n'+json.dumps(packet,separators=(',',':')))
        schema = record(finding=string,counterexample=string,interpretation=string,
                        next_experiment=string,control=string,reject_if=string)
        def validate(value):
            if any(not value[k].strip() for k in schema['required']):
                raise ValueError('Incomplete five-region interpretation')
        try:
            answer,_ = cycle.turn('report-'+parent,prompt,schema,validate)
            report = dict(trial=entry['name'],assignment=entry['assignment'],outcome=release['result_digest'],
                          estimate=primary,meets_target=result['mask_gain'],method_supported=result['prediction_met'],
                          review=answer['response'],request=answer['request'],usage=answer['usage'],completed=answer['ended'])
            pin(cycle.public/'reports'/(parent+'.json'),report)
            state['reports'][parent] = digest(report)
            cycle.log('fixed comparison reviewed',trial=entry['name'],change=primary['delta']['dice'])
        except Exception as error:
            state['errors'][parent] = str(error)[:650]
            cycle.log('fixed review blocked',trial=parent,error=state['errors'][parent])
