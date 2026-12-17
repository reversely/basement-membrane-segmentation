"""Scope and score gates for controlled interventions on the released joint classifier."""
from . import fixed_board, objective_design, objective_records
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key
from .trial_control import PUBLIC, digest, read, slug, source


KIND = 'joint-readouts'
SINGLE = ('representation','sampling')
ROUTES = {
    'representation':dict(split=('split','parent'),reversed=('reversed','parent'),early=('early','parent')),
    'sampling':dict(spatial=('single','spatial'),ordered=('single','ordered')),
    'interaction':dict(combined=('split','spatial'))
}


def rules(root):
    plan = read(root/'plan.json')
    p = plan['policy']
    experiments = p['experiments']
    if (plan['id']!=root.name or p['kind']!=KIND or p['scope']!='fixed-exploratory'
            or len(plan['seeds'])!=1 or tuple(experiments)!=tuple(ROUTES)
            or len({slug(row['trial']) for row in experiments.values()})!=len(ROUTES)
            or p['grids']!=list(GRIDS) or p['grid']!='overlap'
            or not 1<p['recurrence']<=len(GROUPS)
            or any(spec['primary']!=next(iter(ROUTES[k])) for k,spec in experiments.items())
            or sum(len(v)*len(GROUPS) for v in ROUTES.values())!=plan['limits']['additional_fits']):
        raise ValueError('Different intervention, folds or reservations')
    maps = {k:source(root.parent.parent/'maps'/('frontier-'+k+'.md')) for k in SINGLE}
    authority = digest(dict(plan=plan,protocol=source(root/'protocol.md'),maps=maps))
    return plan,p,authority


def incumbent(root,plan):
    name = slug(plan['seeds'][0])
    reg,r = objective_design.released(name)
    d = reg['design']
    origin = root.parent/slug(plan['policy']['predecessor'])/'objective-matrix'/name
    report = read(origin/'report.json')
    if (d['operator']!='objective-matrix' or d['sites']!='centerline' or d['cycle']!=origin.parent.parent.name
            or d['parent']!='W+E' or d['primary']!='centerline-'+d['champion']
            or set(d['champion'].split('-'))!={'depth','course','head','examples'}
            or d['grids']!=list(GRIDS) or r['candidate']!=key(d['primary'],'overlap')
            or not r['prediction_met'] or r['candidate'] not in r['supported']
            or r['reference']!=key('archive','overlap')):
        raise ValueError('Expected a supported five-region joint classifier')
    objective_design.verify(reg,r,report,objective_records.findings(reg,r))
    case = r['cases'][r['candidate']]
    objective_design.contrasts(r,r['candidate'],case['control'],case)
    if (r['comparisons']!=case['comparisons'] or r['control']!=case['control']
            or not case['prediction_met'] or d['primary'] not in d['admitted']):
        raise ValueError('Changed primary contrasts')
    return reg,r,report


def removal(d,factor):
    return '-'.join(part for part in d['primary'].split('-') if part!=factor)


def recurrence(d,r,factor):
    """Compare each removal both with and without the added centerline term."""
    changes = {}
    for label,arm in [('centerline',d['primary']),('untreated',d['champion'])]:
        a,b = (key(k,'overlap') for k in (arm,'-'.join(x for x in arm.split('-') if x!=factor)))
        paired = fixed_board.paired(r['fields'],a,b)
        changes[label] = dict(primary=a,removed=b,delta=paired['delta'],relative=paired['relative'],
                              regions={g:v['delta'] for g,v in paired['regions'].items()})
    losses = [g for g in GROUPS if all(c['regions'][g]['recall']<0 for c in changes.values())]
    return dict(contrasts=changes,regional_losses=losses,benefit=all(c['delta']['dice']>0 for c in changes.values()))


def previous(root,p):
    from . import frontier_measure
    records = {}
    for k in SINGLE:
        name = p['experiments'][k]['trial']
        reg,v = objective_design.released(name)
        d = reg['design']
        if d!=design(root,k):
            raise ValueError('Changed single intervention in factorial extension')
        frontier_measure.validate(d,v)
        report = read(root/k/'interpretation.json')
        if (report['outcome']!=digest(v) or report['response_digest']!=digest(report['hypotheses'])
                or report['packet']!=digest(frontier_measure.packet(d,v))):
            raise ValueError('Unbound single-intervention assessment')
        records[k] = dict(trial=name,registration=digest(reg),outcome=digest(v),arm=d['primary'],
                          comparison=v['decision'],interpretation=digest(report))
    return records


