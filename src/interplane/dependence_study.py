"""Blinded spatial support in the signed route denominator. No path choice is made."""
from pathlib import Path

from nomad_harness import data, geometry, matrix_trial, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, source, slug
from . import (curved_routes, denominator_study, directional_gaps, evidence_design, internal_gaps,
               route_denominators as gate, route_dependence as links, route_provenance, route_review,
               route_trial, successor)

BRANCH = 'dependence'
OPERATOR = 'route-dependence'
PRIMARY = 'residual'
CONTROLS = ('unequal','components')


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (folder.name!=plan['id'] or policy['kind']!=evidence_design.KIND or plan['seeds']!=[links.SOURCE]
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['area']!='representation'
            or spec['primary']!=PRIMARY or spec['controls']!=list(CONTROLS)
            or spec['settings']!=dict(unit='unequal',edges=['endpoint','added-pixel','bounded-span'],
                                       removal='largest-per-field',weight='contest')
            or Path(spec['evidence']).name!=spec['evidence'] or spec['limits']['max_fits']!=0
            or plan['limits']['additional_fits']!=0):
        raise ValueError('Authorize only the blinded dependence measurement')
    return plan,branch,spec


def question(folder):
    plan,branch,spec = specification(folder)
    source_meta,c = links._public()
    reg = read(PUBLIC/links.SOURCE/'registration.json')
    d = reg['design']
    previous = PROGRAMS/slug(d['cycle'])/slug(d['branch'])
    interpretation = read(previous/'interpretation.json')
    report = read(previous/'followup'/'review.json')
    proposal = report['review']
    if (d!=denominator_study.authorized(previous.parent) or digest(report)!=spec['source_review']
            or report['interpretation']!=digest(interpretation) or digest(proposal)!=report['response_digest']
            or interpretation['outcome']!=source_meta['result'] or proposal['action']!='defer'):
        raise ValueError('The measured denominator and independent deferral must match')
    # This authorizes a request for a feasibility review. Neither a pass nor a
    # deferral at this point permits scores to be joined to marked-side counts.
    fields = {f:{b:v['unequal'] for b,v in values.items()} for f,values in c['fields'].items()}
    return dict(name=slug(spec['trial']),eligible=c['eligible'],branch=branch,area=spec['area'],
                source_trial=links.SOURCE,panel=source_meta['registration'],outcome=source_meta['result'],
                counts=c['receipt'],barrier=c['barrier'],review=digest(report),groups=c['groups'],fields=fields,
                reason=proposal['limitation'],audit=proposal['change'],prerequisites=proposal['prerequisites'],
                plan=digest(plan),protocol=source(folder/'protocol.md'),
                evidence=source(evidence_design.MAPS/spec['evidence']),
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    approval = read(folder/branch/'assignment.json')
    screen = read(folder/branch/'screening.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('The component audit needs a distinct approval')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,proposal=q['name'],area=q['area'],
                assignment=digest(approval),screening=digest(screen),primary=PRIMARY,controls=list(CONTROLS),
                arms=[PRIMARY,*CONTROLS],grids=list(GRIDS),limits=spec['limits'],fits=0,settings=spec['settings'],
                **{k:q[k] for k in ('source_trial','panel','outcome','counts','barrier','review','study','search',
                                    'seed_offset')})


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d!=authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned dependence audit')
    modules = (curved_routes,denominator_study,directional_gaps,evidence_design,internal_gaps,gate,links,
               route_provenance,route_review,route_trial,successor,data,geometry,matrix_trial)
    files = [__file__,*(m.__file__ for m in modules)]
    _,c = links._public()
    return dict(design=d,inputs=c['fields'],manifest=digest(data.MANIFEST),protocol=source(folder/'protocol.md'),
                controller=source(trial_control.__file__),sources={Path(f).name:source(f) for f in files})


def validate(r):
    result = links.validate(r['dependence'])
    if result['eligible']!=r['prediction_met']:
        raise ValueError('Different decision on residual coverage')
    return result


def execute(active):
    job = ('all','components')
    audit = active.stage('measure',[job],lambda g,m,out:links.measure())[job][1]
    if (audit['counts']!=active.design['counts'] or audit['barrier']!=active.design['barrier']
            or active.replay and links.measure()!=audit):
        raise ValueError('Different frozen contacts or component geometry')
    r = dict(dependence=audit,prediction_met=audit['eligible'])
    validate(r)
    return r


def run(name,action):
    return Trial(name,setup(name)).perform(action,execute)
