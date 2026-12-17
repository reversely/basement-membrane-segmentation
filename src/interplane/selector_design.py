"""Require both the documented TEM bottleneck and the matched depth evidence."""
from pathlib import Path
from statistics import mean

from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source
from . import context_ranking as ranking, evidence_design, paired_design, selector_sources


BRANCH = 'selection'
OPERATOR = 'censored-ranking'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR
            or spec['primary']!='late' or spec['controls']!=list(ranking.ARMS[:-1])
            or spec['limits']['max_fits']!=0 or plan['limits']['additional_fits']!=0
            or spec['settings']['view_batch']<1 or spec['settings']['report_views']<1
            or Path(spec['evidence']).name!=spec['evidence']):
        raise ValueError('Expected exactly the four fixed rankings and no training')
    return plan,branch,spec


def baseline():
    receipt = read(selector_sources.RELEASE)
    cases = receipt['outcomes']['cases']
    fields = {}
    for f,spec in MANIFEST['fields'].items():
        rows = [c for c in cases if c['field']==f]
        if (len(rows)!=4 or [c['id'] for c in rows]!=[f+'-'+str(i+1) for i in range(len(rows))]
                or any(c['group']!=spec['group'] or ('image' in c['scores'])!=(f in MARKED) for c in rows)
                or receipt['packets'][f]['site_selection']!='W excluding '+spec['group']):
            raise ValueError('An original review slot, exclusion or drawing changed')
        if f in MARKED:
            values = [c['scores']['image'] for c in rows]
            fields[f] = dict(hits=sum(x['marked']>0 for x in values),slots=len(rows),
                             marked=sum(x['marked'] for x in values),pixels=sum(x['pixels'] for x in values))
    if len(cases)!=receipt['replayed'] or set(c['field'] for c in cases)!=set(MANIFEST['fields']):
        raise ValueError('The original study was incomplete')
    by_group = {g:mean(v['hits']/v['slots'] for f,v in fields.items() if MARKED[f]['group']==g) for g in GROUPS}
    totals = {k:sum(v[k] for v in fields.values()) for k in ('slots','hits','marked','pixels')}
    return dict(**totals,pooled=totals['hits']/totals['slots'],region_mean=mean(by_group.values()),
                regions=by_group,fields=fields,unscored=len(cases)-totals['slots'])


def question(folder):
    plan,branch,spec = specification(folder)
    seed, = plan['seeds']
    trigger = paired_design.trigger(PROGRAMS/slug(spec['depth_evidence']))
    reg,r = evidence_design.parent(seed)
    d = reg['design']
    if (trigger['source_trial']!=seed or trigger['result']!=digest(r)
            or trigger['registration']!=digest(reg) or spec['area']!=d['area']):
        raise ValueError('The held-depth motivating release changed')
    base = baseline()
    eligible = trigger['eligible'] and 0<base['hits']<base['slots']/2 and min(base['regions'].values())==0
    return dict(name=slug(spec['trial']),branch=branch,source_trial=seed,panel=digest(reg),outcome=digest(r),
                models=d['source_trial'],heads=dict(zip(('6','12'),trigger['controls'],strict=True)),
                baseline=base,prior=trigger['grids']['overlap'],common=trigger['common'],eligible=eligible,
                archive=selector_sources.code(),receipt=digest(read(selector_sources.RELEASE)),
                plan=digest(plan),protocol=source(folder/'protocol.md'),method=source(PUBLIC.parent.parent/'INTERPLANE.md'),
                evidence=source(evidence_design.MAPS/spec['evidence']),
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (q!=screen['question'] or not q['eligible'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Ranking must be commissioned for this exact censored panel')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=spec['primary'],
                controls=spec['controls'],arms=list(ranking.ARMS),limits=spec['limits'],fits=0,
                settings=spec['settings'],**{k:q[k] for k in ('source_trial','panel','outcome','models','heads',
                                         'archive','receipt','baseline','study','search','seed_offset')})