def screen(root,branch):
    plan,p,identity = rules(root)
    spec = p['experiments'][branch]
    reg,r,report = incumbent(root,plan)
    d = reg['design']
    prior = previous(root,p) if branch=='interaction' else {}
    signals = {k:recurrence(d,r,k) for k in ('depth','examples')}
    active = signals['depth' if branch=='representation' else 'examples']
    eligible = (all(v['comparison']['supported'] for v in prior.values()) if prior else
                active['benefit'] and len(active['regional_losses'])>=p['recurrence'])
    tests = {k:dict(routing=x,assignment=y) for k,(x,y) in ROUTES[branch].items()}
    diagnostics = ['reversed'] if branch=='representation' else []
    scored = [*tests,*(['late'] if branch=='representation' else [])]
    controls = [d['primary'],*(x.removeprefix('overlap-') for x in r['control']),
                *[a for a in scored if a!=spec['primary']],*[v['arm'] for v in prior.values()]]
    if len(set(controls))!=len(controls) or spec['primary'] in controls:
        raise ValueError('Ambiguous operating comparison')
    estimate = r['comparisons'][r['reference']]['estimate']
    alternative = removal(d,'depth')
    fields = {f:{arm:fixed_board.counts(row['metrics'][key(arm,'overlap')]['whole'])
                 for arm in (d['primary'],alternative,removal(d,'examples'))} for f,row in r['fields'].items()}
    return dict(authority=identity,branch=branch,source_trial=d['proposal'],revision=d['revision'],
                registration=digest(reg),outcome=digest(r),report=digest(report),
                prior=prior,baseline=d['primary'],alternate=alternative,signals=signals,fields=fields,
                score=estimate['candidate'],archive=estimate['parent'],eligible=eligible,
                primary=spec['primary'],models=tests,arms=scored,controls=controls,diagnostics=diagnostics,
                fits=len(tests)*len(GROUPS))


def validate(v):
    if any(not isinstance(x,str) or not x.strip() for x in v.values()):
        raise ValueError('The investigator must supply a complete interpretation')
    if v['action']=='compare' and (v['fit']!='exact' or v['data']!='available'):
        raise ValueError('Only an executable, matched comparison can be commissioned')


def authority(root,branch):
    folder = root/branch
    screen_file = read(folder/'screening.json')
    q = screen(root,branch)
    item = read(folder/'assignment.json')
    if (screen_file['question']!=q or not q['eligible'] or item['screening']!=digest(screen_file)
            or item['response_digest']!=digest(item['review'])):
        raise ValueError('Changed admission evidence')
    validate(item['review'])
    return q,item


def design(root,branch):
    plan,p,identity = rules(root)
    q,item = authority(root,branch)
    if item['review']['action']!='compare':
        raise ValueError('No signed admission for this comparison')
    parent = read(PUBLIC/plan['seeds'][0]/'registration.json')['design']
    spec = p['experiments'][branch]
    guard = {k:spec[k] for k in ('targets','rescue','protect') if k in spec}
    if branch=='sampling':
        guard.update(regions=q['signals']['examples']['regional_losses'],required=p['recurrence'])
    return dict(operator=KIND,proposal=spec['trial'],area=spec['area'],title=spec['title'],cycle=root.name,guard=guard,
                source_trial=plan['seeds'][0],parent=parent['parent'],study=parent['study'],search='all',
                factor=parent['factor'],sites=parent['sites'],seed_offset=parent['seed_offset'],
                recipe=parent['recipe'],revision=parent['revision'],grids=p['grids'],
                authority=identity,commission=digest(item),limits=dict(plan['comparison'],max_fits=q['fits']),
                **{k:q[k] for k in ('branch','baseline','alternate','primary','models','arms','controls',
                                     'diagnostics','prior','fits')})
