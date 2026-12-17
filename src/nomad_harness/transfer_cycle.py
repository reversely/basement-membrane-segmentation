"""Assign every qualified development combination to a single fixed, matched trial."""
import json
from statistics import mean

from . import transfer_design
from .cycle import pin
from .data import MARKED
from .investigator import choice, record, string
from .trial_control import PUBLIC, digest, read


def brief(s):
    result = read(PUBLIC/s['trial']/'results.json')['results']
    return dict(primary=s['primary'],strongest_single=s['single'],admitted=s['eligible'],
                controls=s['controls'],interactions=result['interactions'],conditional=result['conditional'])


def findings(s,r):
    if set(r['cases'])!={'overlap-'+k for k in s['admitted']} or r['candidate']!='overlap-'+s['primary']:
        raise ValueError('Released cells differ from the registered questions')
    packet = {}
    for arm,case in r['cases'].items():
        ref = case['reference']
        expected = ['overlap-'+k for k in s['controls'][arm.removeprefix('overlap-')]]
        comps = case['comparisons']
        if (case['control']!=expected or arm!=case['candidate'] or
                case['prediction_met']!=all(comps[k]['estimate']['delta']['dice']>0 for k in expected)):
            raise ValueError('Changed fixed decision rule')
        estimate = comps[ref]['estimate']
        gaps = {f:x['extra'][arm]-x['extra'][ref] for f,x in r['fields'].items()}
        packet[arm] = dict(scores=estimate['candidate'],supported=case['prediction_met'],
            gains={k:comps[k]['estimate']['delta']['dice'] for k in expected},
            diagnostics={k:comps[ref]['metrics'][k] for k in ('R','F','P','Q10','displacement_nm')},
            regions={k:row['delta'] for k,row in estimate['regions'].items()},
            omission_change_nm={k:mean(v for f,v in gaps.items() if MARKED[f]['group']==k)
                                for k in estimate['regions']},grid_interaction=case['interactions']['archive'],
            original_gain=case['original']['comparisons']['original-archive']['estimate']['delta']['dice'])
    return dict(primary=r['candidate'],reference=next(iter(r['cases'].values()))['comparisons']['overlap-archive']
                ['estimate']['parent'],cases=packet)


def investigate(cycle,policy,s,release=None):
    state = cycle.state['transfer']
    name = s['trial']
    if release is None:
        packet = brief(s)
        task = 'transfer-plan-'+name
        regions = sorted(next(iter(s['eligible'].values()))['regions'])
        schema = record(primary=choice([s['primary']]),prediction=string,alternative=string,
                        risk_region=choice(regions),counterexample=string,control=string,reject_if=string)
        instructions = (
            'You own the combination investigation for lung TEM segmentation. Only completed development '
            'scores are provided. Analyze which gains might survive the five-region test. Each admitted key '
            'has beaten the strongest single and each immediate subset on the same original grid. The gains '
            'named after a factor measure the benefit of adding it last. Region deltas are against the best '
            'single. All admitted cells must be tested. Preserve the listed primary. The common comparison '
            'will refit and test on rotating groups with training-only calibration and includes the original '
            'and overlapping grids. The primary grid is overlap. A combination has to beat archived overlap, '
            'local logistic refit, every single and every immediate subset. Identify a measured development '
            'risk region, give a competing explanation, a field risk, a testable forecast and rejection rule. '
            'Do not assume independent specimens or invent thresholds, labels or additional experiments.')
    else:
        packet = findings(s,release['results'])
        task = 'transfer-report-'+name
        schema = record(finding=string,interaction=string,counterexample=string,interpretation=string,
                        next_experiment=string,control=string,reject_if=string)
        instructions = (
            'Interpret this complete five-region lung TEM combination experiment. Start with the registered '
            'primary, then discuss any other supported cases and explain any losses against simpler models. '
            'Higher Dice is better. A positive omission change indicates longer missed stretches along a '
            'drawing. Describe precision and recall, evidence for route choice P and faint reach F, reversals '
            'and dependence on grid spacing. Give the single next most discriminating controlled question, '
            'accounting for reuse of previously studied fields. Make no independent validation claim.')
    def validate(response):
        if any(not isinstance(response.get(k),str) or not response[k].strip() for k in schema['required']):
            raise ValueError('Incomplete combination investigator response')
        for k,rule in schema['properties'].items():
            if 'enum' in rule and response[k] not in rule['enum']:
                raise ValueError('Unknown combination or development region')
    prompt = (instructions+' No tools. Use only this packet. Rates are fractions and differences are absolute. '
              'Use at most 415 words.\n'+json.dumps(packet,separators=(',',':')))
    used = sum(len(a) for k,a in cycle.state['attempts'].items() if k.startswith('transfer-'))
    if used>=policy['max_turns'] and not any(a['status']=='accepted' for a in cycle.state['attempts'].get(task,[])):
        raise RuntimeError('Transfer investigator allowance exhausted')
    answer,_ = cycle.turn(task,prompt,schema,validate)
    item = dict(screening=s,policy=state['identity'],review=answer['response'],packet=digest(packet),
                response_digest=answer['response_digest'],request=answer['request'],usage=answer['usage'],
                completed=answer['ended'])
    if release:
        item.update(outcome=release['result_digest'],registration=release['registration'])
    path = cycle.public/'transfers'/name/('report.json' if release else 'assignment.json')
    pin(path,item)
    return item


