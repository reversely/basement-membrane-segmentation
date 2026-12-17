"""Admission for a measurement of shared curved-route opportunity only."""
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, source

from . import evidence_design, interruption_assessment, successor


BRANCH = 'opportunity'
OPERATOR = 'route-census'
SEED = 'five-directional-gaps'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or plan['seeds']!=[SEED] or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['trial']!='curved-route-opportunity'
            or spec['primary']!='curved' or spec['controls']!=['late'] or spec['area']!='representation'
            or spec['settings']!={} or spec['limits']['max_fits']!=0 or plan['limits']['additional_fits']!=0
            or spec['evidence']!='curved-routes.md'):
        raise ValueError('Expected the fixed two-grid route census with no fits')
    return plan,branch,spec


def trigger(review_id):
    reg,r = evidence_design.parent(SEED)
    d = reg['design']
    folder = PROGRAMS/'late-correction'/'interruptions'
    follow = folder/'followup'
    report = read(follow/'review.json')
    decision = successor.require(folder,SEED)
    searches = [read(follow/f'search-{i}.json') for i in (1,2)]
    fields = [f for split in reg['inputs'].values() for f in split['test']]
    s = interruption_assessment.summarize(r['evaluations'],fields)
    if (d['operator']!='directional-gaps' or d['proposal']!=SEED or d['branch']!=folder.name
            or d['cycle']!=folder.parent.name or d['primary']!='directional' or d['search']!='all'
            or d['controls']!=['late','intensity'] or d['inventory']!='late-gap-inventory'
            or d['source_trial']!='five-split-depth' or digest(report)!=review_id
            or report['searches']!=list(map(digest,searches))
            or [x['query'] for x in searches]!=read(follow/'queries.json')
            or s!=r['summary'] or r['prediction_met']!=s['prediction_met']
            or r['barrier']!=digest(r['predictions']) or s['inventory']!=d['result']):
        raise ValueError('The proposal, literature or measured failure changed')
    effects = {g:s['grids'][g]['omissions'][g+'-intensity']['regions'] for g in GRIDS}
    eligible = not s['prediction_met'] and all(x>=0 for v in effects.values() for x in v.values())
    return dict(source_trial=SEED,panel=digest(reg),outcome=digest(r),review=review_id,inputs=decision,
                eligible=eligible,omission_delta_nm=effects,failed=s['failed'],
                proposed={k:report['review'][k] for k in ('change','control','prerequisites','limitation')},
                **{k:d[k] for k in ('study','search','seed_offset','inventory','registration','result')})


def question(folder):
    plan,branch,spec = specification(folder)
    return dict(name=spec['trial'],branch=branch,plan=digest(plan),protocol=source(folder/'protocol.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'),
                evidence=source(evidence_design.MAPS/spec['evidence']),**trigger(spec['source_review']))


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (q!=screen['question'] or not q['eligible'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Independent admission for this exact prerequisite is required')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=spec['primary'],
                controls=spec['controls'],arms=['curved','late'],grids=list(GRIDS),settings=spec['settings'],
                limits=spec['limits'],fits=0,**{k:q[k] for k in ('source_trial','panel','outcome','review',
                'inputs','study','search','seed_offset','inventory','registration','result')})
