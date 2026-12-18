"""Lock the development-only decision before accessing the common fixed comparisons."""
from . import matrix_design, matrix_policy
from .data import GROUPS
from .fixed_board import counts
from .trial_control import PUBLIC, digest, read, slug, source


def policy(folder):
    spec = read(folder/'transfer.json')
    if (spec['version']!=1 or spec['source']!='matrix' or spec['admit']!='all-accepted'
            or spec['primary']!='largest-minimum-gain' or spec['evaluation']!='overlap'
            or spec['controls']!=['archive','linear','all-singles','immediate-subsets']
            or any(type(k)!=int or k<1 for k in [spec['max_fits'],spec['max_turns'],*spec['limits'].values()])):
        raise ValueError('Unsupported combination transfer rule')
    return spec,digest(dict(policy=spec,protocol=source(folder/'transfer.md')))


def allocation(cells,admitted):
    """Close over all subsets. This is a union, so shared controls cost one fit per fold."""
    factors = sorted(name for name,p in cells.items() if len(p)==1)
    models,controls = set(),{}
    for name in admitted:
        parts = cells[name]
        if len(parts)<2 or matrix_design.cell(parts)!=name:
            raise ValueError('Only combinations can transfer')
        for subset in matrix_design.subsets(parts):
            k = matrix_design.cell(subset)
            if list(subset)!=cells[k]:
                raise ValueError('Missing matched lower-order comparison')
            if len(subset)>1:
                models.add(k)
        removals = {matrix_design.cell(set(parts)-{p}) for p in parts}
        controls[name] = ['archive','linear',*sorted(set(factors)|removals)]
    return dict(arms=sorted(models),controls=controls,fits=len(GROUPS)*len(models))


def screen(name):
    root = PUBLIC/slug(name)
    plan = read(root/'registration.json')
    release = read(root/'results.json')
    group = plan['matrix']
    r = release['results']
    if (plan['design']['proposal']!=name or release['registration']!=digest(plan)
            or digest(r)!=release['result_digest'] or plan['design']!=read(root/'design.json')):
        raise ValueError('Unbound development matrix')
    cohorts = sorted(set(GROUPS)-{group['search']})
    fields = {}
    for f,row in r['fields'].items():
        if (set(row['metrics'])!=set(group['cells']) or
                len({s['whole']['painted'] for s in row['metrics'].values()})!=1):
            raise ValueError('Different matrix cells or labels')
        fields[f] = dict(scores={k:dict(whole=counts(s['whole'])) for k,s in row['metrics'].items()})
    best = group['best_single']
    effects,terms,conditional = matrix_design.contrasts(group['cells'],fields,cohorts,best)
    if effects!=r['effects'] or terms!=r['interactions'] or conditional!=r['conditional']:
        raise ValueError('Factorial contrasts disagree with native counts')
    accepted = matrix_policy.verify_release(name,r)
    items = {}
    for k in accepted:
        row = effects[k]
        gains = dict(strongest=row['best']['delta']['dice'],
                     **{f:x['delta']['dice'] for f,x in row['additions'].items()})
        items[k] = dict(gains=gains,minimum=min(gains.values()),score=row['best']['candidate'],
                        regions={g:v['delta']['dice'] for g,v in row['best']['regions'].items()})
    order = sorted(accepted,key=lambda k:(-items[k]['minimum'],k))
    return dict(trial=name,registration=digest(plan),outcome=release['result_digest'],single=best,
                admitted=order,eligible=items,primary=order[0] if order else None,
                singles={k:'five-'+v['trial'] for k,v in group['factors'].items()},
                **allocation(group['cells'],order))


def source_inputs(screening):
    """Each source must represent the same archived experiment, refit and five validation sets."""
    sources,matched = {},None
    for factor,name in sorted(screening['singles'].items()):
        root = PUBLIC/slug(name)
        p = read(root/'registration.json')
        release = read(root/'results.json')
        d,r = p['design'],release['results']
        if (digest(p)!=release['registration'] or release['result_digest']!=digest(r) or
                d!=read(root/'design.json') or p['protocol']!=source(root/'protocol.md')
                or d['operator']!='five-region' or d['factor']!=factor or d['search']!='all'
                or d['proposal']!=name or r['candidate']!='overlap-'+d['primary']
                or d['seed_offset']!=0 or d['parent']!='W+E' or set(p['inputs'])!=set(GROUPS)):
            raise ValueError('Incompatible five-region source '+name)
        common = dict(inputs=p['inputs'],reference=p['reference'],encoder=p['encoder'],
                      study=d['study'],grid_study=d['grid_study'],training=d['training'],
                      refit={g:fits['linear'] for g,fits in r['fits'].items()},
                      baselines={f:{k:(s['metrics'][k]['whole'],s['thresholds'][k]) for k in
                                 ('original-archive','overlap-archive','original-linear','overlap-linear')}
                                 for f,s in r['fields'].items()})
        if matched is not None and matched!=common:
            raise ValueError('Different fixed inputs, archive masks or refits')
        matched = common
        sources[factor] = dict(trial=name,arm=d['primary'],registration=digest(p),outcome=release['result_digest'])
    return sources


def design(folder,assignment):
    spec,identity = policy(folder)
    s = assignment['screening']
    name = s['trial']
    if (not s['admitted'] or s!=screen(name) or assignment['policy']!=identity
            or s['fits']>spec['max_fits'] or digest(assignment['review'])!=assignment['response_digest']):
        raise ValueError('Unbound or unsupported transfer')
    sources = source_inputs(s)
    fixed = read(folder/'five-region.json')
    return dict(proposal=slug('five-'+name),operator='five-combinations',cycle=folder.name,area='harness',
                search='all',study=fixed['benchmark'],training=fixed['original'],grid_study=fixed['feature_source'],
                parent=fixed['reference'],seed_offset=0,source_trial=name,assignment=digest(assignment),
                policy=identity,sources=sources,admitted=s['admitted'],primary=s['primary'],controls=s['controls'],
                arms=s['arms'],limits=dict(spec['limits'],max_fits=s['fits']))
