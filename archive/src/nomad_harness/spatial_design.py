"""Common-score eligibility derived exclusively from both registered development draws."""
from . import fixed_board, refinement_cycle, refinement_design
from .data import GROUPS
from .trial_control import PUBLIC, digest, read, slug, source


def rules(root):
    p = read(root/'spatial-transfer.json')
    if (p['version']!=1 or p['scope']!='fixed-exploratory'
            or p['admit']!='all-required-dice-comparisons-on-both-draws'
            or p['grids']!=['original','overlap'] or p['primary_grid']!='overlap'
            or p['reference']!='archive' or p['refit']!='linear' or p['max_fits']<0):
        raise ValueError('Unknown spatial transfer rule')
    return p,digest(dict(policy=p,protocol=source(root/'spatial-transfer.md')))


def screen(root,parent):
    _,identity = rules(root)
    folder = root/'refinements'/slug(parent)
    q = refinement_design.screen(root,parent)
    assignment,jobs,decision = (read(folder/(f+'.json')) for f in ('assignment','jobs','decision'))
    releases = refinement_cycle.released(jobs)
    if (not releases or assignment['question']!=q or digest(assignment)!=jobs['assignment']
            or digest(jobs)!=decision['jobs'] or len(releases)!=len(q['draws']) or
            decision['outcomes']!={k:v['result_digest'] for k,v in releases.items()}):
        raise ValueError('Incomplete development evidence for a common assignment')
    outcomes = {}
    for draw,name in zip(q['draws'],jobs['order'],strict=True):
        reg = read(PUBLIC/name/'registration.json')
        if (reg['design']!=refinement_design.design(root,assignment,draw['trial'])
                or reg['parent']!=draw['registration'] or reg['outcome']!=draw['outcome']):
            raise ValueError('Unexpected source draw')
        r = releases[name]['results']
        deltas = {}
        for other in q['recipe']['required']:
            e = fixed_board.paired(r['fields'],q['recipe']['primary'],other,reg['inputs'])
            if e!=r['comparisons'][other]['estimate']:
                raise ValueError('Invalid field or region counts')
            deltas[other] = e['delta']['dice']
        outcomes[name] = dict(deltas=deltas,eligible=min(deltas.values())>0,result=releases[name]['result_digest'])
    admit = all(x['eligible'] for x in outcomes.values())
    if admit!=decision['eligible']:
        raise ValueError('Incorrect advancement from paired results')
    return dict(policy=identity,prior=parent,base=q['base'],decision=digest(decision),draws=outcomes,
                eligible=admit,area=q['area'],operator=q['recipe']['operator'],
                fits=len(GROUPS)*q['recipe']['new_fits_per_fold'] if admit else 0)


def design(root,screening):
    q = refinement_design.screen(root,screening['prior'])
    p,identity = rules(root)
    if (not screening['eligible'] or identity!=screening['policy'] or screening!=screen(root,q['parent'])
            or screening['fits']>p['max_fits']):
        raise ValueError('Not eligible for a spatial comparison')
    fixed = slug('five-'+q['base'])
    reg = read(PUBLIC/fixed/'registration.json')
    parent = reg['design']
    result = read(PUBLIC/fixed/'results.json')
    if (parent['factor']!=q['family'] or parent['source_trial']!=q['base'] or parent['cycle']!=root.name
            or parent['search']!='all' or parent['seed_offset']!=q['draws'][0]['draw']
            or parent!=read(PUBLIC/fixed/'design.json') or reg['protocol']!=source(PUBLIC/fixed/'protocol.md')
            or digest(reg)!=result['registration'] or result['result_digest']!=digest(result['results'])):
        raise ValueError('Invalid common single-factor parent')
    recipe = q['recipe']
    controls = list(dict.fromkeys([p['reference'],p['refit'],*recipe['required']]))
    # In this experiment the fresh logistic W+E refit is also the final-block arm.
    if q['family']=='depth':
        controls.remove('final')
    return dict(operator='refinement-transfer',proposal=slug('five-'+recipe['operator']+'-'+q['base']),
                cycle=root.name,source_trial=fixed,reviewed=q['parent'],area=q['area'],search='all',
                study=parent['study'],parent=parent['parent'],seed_offset=parent['seed_offset'],
                authority=digest(screening),single=digest(reg),published=result['result_digest'],
                recipe=recipe,arms=recipe['arms'],primary=recipe['primary'],control=recipe['control'],
                controls=controls,region=q['region'],fields=q['fields'],grids=p['grids'],
                limits=dict(p['limits'],max_fits=screening['fits']))
