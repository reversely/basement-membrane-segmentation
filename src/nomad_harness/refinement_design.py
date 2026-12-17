"""Bind a development investigator's method to its two draws, negative cases and exact controls."""
from statistics import mean

from . import score_review
from .data import GROUPS, MARKED
from .trial_control import PUBLIC, digest, read, slug, source


def rules(root):
    p = read(root/'refinements.json')
    if (p['version']!=1 or p['scope']!='development' or p['admit']!='two-draw-reversal-and-screened-method'
            or set(p['families'])!={'head','depth'} or set(p['families']) & set(p['unavailable'])):
        raise ValueError('Unknown refinement policy')
    for f in p['families'].values():
        if (len(set(f['arms']))!=len(f['arms']) or not {f['parent'],f['control']}<=set(f['required'])
                or not set(f['required'])<=set(f['arms'])-{f['primary']} or f['primary'] not in f['arms']):
            raise ValueError('Invalid refinement controls')
    if sum(2*(len(GROUPS)-1)*v['new_fits_per_fold'] for v in p['families'].values())>p['max_fits']:
        raise ValueError('No room for both draws')
    return p,digest(dict(policy=p,protocol=source(root/'refinements.md')))


def proposal(root,name):
    file = slug(name)+'.json'
    decision = read(root/'decisions'/file)
    review = read(root/'reviews'/file)
    search = read(root/'searches'/file)
    v = review['review']
    included = sorted(r['id'] for r in v['screening'] if r['status']=='included')
    screened = [r['id'] for r in v['screening']]
    if (review['trial']!=name or review['decision']!=digest(decision) or decision['decision']['action']!='research'
            or decision['turn']['response_digest']!=digest(decision['decision'])
            or review['search']!=search['response_digest'] or search['server']!='valency'
            or search['decision']!=digest(decision) or set(screened)!={p['id'] for p in search['papers']}
            or len(screened)!=len(set(screened)) or review['retained']!=included or v['action']!='propose'
            or not v['sources'] or set(v['sources'])-set(included)):
        raise ValueError('Invalid screened proposal')
    return review


def reviewed(root,name):
    plan,entry = score_review.outcome(name)
    d,r = plan['design'],entry['results']
    decision = read(root/'decisions'/(name+'.json'))
    if (decision['trial']!=name or decision['cycle']!=root.name or decision['registration']!=digest(plan)
            or decision['outcome']!=entry['result_digest'] or digest(decision['decision'])!=decision['turn']['response_digest']
            or d['search'] not in GROUPS or not d['parent']=='W+E' or set(r['comparisons'])!={'parent',r['control']}):
        raise ValueError('Unbound development decision')
    packet,pointers = score_review.packet(name,decision['history'],decision['options'])
    if score_review.validate(packet,pointers,decision['decision'])!=decision['evidence']:
        raise ValueError('Decision does not cite the score release')
    changes = {}
    for k,c in r['comparisons'].items():
        e = c['estimate']
        changes[k] = dict(delta=e['delta'],relative=e['relative'],
                          regions={g:v['delta'] for g,v in e['regions'].items()},
                          fields={f:v['metrics'][r['candidate']]['whole']['dice']-v['metrics'][k]['whole']['dice']
                                  for f,v in r['fields'].items()})
    return dict(trial=name,registration=digest(plan),outcome=entry['result_digest'],decision=digest(decision),
                draw=d['seed_offset'],candidate=r['candidate'],changes=changes,
                positive=r['prediction_met'] and all(x['delta']['dice']>0 for x in changes.values()))


def reversal(draws,recipe):
    """Return the most consistent loss using only signed development records."""
    a,b = recipe['regional_control'],recipe['field_control']
    regions = {}
    for g in sorted(draws[0]['changes'][a]['regions']):
        paired = [row['changes'][a]['regions'][g] for row in draws]
        if all(v['dice']<0 and v['recall']<0 for v in paired):
            regions[g] = mean(v['recall'] for v in paired)
    if not regions:
        return None,[]
    region = min(regions,key=lambda k:(regions[k],k))
    fields = {}
    for f in draws[0]['changes'][b]['fields']:
        effects = [row['changes'][b]['fields'][f] for row in draws]
        if MARKED[f]['group']==region and max(effects)<0:
            fields[f] = mean(effects)
    return region,sorted(fields,key=lambda k:(fields[k],k))


def screen(root,name):
    spec,identity = rules(root)
    rev = proposal(root,name)
    d = read(PUBLIC/name/'design.json')
    if 'repeat_of' not in d:
        raise ValueError('Proposal needs an independent draw')
    base = slug(d['repeat_of'])
    p = read(PUBLIC/base/'design.json')
    first = read(root/'decisions'/(base+'.json'))
    policy = read(root/'plan.json')['policy']
    if (p['seed_offset']!=0 or policy['second_draw']<=0 or d!=dict(p,cycle=root.name,proposal=name,repeat_of=base,
           seed_offset=policy['second_draw'],decision=digest(first)) or first['decision']['action']!='replicate'):
        raise ValueError('Not an exact independent repeat')
    draws = [reviewed(root,t) for t in (base,name)]
    family = d['operator']
    recipe = spec['families'].get(family)
    region,fields = reversal(draws,recipe) if recipe else (None,[])
    if not all(r['positive'] for r in draws):
        reason = 'At least one draw failed its original matched comparison.'
    elif not recipe:
        reason = spec['unavailable'].get(family,'No verified operator implements this proposal.')
    elif not region:
        reason = 'No region lost both Dice and recall on both draws.'
    elif recipe['operator']=='fusion' and not fields:
        reason = 'No field in the target region lost Dice to the alternative depth twice.'
    else:
        reason = ''
    return dict(parent=name,base=base,review=digest(rev),policy=identity,family=family,area=d['area'],
                search=d['search'],draws=draws,region=region,fields=fields,recipe=recipe,eligible=not reason,
                reason=reason or 'Both draws improved mean Dice and reproduced the same regional loss.',
                fits=0 if reason else len(draws)*(len(GROUPS)-1)*recipe['new_fits_per_fold'])


def validate(q,v,method):
    if (not q['eligible'] or set(v['references'])!=set(method['sources'])
            or len(v['references'])!=len(set(v['references']))
            or any(not v[k].strip() for k in ('reason','control','risk','refutation'))):
        raise ValueError('Unsupported area assignment')
    if v['decision']=='execute' and (v['correspondence']!='exact' or v['data']!='available'):
        raise ValueError('An exact proposal and available data are required')


def design(root,assignment,source_trial):
    q,v = assignment['question'],assignment['decision']
    if (q!=screen(root,q['parent']) or digest(v)!=assignment['response_digest']
            or source_trial not in (q['base'],q['parent']) or v['decision']!='execute'):
        raise ValueError('Unbound refinement assignment')
    validate(q,v,proposal(root,q['parent'])['review'])
    policy,_ = rules(root)
    d = read(PUBLIC/source_trial/'design.json')
    recipe = q['recipe']
    return dict(operator='refinement',proposal=slug(recipe['operator']+'-'+source_trial),
                source_trial=source_trial,reviewed=q['parent'],cycle=root.name,area=d['area'],
                search=d['search'],seed_offset=d['seed_offset'],study=d['study'],parent=d['parent'],
                recipe=recipe,arms=recipe['arms'],primary=recipe['primary'],control=recipe['control'],
                region=q['region'],fields=q['fields'],assignment=digest(assignment),
                limits=dict(policy['limits'],max_fits=q['fits']//len(q['draws'])))
