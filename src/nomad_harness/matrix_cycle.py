"""Control one pre-registered full factorial per eligible development cohort."""
import json

from . import matrix_design, matrix_policy, matrix_research, matrix_trial
from .cycle import pin
from .investigator import many, record, string
from .trial_control import PUBLIC, digest, read, source


def commission(cycle,group,policy):
    from .cycle_runner import freeze_text
    name = group['name']
    if cycle.used['fits']+group['fits']>cycle.limits['additional_fits']:
        raise RuntimeError('Insufficient uncommitted fits for the entire matrix')
    review = matrix_research.investigate(cycle,group,policy)
    design = dict(proposal=name,cycle=cycle.name,area='harness',operator='matrix',study=group['study'],
                  search=group['search'],seed_offset=group['offset'],parent='W+E',group=digest(group),
                  review=digest(review),arms=[k for k,v in group['cells'].items() if len(v)>1],
                  limits=dict(policy['limits'],max_fits=group['fits']))
    path = PUBLIC/name
    pin(path/'design.json',design)
    v = review['findings']
    lines = ['# Controlled training matrix for '+group['search']+' excluded','',
             f"[Control policy](../../cycles/{cycle.name}/combinations.md) · "
             f"[Registered queries](../../cycles/{cycle.name}/matrices/{name}/queries.json) · "
             f"[Screening and interpretation](../../cycles/{cycle.name}/matrices/{name}/review.json)",'',
             f"The complete design has {len(group['cells'])} cells, including the unchanged parent and "
             f"{len(group['factors'])} measured single interventions. Reserve {group['fits']} additional fits. "
             f"The primary comparison is {group['primary']} against {group['best_single']}.",'',
             '| Factor | Matched experiment | Gain over parent | Gain over control | Regions gaining over both |',
             '|---|---|---:|---:|---:|']
    for factor,a in group['factors'].items():
        lines.append(f"| {factor} | [{a['trial']}](../{a['trial']}/results.json) | "
                     f"{100*a['gains']['parent']:+.3f} pp | {100*a['gains']['control']:+.3f} pp | {len(a['within'])} |")
    for title,k in [('Evidence','finding'),('Transfer limits','limits'),('Prediction','prediction'),
                    ('Alternative','alternative'),('Suggested controls','control'),('Suggested falsifier','reject_if'),
                    ('Next question','next_question')]:
        lines.extend(['','## '+title,'',v[k]])
    lines.extend(['','Only the signed [controller policy](authority.json) can advance a candidate. '
                  'Investigator suggestions outside the registered design are advisory.'])
    freeze_text(path/'protocol.md','\n'.join(lines)+'\n')
    matrix_trial.run(name,'register')
    return digest(read(path/'registration.json'))


def assess(cycle,name,entry):
    root = PUBLIC/name
    released = read(root/'results.json')
    r = released['results']
    if digest(r)!=released['result_digest'] or released['registration']!=entry['registration']:
        raise ValueError('Unmatched factorial report')
    matrix_policy.verify_release(name,r)
    summary = {k:dict(scores=v['parent']['candidate'],over_single=v['best']['delta'],
                      additions={i:e['delta']['dice'] for i,e in v['additions'].items()})
               for k,v in r['effects'].items()}
    packet = dict(primary=r['candidate'],single=r['control'],cells=summary,interactions=r['interactions'],
                  conditional=r['conditional'],supported=r['accepted'])
    prompt = ('Review this complete lung TEM factorial study. No file access or tools. Scores are fractions. '
              'Each addition is the Dice effect of that factor holding the rest of the cell fixed. '
              'Describe the primary outcome, positive and negative interactions, and the simplest combination '
              'worth testing further. A combination must beat the best single and every immediate subset. '
              'Choose only names from supported, or none if there is no such cell. Specify one distinct '
              'mechanistic follow-up with a matched control and a falsification criterion. Under 500 words.\n'
              +json.dumps(packet,separators=(',',':')))
    schema = record(conclusion=string,interactions=string,counterexample=string,
                    candidates=many(string),next_experiment=string,control=string,reject_if=string)
    def validate(response):
        if set(response['candidates'])-set(r['accepted']) or bool(response['candidates'])!=bool(r['accepted']):
            raise ValueError('Unsupported recommendation for a factorial change')
    answer,_ = cycle.turn('interpret-'+name,prompt,schema,validate)
    report = dict(trial=name,outcome=released['result_digest'],review=answer['response'],
                  request=answer['request'],usage=answer['usage'],completed=answer['ended'])
    pin(cycle.public/'matrices'/name/'report.json',report)
    return digest(report)


def advance(cycle):
    path = cycle.public/'combinations.json'
    if not path.exists():
        return
    policy = read(path)
    identity = digest(dict(policy=policy,protocol=source(cycle.public/'combinations.md')))
    state = cycle.state.setdefault('matrix',dict(identity=identity,assignments={},errors={}))
    if state['identity']!=identity:
        raise ValueError('The combination policy is immutable after enrollment')
    for name,group in matrix_design.groups(cycle.plan,policy).items():
        if name in state['errors'] or name in cycle.state['errors']:
            continue
        try:
            entry = state['assignments'].get(name)
            if not entry:
                cycle.log('matrix eligibility',trial=name,combinations=len(group['cells']),fits=group['fits'])
                identity = commission(cycle,group,policy)
                entry = state['assignments'][name] = dict(registration=identity,group=digest(group),fits=group['fits'])
                cycle.used['fits'] += group['fits']
                cycle.log('matrix commissioned',trial=name,additional_fits=group['fits'])
            elif entry['group']!=digest(group):
                raise ValueError('A matched source changed after registration')
            if 'authority' not in entry:
                authority = matrix_policy.authority(name)
                pin(PUBLIC/name/'authority.json',authority)
                entry['authority'] = digest(authority)
                cycle.log('matrix policy verified',trial=name,rule=authority['accepted_if'])
            if 'report' not in entry and (PUBLIC/name/'results.json').exists():
                entry['report'] = assess(cycle,name,entry)
                cycle.log('matrix interpreted',trial=name)
        except Exception as exc:
            state['errors'][name] = str(exc)[:650]
            cycle.log('matrix blocked',trial=name,reason=state['errors'][name])


def pending(cycle):
    state = cycle.state.get('matrix',{})
    return {k:v['registration'] for k,v in state.get('assignments',{}).items()
            if 'report' not in v and k not in state['errors']}
