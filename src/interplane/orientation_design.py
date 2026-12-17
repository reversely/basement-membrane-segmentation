"""Trigger an orientation experiment only on a verified gain with repeated coverage losses."""
from math import isfinite
from pathlib import Path
from statistics import mean

from nomad_harness import fixed_board, frontier_measure
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import evidence_design, paired_design

BRANCH = 'orientation'
OPERATOR = 'axis-exchange'
ARMS = ('acquired', 'transpose', 'mean')
CONTROLS = ARMS[:-1]
PRIMARY = ARMS[-1]


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['primary']!=PRIMARY
            or spec['controls']!=list(CONTROLS) or Path(spec['evidence']).name!=spec['evidence']
            or spec['limits']['max_fits']!=0 or plan['limits']['additional_fits']!=0
            or spec['settings']['view_batch']!=1 or spec['settings']['report_views']<1):
        raise ValueError('Require both orientations, their mean and the original single-view extraction batch')
    return plan,branch,spec


def motivation(reg,r):
    """Reconstruct regional signs, including recall failures that recur on both grids."""
    d = reg['design']
    frontier_measure.validate(d,r)
    middle = d['baseline']
    for f,row in r['fields'].items():
        held = MARKED[f]['group']
        meta = MARKED[f]['image']
        if (meta['axis_i_step_nm']!=meta['axis_j_step_nm'] or not meta['axis_i_step_nm']>0
                or f not in reg['inputs'][held]['test'] or f in reg['inputs'][held]['train']):
            raise ValueError('The view requires square pixels and the original group exclusion')
        for grid in GRIDS:
            label = key('late',grid)
            threshold = r['calibration'][held]['late']['thresholds'][grid]
            if (not isfinite(threshold) or row['thresholds'][label]!=threshold
                    or not isfinite(row['extra'][label]) or not isfinite(row['extra'][key(middle,grid)])):
                raise ValueError('A frozen threshold or omission is unavailable')
    view = fixed_board.paired(r['fields'],key('late','overlap'),key('late','original'))
    gains = [g for g in GROUPS if min(view['regions'][g]['delta'][k] for k in ('dice','recall'))>0]
    same = set(GROUPS)
    comparisons = {}
    for grid in GRIDS:
        a,b = key('late',grid),key(middle,grid)
        match = fixed_board.paired(r['fields'],a,b)
        regions = {}
        for group,fold in reg['inputs'].items():
            omission = mean(r['fields'][f]['extra'][a]-r['fields'][f]['extra'][b] for f in fold['test'])
            regions[group] = dict(match['regions'][group]['delta'],omission_nm=omission)
        comparisons[grid] = dict(delta=match['delta'],regions=regions,
                                 omission_nm=mean(row['omission_nm'] for row in regions.values()))
        same.intersection_update(g for g,row in regions.items() if row['recall']<0)
    eligible = (min(view['delta'][k] for k in ('dice','recall'))>0 and len(gains)>len(GROUPS)//2
                and all(v['delta']['dice']>0 and v['omission_nm']>0 for v in comparisons.values())
                and len(same)>=2)
    return dict(eligible=eligible,grid_change=view['delta'],joint_gains=gains,losses=sorted(same),
                by_region={g:v['delta'] for g,v in view['regions'].items()},against_middle=comparisons)


def question(folder):
    plan,branch,spec = specification(folder)
    seed, = plan['seeds']
    prior = paired_design.trigger(PROGRAMS/slug(spec['depth_evidence']))
    reg,r = evidence_design.parent(seed)
    d = reg['design']
    if (prior['source_trial']!=seed or prior['result']!=digest(r)
            or prior['registration']!=digest(reg) or spec['area']!=d['area']
            or d['parent']!='W+E' or d['grids']!=list(GRIDS) or r['reference']!=key('archive','overlap')):
        raise ValueError('The source of the orientation contrast changed')
    return dict(name=slug(spec['trial']),branch=branch,source_trial=seed,panel=digest(reg),outcome=digest(r),
                models=d['source_trial'],heads=dict(zip(('6','12'),prior['controls'],strict=True)),
                **motivation(reg,r),plan=digest(plan),protocol=source(folder/'protocol.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'),evidence=source(evidence_design.MAPS/spec['evidence']),
                **{k:d[k] for k in ('study','parent','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Orientation comparison lacks independent admission for these inputs')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=PRIMARY,
                controls=list(CONTROLS),arms=list(ARMS),grids=list(GRIDS),limits=spec['limits'],fits=0,
                settings=spec['settings'],**{k:q[k] for k in ('source_trial','panel','outcome','models','heads',
                                                 'losses','study','parent','search','seed_offset')})