def register(cycle,item):
    from .cycle_runner import freeze_text
    from .transfer_trial import run
    d = transfer_design.design(cycle.public,item)
    folder = PUBLIC/d['proposal']
    pin(folder/'design.json',d)
    s,v = item['screening'],item['review']
    name = s['trial']
    lines = ['# Five-region transfer of development combinations','',
             f"[Development matrix](../{name}/README.md) · [Shared protocol](../../cycles/{cycle.name}/transfer.md) · "
             f"[Investigator assignment](../../cycles/{cycle.name}/transfers/{name}/assignment.json)",'',
             f"The primary cell is **{s['primary']}**. Every qualifying change is included. "
             f"Reserve {s['fits']} new fits across five groups. The registered primary grid is overlap. "
             'Positive changes are required against every control below.','',
             '| Candidate | Smallest development gain | Fixed controls |','|---|---:|---|']
    lines += [f"| {k} | {s['eligible'][k]['minimum']*100:+.3f} pp | {', '.join(s['controls'][k])} |" for k in s['admitted']]
    for title,k in [('Prediction','prediction'),('Alternative','alternative'),
                    ('Risk in '+v['risk_region'],'counterexample'),('Controls','control'),('Rejection rule','reject_if')]:
        lines.extend(['','## '+title,'',v[k]])
    freeze_text(folder/'protocol.md','\n'.join(lines)+'\n')
    run(d['proposal'],'register')
    return dict(name=d['proposal'],registration=digest(read(folder/'registration.json')),fits=s['fits'])


def pending(cycle):
    state = cycle.state.get('transfer',{})
    return {v['job']['name']:v['job']['registration'] for k,v in state.get('entries',{}).items()
            if 'job' in v and 'report' not in v and k not in state['errors']}


def advance(cycle):
    if not (cycle.public/'transfer.json').is_file():
        return
    policy,identity = transfer_design.policy(cycle.public)
    state = cycle.state.setdefault('transfer',dict(identity=identity,entries={},errors={},fits=0))
    if state['identity']!=identity:
        raise ValueError('The transfer protocol is locked')
    for name,parent in cycle.state.get('matrix',{}).get('assignments',{}).items():
        path = PUBLIC/name/'results.json'
        if name in state['errors'] or not path.is_file():
            continue
        entry = state['entries'].setdefault(name,{})
        if entry.get('closed') or 'report' in entry:
            continue
        try:
            if 'screening' not in entry:
                s = transfer_design.screen(name)
                if s['registration']!=parent['registration']:
                    raise ValueError('Wrong factorial release')
                entry.update(screening=s,closed=not s['admitted'])
                pin(cycle.public/'transfers'/name/'screening.json',s)
                cycle.log('transfer eligibility',trial=name,admitted=s['admitted'],fits=s['fits'])
            s = entry['screening']
            if not s['admitted']:
                continue
            if 'job' not in entry and s['fits']+state['fits']>policy['max_fits']:
                raise RuntimeError('Insufficient fits for the complete set of transferred cells')
            if 'assignment' not in entry:
                entry['assignment'] = digest(investigate(cycle,policy,s))
                cycle.log('transfer assigned',trial=name,primary=s['primary'])
            if 'job' not in entry:
                remaining = sorted(k for k in s['singles'].values() if not (PUBLIC/k/'results.json').is_file())
                if remaining:
                    if any(k not in cycle.state['five']['assignments'] or k in cycle.state['five']['errors']
                           or v in cycle.state['errors'] for k,v in
                           ((v.removeprefix('five-'),v) for v in remaining)):
                        raise ValueError('Missing prerequisite five-region assignment')
                    if remaining!=entry.get('waiting'):
                        entry['waiting'] = remaining
                        cycle.log('transfer awaiting fixed controls',trial=name,trials=remaining)
                    continue
                item = read(cycle.public/'transfers'/name/'assignment.json')
                if digest(item)!=entry['assignment']:
                    raise ValueError('Changed investigator assignment')
                entry['job'] = register(cycle,item)
                entry.pop('waiting',None)
                state['fits'] += s['fits']
                cycle.log('transfer registered',trial=name,successor=entry['job']['name'],fits=s['fits'])
            release = PUBLIC/entry['job']['name']/'results.json'
            if release.is_file():
                r = read(release)
                if r['registration']!=entry['job']['registration'] or digest(r['results'])!=r['result_digest']:
                    raise ValueError('Invalid transfer release')
                entry['report'] = digest(investigate(cycle,policy,s,r))
                cycle.log('transfer interpreted',trial=entry['job']['name'],supported=r['results']['supported'])
        except Exception as error:
            state['errors'][name] = str(error)[:650]
            cycle.log('transfer blocked',trial=name,reason=state['errors'][name])
