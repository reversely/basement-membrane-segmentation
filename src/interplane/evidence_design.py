"""Reconstruct the numerical reason for a follow-up from public measurements."""
from statistics import mean

from nomad_harness import fixed_board, frontier_measure
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import boundary

KIND = 'paired-evidence'
OPERATORS = {'boundaries':'native-boundary', 'references':'reference-recognition'}
MAPS = PUBLIC.parent/'maps'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or policy['kind']!=KIND or spec['operator']!=OPERATORS[branch]
            or spec['limits']['max_fits']!=0 or '/' in spec['evidence'] or '\\' in spec['evidence']):
        raise ValueError('Invalid measurement plan')
    return plan, branch, spec


def parent(name):
    root = PUBLIC/slug(name)
    reg = read(root/'registration.json')
    release = checked_result(name,digest(reg))
    if (not release or reg['design']!=read(root/'design.json')
            or source(root/'protocol.md')!=reg['protocol']):
        raise ValueError('The measurement requires unchanged published inputs')
    return reg, release['results']


def boundaries(seeds, spec):
    seed, = seeds
    reg, prior = parent(seed)
    evidence = read(boundary.RELEASE)
    if (not evidence['locked_before_reveal'] or not evidence['inverted_target_rows']
            or not evidence['held_groups_excluded'] or prior['unresolved']
            or spec['primary']!=boundary.CANDIDATE):
        raise ValueError('Missing locked comparison or changed eligibility')
    effects = {}
    for name,row in prior['draws'].items():
        v = row['matched']['shuffled']
        effects[name] = dict(dice=v['estimate']['delta']['dice'],error=v['error']['delta'],
                             relative_error=v['error']['relative'])
    cases = evidence['outcomes']['cases']
    marked = [c for c in cases if 'image' in c['scores']]
    if (len(cases)!=evidence['replayed'] or len(marked)!=evidence['outcomes']['paired']
            or set(effects)!={x['trial'] for x in reg['design']['draws']}):
        raise ValueError('Missing field, interval or draw')
    losses = {}
    for case in marked:
        a,b = (case['scores'][k] for k in ('image','guided_native'))
        if a['intersection']>b['intersection'] and b['error']<a['error']:
            losses[case['id']] = dict(image=a, gradient=b, changed=case['changed_pixels']['guided_native'])
    eligible = bool(losses and effects) and all(r['dice']>0 and r['error']>0 for r in effects.values())
    return dict(eligible=eligible, draws=effects, losses=losses, count=len(cases), assessed=len(marked),
                original_lock=evidence['lock'], study=evidence['study'], acquisition=digest(evidence),
                origin={seed:dict(registration=digest(reg),result=digest(prior))},
                arms=list(boundary.ARMS), search='native', seed_offset=reg['design']['seed_offset'])


def references(seeds,spec):
    seed,comparison = seeds
    reg, prior = parent(seed)
    matched, follow = parent(comparison)
    frontier_measure.validate(matched['design'],follow)
    d = reg['design']
    m = prior['candidate']
    b = m.replace('-examples-','-')
    late = 'overlap-late'
    if (not prior['prediction_met'] or m!=follow['control'] or b not in prior['control']
            or matched['parent']!=digest(reg) or matched['inputs']!=reg['inputs']
            or matched['design']['source_trial']!=seed or spec['primary']!='local'
            or late not in follow['comparisons'] or set(reg['inputs'])!=set(GROUPS)
            or any(follow['fields'][f]['metrics'][m]!=prior['fields'][f]['metrics'][m] for f in MARKED)):
        raise ValueError('The paired example and score-average controls require the identical parent')
    contrast = fixed_board.paired(prior['fields'], m,b)
    if contrast!=prior['comparisons'][b]['estimate']:
        raise ValueError('The original native counts do not recover the hard-example intervention')
    late_change = fixed_board.paired(follow['fields'],late,m)
    regions = {}
    for group,v in contrast['regions'].items():
        p = [prior['fields'][f]['metrics'] for f in reg['inputs'][group]['test']]
        route = mean(x[m]['whole']['P']-x[b]['whole']['P'] for x in p)
        regions[group] = dict(v['delta'],route=route)
    targets = [g for g,v in regions.items() if v['recall']<0 and v['precision']>0 and v['route']<0]
    needed = spec['recurrence']
    if type(needed)!=int or not 1<=needed<=len(GROUPS):
        raise ValueError('Invalid regional replication requirement')
    return dict(eligible=contrast['delta']['dice']>0 and len(targets)>=needed,targets=targets,regions=regions,
                required=needed, anchor=contrast['candidate'], example_gain=contrast['delta'],
                alternative=late_change['candidate'],baseline=m.removeprefix('overlap-'),
                alternate=b.removeprefix('overlap-'),latest=comparison,revision=d['revision'],
                study=d['study'],search='all',seed_offset=d['seed_offset'],
                origin={seed:dict(registration=digest(reg),result=digest(prior)),
                        comparison:dict(registration=digest(matched),result=digest(follow))},
                arms=['local','mean','shift','paired','rank','nearest'])


def question(folder):
    plan,branch,spec = specification(folder)
    details = {'boundaries':boundaries,'references':references}[branch](plan['seeds'],spec)
    return dict(name=slug(spec['trial']), branch=branch, source_trial=plan['seeds'][0], **details,
                plan=digest(plan),protocol=source(folder/'protocol.md'),
                evidence=source(MAPS/spec['evidence']),method=source(PUBLIC.parent.parent/'INTERPLANE.md'))


def validate(review):
    if (review['action'] not in ('compare','defer')
            or review['action']=='compare' and (review['fit']!='exact' or review['data']!='available')
            or any(not v.strip() for v in review.values())):
        raise ValueError('The investigator must assess the actual matched test and its limits')


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    validate(approval['review'])
    if (q!=screen['question'] or not q['eligible'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise ValueError('No matching score-triggered authorization for this study')
    keep = ('source_trial','origin','search','seed_offset','arms','branch','study','baseline','alternate',
            'revision','latest','targets','required','acquisition','original_lock')
    design = dict(operator=spec['operator'], cycle=plan['id'], assignment=digest(approval),
                  area=spec['area'], proposal=q['name'], primary=spec['primary'],limits=spec['limits'],
                  **{k:q[k] for k in keep if k in q})
    if branch=='references':
        design['controls'] = [design['baseline'],design['alternate'],'late','archive',
                              *[a for a in design['arms'] if a!=design['primary']]]
    else:
        design['controls'] = list(boundary.CONTROLS)
    return design
