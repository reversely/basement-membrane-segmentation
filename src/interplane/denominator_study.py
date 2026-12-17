"""Authenticate the signed question, measure blinded contest counts, retain every exclusion."""
from pathlib import Path

from nomad_harness import data, matrix_trial, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, source, slug
from . import (directional_gaps, evidence_design, route_denominators as gate,
               route_provenance as audit, route_review, route_trial, successor)


BRANCH = 'denominators'
OPERATOR = 'route-denominators'
PRIMARY = 'unequal'
CONTROLS = tuple(k for k in gate.CLASSES if k!=PRIMARY)


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or plan['seeds']!=[audit.TRIAL] or policy['kind']!=evidence_design.KIND
            or policy['prerequisite_cycles']!=[route_review.KIND]
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['primary']!=PRIMARY
            or spec['controls']!=list(CONTROLS) or spec['area']!='representation'
            or spec['settings']!=dict(unit='accepted-pair',coverage='distinct-internal-sites')
            or Path(spec['evidence']).name!=spec['evidence'] or spec['limits']['max_fits']!=0
            or plan['limits']['additional_fits']!=0):
        raise ValueError('The contact denominator has no ranking or training allowance')
    return plan,branch,spec


def question(folder):
    plan,branch,spec = specification(folder)
    proof = gate._public()
    p,d,r = proof['proof'],proof['design'],proof['release']
    if (p['review']!=spec['source_review'] or proof['assessment']!=spec['source_decision']
            or p['decision']!='defer' or p['barrier']!=proof['replay']['barrier']):
        raise ValueError('The original proposal and the reassessment must refer to this library')
    proposal = read(PROGRAMS/d['cycle']/d['branch']/'followup'/'review.json')['review']
    s = r['summary']['grids']
    totals = {grid:{k:v[k] for k in ('competing','differential_sites','regions','differential_spans','spans')}
              for grid,v in s.items()}
    support = {f:{grid:v['differential_sites'] for grid,v in rows.items()}
               for f,rows in r['evaluations'].items()}
    eligible = (r['prediction_met'] and all(set(s[b]['regions'])==set(data.GROUPS) for b in GRIDS))
    literature = PUBLIC.parent/'literature'/'route-preference'
    return dict(name=slug(spec['trial']),branch=branch,eligible=eligible,area=spec['area'],source_trial=p['trial'],
                panel=p['registration'],outcome=p['result'],barrier=p['barrier'],review=p['review'],
                original=p['inputs'],authority=proof['assessment'],replay=proof['replay']['receipt'],
                proposal={k:proposal[k] for k in ('change','control','prediction','reject_if','prerequisites')},
                grids=totals,support=support,plan=digest(plan),protocol=source(folder/'protocol.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'),evidence=source(evidence_design.MAPS/spec['evidence']),
                literature={k:source(literature/k) for k in ('screen.json','README.md')},
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Counting needs a distinct signed decision before contact records can open')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=PRIMARY,
                controls=list(CONTROLS),arms=list(gate.CLASSES),grids=list(GRIDS),limits=spec['limits'],fits=0,
                settings=spec['settings'],**{k:q[k] for k in ('source_trial','panel','outcome','barrier','review',
                    'original','authority','replay','study','search','seed_offset')})


def setup(name):
    root = PUBLIC/slug(name)
    d = read(root/'design.json')
    if d['proposal']!=name or d!=authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned count')
    review = read(PROGRAMS/route_review.KIND/'check.json')
    modules = (gate,route_review,audit,route_trial,directional_gaps,evidence_design,successor,data,matrix_trial)
    files = [__file__,*(m.__file__ for m in modules)]
    return dict(design=d,protocol=source(root/'protocol.md'),manifest=digest(data.MANIFEST),
                inputs=review['evidence']['proof']['fields'],controller=source(trial_control.__file__),
                sources={Path(f).name:source(f) for f in files})


def validate(r):
    counts = gate.validate(r['counts'])
    if r['prediction_met']!=counts['eligible']:
        raise ValueError('The denominator rule or signed decision changed')
    return counts


def evidence(r):
    c = r['counts']
    return dict(groups=c['groups'],eligible=c['eligible'],missing=c['missing'],
                fields={f:{g:{k:v[k] for k in (*gate.COUNTS,'competing')} for g,v in row.items()}
                        for f,row in c['fields'].items()})


def execute(active):
    # One atomic query. No arm can inspect a field before the entire source lock is verified.
    job = ('all','contacts')
    rows = active.stage('measure',[job],lambda g,m,out:gate.measure())
    counts = rows[job][1]
    if (counts['assessment']!=active.design['authority'] or counts['barrier']!=active.design['barrier']
            or counts['replay']!=active.design['replay'] or active.replay and gate.measure()!=counts):
        raise ValueError('The original geometry and blinded counts must reproduce')
    r = dict(counts=counts,prediction_met=counts['eligible'])
    validate(r)
    return r


def run(name,action):
    return Trial(name,setup(name)).perform(action,execute)
