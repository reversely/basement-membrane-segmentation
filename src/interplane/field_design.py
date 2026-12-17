"""The question comes from the late control. Reuse only its verified training projections."""
from pathlib import Path

from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source
from . import evidence_design, field_centering as transform, spatial_design

BRANCH = 'centering'
OPERATOR = 'field-centering'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    _,supplier = spatial_design.specification(PROGRAMS/slug(spec['projections']))
    seeds = [transform.SOURCE,*[supplier[k]['trial'] for k in (spatial_design.PILOT,spatial_design.MAIN)]]
    if (plan['id']!=folder.name or plan['seeds']!=seeds or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['area']!='robustness'
            or spec['primary']!=transform.PRIMARY or spec['controls']!=list(transform.CONTROLS)
            or spec['settings']!=dict(statistic='median',areas=list(transform.AREAS),policy='training-dice')
            or Path(spec['evidence']).name!=spec['evidence'] or spec['limits']['max_fits']!=0
            or plan['limits']['additional_fits']!=0):
        raise ValueError('Require one median contrast with complete registered controls and zero new fits')
    return plan,branch,spec


def question(folder):
    plan,branch,spec = specification(folder)
    name,pilot,study = plan['seeds']
    panel,r = evidence_design.parent(name)
    d = panel['design']
    if (d['grids']!=list(GRIDS) or d['search']!='all' or d['parent']!='W+E'
            or set(r['fields'])!=set(MARKED) or set(r['calibration'])!=set(GROUPS)):
        raise ValueError('Wrong frozen panel')
    literature = PUBLIC.parent/'literature'/'field-calibration'
    return dict(name=slug(spec['trial']),branch=branch,source_trial=name,panel=digest(panel),outcome=digest(r),
                sources=[pilot,study],plan=digest(plan),protocol=source(folder/'protocol.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'),evidence=source(evidence_design.MAPS/spec['evidence']),
                literature={k:source(literature/k) for k in ('screen.json','README.md')},
                **transform.trigger(panel,r),**{k:d[k] for k in ('study','parent','search','seed_offset')})


def bank(q):
    """Authenticate the entire cache independently of the spatial intervention's efficacy."""
    first,main = q['sources']
    p0,r0 = evidence_design.parent(first)
    p1,r1 = evidence_design.parent(main)
    panel,prev = evidence_design.parent(q['source_trial'])
    d = p1['design']
    fold = d['fold']
    if (d['pilot']!=dict(trial=first,registration=digest(p0),result=digest(r0))
            or p0['design']['operator']!=spatial_design.OPERATORS[spatial_design.PILOT]
            or d['operator']!=spatial_design.OPERATORS[spatial_design.MAIN]
            or p0['sources']!=p1['sources'] or p0['inputs']!=p1['inputs'] or p1['inputs']!=panel['inputs']
            or not p0['parent']==p1['parent']==q['panel']==digest(panel)
            or not p0['outcome']==p1['outcome']==q['outcome']==digest(prev)
            or set(r0['training'])!={fold} or set(r1['training'])!=set(GROUPS)
            or r0['training'][fold]!=r1['training'][fold] or r1['barrier']!=digest(r1['predictions'])):
        raise ValueError('Incompatible training projections, folds or late control')
    bindings = {}
    for g,row in r1['training'].items():
        prior = prev['calibration'][g]['late']
        if (row['fold']!=g or digest(row['parents'])!=prior['fitted_state_hash']
                or set(row['projections'])!=set(panel['inputs'][g]['train'])
                or set(row['policies'])!=set(GRIDS)):
            raise ValueError('Incomplete training projection bank')
        raw = {b:row['policies'][b]['late'] for b in GRIDS}
        for grid,v in raw.items():
            if (v['threshold']!=prior['thresholds'][grid] or v['training']!=prior['training'][grid]
                    or set(v['logits'])!=set(row['projections'])):
                raise ValueError('Raw sweep does not match the late control')
        for f,record in row['projections'].items():
            if (record['field']!=f or record['fold']!=g or MARKED[f]['group']==g
                    or record['parents']!=row['parents'] or record['errors']!=prior['projection_errors'][f]):
                raise ValueError('Training must use the current excluded group for every field')
        bindings[g] = dict(trial=first if g==fold else main,projection=digest(row['projections']),
                           raw={b:digest(v['logits']) for b,v in raw.items()})
    return dict(folds=bindings,sources={first:dict(registration=digest(p0),result=digest(r0)),
                                      main:dict(registration=digest(p1),result=digest(r1))}),r1['training']


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Field calibration needs an independent decision on the fixed rule')
    cache,_ = bank(q)
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=transform.PRIMARY,
                controls=list(transform.CONTROLS),arms=list(transform.ARMS),grids=list(GRIDS),limits=spec['limits'],
                fits=0,settings=spec['settings'],cache=cache,
                **{k:q[k] for k in ('source_trial','panel','outcome','sources','study','parent','search','seed_offset')})
