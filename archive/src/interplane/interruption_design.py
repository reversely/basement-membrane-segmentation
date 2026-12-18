"""Bind one directional intervention to the reassessment of the exact deferred proposal."""
from pathlib import Path

from nomad_harness.cycle_records import PROGRAMS, checked_result
from nomad_harness.data import GROUPS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import evidence_design, gap_inventory, prerequisite_cycle, prerequisites

BRANCH = 'interruptions'
OPERATOR = 'directional-gaps'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR
            or spec['primary']!='directional' or spec['controls']!=['late','intensity']
            or spec['limits']['max_fits']!=len(GROUPS)
            or plan['limits']['additional_fits']!=len(GROUPS)
            or Path(spec['evidence']).name!=spec['evidence']):
        raise ValueError('Expected the entire three-arm, five-fold comparison')
    return plan,branch,spec


def resolve(plan,spec):
    """The review can only resolve the single documented assignment question."""
    parent,inventory = plan['seeds']
    path = PUBLIC/slug(inventory)
    reg = read(path/'registration.json')
    d = reg['design']
    root = PROGRAMS/slug(d['cycle'])
    admission = read(root/'registration.json')
    if (d!=prerequisites.design(root) or d['proposal']!=inventory or d['primary']!='gaps'
            or d['source_trial']!=parent or spec['area']!=d['area']
            or admission['name']!=inventory or admission['registration']!=digest(reg)
            or d['review']!=admission['review'] or d['inputs']!=admission['source_decision']
            or reg['protocol']!=source(path/'protocol.md')):
        raise ValueError('The released omission check is not the signed prerequisite')
    release = checked_result(inventory,digest(reg))
    _,_,previous,review,decision,original = prerequisites.proposal(root)
    if not release or not release['results']['confirmed'] or release['results']['missing']:
        raise PermissionError('The omission prerequisite has not passed')
    approval = prerequisite_cycle.verified(root,d,release)
    required = spec['resolution']
    unresolved = [x for x in decision['classification']['inputs'] if x['origin'] not in ('derived','acquired')]
    if (decision['decision']!='defer' or digest(decision)!=required['inputs']
            or digest(review)!=required['review'] or digest(approval)!=required['assessment']
            or unresolved!=[dict(origin='unknown',section='prerequisites',evidence=required['evidence'])]
            or approval['assessment']['action']!='investigate' or approval['assessment']['source']!='verified'):
        raise PermissionError('No signed resolution for these source requirements')
    r = release['results']
    proof = gap_inventory.routing(previous,original['results'])
    settings = d['settings']
    if (proof!=r['routing'] or settings['arm']!='late' or list(GRIDS)!=settings['grids']
            or gap_inventory.summarize(proof,r['coverage'],settings['target'])
               != {k:v for k,v in r.items() if k!='training_barrier'}):
        raise ValueError('Omissions, original weights or assignment are not reproducible')
    return reg,release,approval,review


def question(folder):
    plan,branch,spec = specification(folder)
    reg,release,approval,report = resolve(plan,spec)
    d = reg['design']
    r = release['results']
    target = d['settings']['target']
    v = report['review']
    return dict(name=slug(spec['trial']),branch=branch,source_trial=d['source_trial'],
                panel=d['parent'],outcome=d['outcome'],inventory=d['proposal'],
                registration=digest(reg),result=release['result_digest'],assessment=digest(approval),
                assignment=r['routing']['assignment'],eligible=True,target=target,
                proposed={k:v[k] for k in ('prediction','change','control','reject_if','prerequisites')},
                prior=approval['assessment'],evidence=source(evidence_design.MAPS/spec['evidence']),
                counts=r['distinct_bounded_spans'],plan=digest(plan),protocol=source(folder/'protocol.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'),
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (screen['question']!=q or approval['screening']!=digest(screen) or not q['eligible']
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('A separate admission must cover this exact correction')
    return dict(operator=spec['operator'],cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=spec['primary'],
                controls=spec['controls'],arms=['late','directional','intensity'],grids=list(GRIDS),
                limits=spec['limits'],fits=len(GROUPS),target=q['target'],inputs=spec['resolution'],
                **{k:q[k] for k in ('source_trial','panel','outcome','inventory','registration','result',
                                     'assessment','study','search','seed_offset')})
