"""Preregister the frozen-parent spatial test and price it using measured jobs only."""
from math import ceil, isfinite
from pathlib import Path

from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, read, slug, source

from . import (evidence_design, interruption_assessment, orientation_design, paired_design,
               spatial_assessment as assessment, spatial_fit, spatial_projection as projection)


KIND = 'spatial-readout'
PILOT, MAIN = 'cost', 'neighborhood'
OPERATORS = {PILOT:'spatial-cost', MAIN:'spatial-head'}
PANEL = 'five-split-depth'
GAPS = 'five-directional-gaps'
TIMING = 'depth-pair-cost'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    specs = policy['experiments']
    total = len(GROUPS)*len(spatial_fit.ARMS)
    if (plan['id']!=folder.name or policy['kind']!=KIND or plan['seeds']!=[PANEL,GAPS,TIMING]
            or set(specs)!=set(OPERATORS) or plan['limits']['additional_fits']!=total
            or policy['planning_margin']<=1 or policy['max_peak_bytes']<=0
            or len({v['trial'] for v in specs.values()})!=len(specs)):
        raise ValueError('Require independent training-only and evaluation budgets')
    for branch,spec in specs.items():
        fits = len(spatial_fit.ARMS) if branch==PILOT else total-len(spatial_fit.ARMS)
        if (spec['operator']!=OPERATORS[branch] or spec['controls']!=list(assessment.CONTROLS)
                or spec['primary']!=assessment.PRIMARY or spec['limits']['max_fits']!=fits
                or spec['limits']['fit_seconds']<=0 or spec['area']!='representation'
                or Path(spec['evidence']).name!=spec['evidence']):
            raise ValueError('The learned controls have to share one registered comparison')
    return plan,specs


def trigger(folder):
    plan,specs = specification(folder)
    policy = plan['policy']
    prior = paired_design.trigger(PROGRAMS/slug(policy['depth_evidence']))
    reg,previous = evidence_design.parent(PANEL)
    setup,result = evidence_design.parent(GAPS)
    pilot,cost = evidence_design.parent(TIMING)
    d = reg['design']
    if (prior['source_trial']!=PANEL or prior['registration']!=digest(reg) or prior['result']!=digest(previous)
            or d['sites']!='centerline' or d['parent']!='W+E' or d['grids']!=list(GRIDS)
            or setup['design']['panel']!=digest(reg) or setup['design']['outcome']!=digest(previous)
            or setup['inputs']!=reg['inputs'] or cost['measurement']['registration']!=digest(reg)):
        raise ValueError('Changed matched parents, grids, training objective or cost witness')
    evidence = orientation_design.motivation(reg,previous)
    gaps = result['summary']
    interruption_assessment.evidence(gaps)
    missed = {grid:gaps['grids'][grid]['omissions'][key('late',grid)]['regions'] for grid in GRIDS}
    eligible = (prior['eligible'] and evidence['eligible'] and not result['prediction_met']
                and all(set(row)==set(GROUPS) and min(row.values())>=0 for row in missed.values()))
    sizes = {g:len(reg['inputs'][g]['train']) for g in GROUPS}
    fold = min(GROUPS,key=lambda g:(-sizes[g],g))
    timing = cost['measurement']['timing']
    a = cost['assessment']
    if (cost['measurement']['role']!='training' or a['role']!='training'
            or cost['measurement']['receipt']!=a['prediction']
            or timing['units']['sealed_planes']!=cost['measurement']['storage']['plane_count']
            or a['sizes']['maps']!=cost['measurement']['storage']['npy_bytes']
            or any(digest({k:v for k,v in row.items() if k!='receipt'})!=row['receipt']
                   for row in (a,cost['measurement']))):
        raise ValueError('The held cost estimate requires authenticated training-only jobs')
    return dict(eligible=eligible,source_trial=PANEL,panel=digest(reg),outcome=digest(previous),
                study=d['study'],search=d['search'],seed_offset=d['seed_offset'],parent=d['parent'],
                prior=digest(prior),depth=evidence,omission_delta_nm=missed,failed_test=digest(result),
                fold=fold,sizes=sizes,timing=dict(registration=digest(pilot),release=digest(cost),
                  planes=timing['units']['sealed_planes'],sealing=timing['sealing'],sizes=a['sizes'],
                  assessment={k:a[k] for k in ('cpu_seconds','wall_seconds')}),
                spacing={f:projection.spacing(f) for f in MARKED},planning_margin=policy['planning_margin'],
                plan=digest(plan),protocol=source(folder/'protocol.md'))


def forecast(plan,q,measurement):
    """Price five full training folds even though the first two fits are reused.

    Price held projection at the training projection cost plus a complete calibration
    pass per field. Seal and assess in proportion to plane count against the
    separately published three-arm, two-grid training witness.
    """
    m = measurement
    if (m['fold']!=q['fold'] or m['fields']!=q['sizes'][q['fold']]
            or m['cutoffs']!=len(assessment.ARMS)*len(GRIDS) or m['fits']!=len(spatial_fit.ARMS)
            or m['fields']!=max(q['sizes'].values()) or m['role']!='training'
            or m['receipt']!=digest({k:v for k,v in m.items() if k!='receipt'})):
        raise ValueError('Require a complete rehearsal on a largest training fold')
    policy = plan['policy']
    limits = policy['experiments'][MAIN]['limits']
    held = len(MARKED)*m['cutoffs']
    prior = q['timing']
    ratio = held/prior['planes']
    parts = {}
    for unit in ('cpu_seconds','wall_seconds'):
        parts[unit] = dict(training=len(GROUPS)*m[unit],
                          projection_and_filters=len(MARKED)*(m['project'][unit]+m['calibrate'][unit])/m['fields'],
                          sealing=prior['sealing'][unit]*ratio,evaluation=prior['assessment'][unit]*ratio)
    size = prior['sizes']
    parts['bytes'] = dict(training=len(GROUPS)*m['bytes'],planes=ratio*(size['maps']+size['proposals']),
                         records=ratio*(size['details']+size['measurement']+size['prediction']))
    parts['peak_bytes'] = dict(controller=m['controller_peak_bytes'],worker=m['worker_peak_bytes'])
    if any(not isfinite(v) or v<=0 for costs in parts.values() for v in costs.values()):
        raise ValueError('Unmeasured or nonpositive cost')
    caps = dict(cpu_seconds=3600*limits['max_cpu_hours'],wall_seconds=limits['max_seconds'],
                bytes=limits['max_gb']*10**9,peak_bytes=policy['max_peak_bytes'])
    request = {k:ceil(policy['planning_margin']*sum(v.values())) for k,v in parts.items()}
    failed = [k for k in caps if request[k]>caps[k]]
    return dict(eligible=not failed,failed=failed,parts=parts,margin=policy['planning_margin'],caps=caps,
                request=request,held_planes=held,evaluations=len(MARKED)*len(GRIDS),
                fits=m['fits']*len(GROUPS),remaining_fits=limits['max_fits'])


def question(folder,branch):
    plan,specs = specification(folder)
    spec = specs[branch]
    q = trigger(folder)
    q.update(branch=branch,name=slug(spec['trial']),evidence=source(evidence_design.MAPS/spec['evidence']))
    if branch==MAIN:
        name = specs[PILOT]['trial']
        reg,r = evidence_design.parent(name)
        if reg['design']!=authorized(folder,PILOT):
            raise ValueError('The cost study was not commissioned on these inputs')
        cost = forecast(plan,q,r['measurement'])
        if r['forecast']!=cost or cost['eligible']!=r['prediction_met']:
            raise ValueError('The recorded resource decision changed')
        q.update(pilot=dict(trial=name,registration=digest(reg),result=digest(r)),forecast=cost,
                 eligible=q['eligible'] and cost['eligible'])
    return q


def authorized(folder,branch):
    plan,specs = specification(folder)
    q = question(folder,branch)
    spec = specs[branch]
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Require a matching independent decision before each reservation')
    return dict(operator=spec['operator'],cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=assessment.PRIMARY,
                controls=list(assessment.CONTROLS),arms=list(assessment.ARMS),grids=list(GRIDS),
                limits=spec['limits'],fits=spec['limits']['max_fits'],pilot=q.get('pilot'),
                **{k:q[k] for k in ('source_trial','panel','outcome','study','search','seed_offset','parent',
                                    'spacing','fold','plan')})
