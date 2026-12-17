"""Cross supported classifier families only when the two signed studies share every original fold."""
from . import fixed_board, specificity_cycle, specificity_design, transfer_cycle, transfer_design
from .data import GROUPS, MARKED
from .matrix_design import cell, subsets
from .trial_control import PUBLIC, digest, read, slug, source


def rules(root):
    p = read(root/'objective-matrix.json')
    if (p['version']!=1 or p['scope']!='fixed-exploratory' or p['common']!='head'
            or p['admit']!='strictly-positive-against-all-matched-controls'
            or p['factors']!=['course','depth','examples'] or p['sites']!=['centerline','foreground']
            or p['grids']!=['original','overlap'] or p['primary_grid']!='overlap'
            or p['selection']!='highest-supported-unchanged-parent'
            or p['max_fits']!=len(p['sites'])*len(GROUPS)*(2**len(p['factors'])-1)):
        raise ValueError('Unsupported objective interaction protocol')
    return p,digest(dict(spec=p,protocol=source(root/'objective-matrix.md')))


def released(name):
    directory = PUBLIC/slug(name)
    reg,r = (read(directory/(k+'.json')) for k in ('registration','results'))
    d = reg['design']
    if (d!=read(directory/'design.json') or d['proposal']!=name or d['search']!='all'
            or reg['protocol']!=source(directory/'protocol.md') or digest(reg)!=r['registration']
            or digest(r['results'])!=r['result_digest'] or set(r['results']['fields'])!=set(MARKED)):
        raise ValueError('Invalid signed comparison '+name)
    return reg,r['results']


def verify(reg,v,report,packet):
    if (report['registration']!=digest(reg) or report['outcome']!=digest(v)
            or report['response_digest']!=digest(report['review']) or report['packet']!=digest(packet)):
        raise ValueError('Changed investigator conclusion')


def contrasts(v,candidate,controls,reported):
    out = {}
    for k in controls:
        e = fixed_board.paired(v['fields'],candidate,k)
        if e!=reported['comparisons'][k]['estimate']:
            raise ValueError('Training or combination effect differs from published field counts')
        out[k] = e['delta']['dice']
    if (min(out.values())>0)!=reported['prediction_met']:
        raise ValueError('Changed advancement rule')
    return out


def crossed(sites,base):
    return sites if base=='head' else sites+'-'+base


def allocate(spec,cases,sites):
    """Use the set union, including control-only cells. Weighting and encoder factors commute."""
    if sites not in spec['sites']:
        raise ValueError('Unapproved support')
    common = spec['common']
    admitted = {}
    arms = set()
    for key,case in cases.items():
        if not key.startswith(spec['primary_grid']+'-'):
            raise ValueError('Expected overlap scores')
        a = key.removeprefix('overlap-')
        factors = set(a.split('-'))
        extra = factors-{common}
        if not case['supported'] or not extra or common not in factors:
            continue
        if not extra<=set(spec['factors']) or cell(factors)!=a or min(case['gains'].values())<=0:
            raise ValueError('Unsupported modifier set or joint result')
        admitted[a] = case['scores']['dice']
        arms.update(cell([common,*s]) for s in subsets(extra) if s)
    if not admitted:
        return None
    winner = min(admitted,key=lambda k:(-admitted[k],k))
    parents = {crossed(sites,k):k for k in sorted(arms)}
    controls = {}
    for base in sorted(admitted):
        factors = set(base.split('-'))
        removals = [crossed(sites,cell(factors-{f})) for f in sorted(factors-{common})]
        controls[crossed(sites,base)] = list(dict.fromkeys(['archive','linear',common,sites,base,winner,*removals]))
    return dict(primary=crossed(sites,winner),champion=winner,parents=parents,admitted=list(controls),
                controls=controls,arms=list(parents),fits=len(parents)*len(GROUPS))


def screen(root,parent,sites):
    spec,identity = rules(root)
    base = root/'transfers'/slug(parent)
    item,report = (read(base/(k+'.json')) for k in ('assignment','report'))
    d = transfer_design.design(root,item)
    joint = d['proposal']
    reg,r = released(joint)
    scores = transfer_cycle.findings(item['screening'],r)
    verify(reg,r,report,scores)
    if (d!=reg['design'] or report['screening']!=item['screening'] or report['policy']!=d['policy']
            or d['sources']['head']['arm']!='tanh' or d['parent']!='W+E'):
        raise ValueError('Mismatched joint training study')
    accepted = set()
    for k in d['admitted']:
        a = 'overlap-'+k
        gains = contrasts(r,a,['overlap-'+t for t in d['controls'][k]],r['cases'][a])
        if min(gains.values())>0:
            accepted.add(a)
    if sorted(accepted)!=sorted(r['supported']):
        raise ValueError('Unsupported set of transferable modifiers')
    head = d['sources']['head']['trial']
    q = specificity_design.question(root,head)
    training = root/('implementations' if sites=='centerline' else 'specificity')/head
    report2 = read(training/'report.json')
    name = q['source']
    if sites=='foreground':
        from .site_measure import actual
        job,expected = actual(root,head)
        name = job['name']
    other,v = released(name)
    loss = other['design']
    if sites=='foreground':
        verify(other,v,report2,specificity_cycle.evidence(other,v))
        if expected!=loss or job['registration']!=digest(other):
            raise ValueError('Unbound foreground result')
    elif (sites!='centerline' or q['review']!=digest(report2) or loss['objective']!='skeleton-recall'):
        raise ValueError('Unbound centerline result')
    if (other['inputs']!=reg['inputs'] or any(loss[k]!=d[k] for k in ('study','parent','cycle','seed_offset'))
            or loss['revision']!=q['revision'] or loss['recipe']['activation']!='tanh'):
        raise ValueError('The objectives must use the same folds and base model')
    for f,row in r['fields'].items():
        ref = v['fields'][f]
        for grid in spec['grids']:
            for key,old in [('archive','archive'),('linear','linear'),('head','unchanged')]:
                a,b = grid+'-'+key,grid+'-'+old
                if (row['metrics'][a]!=ref['metrics'][b] or row['thresholds'][a]!=ref['thresholds'][b]
                        or row['extra'][a]!=ref['extra'][b]):
                    raise ValueError('Base predictions, threshold or omissions differ in '+f)
    changes = contrasts(v,v['candidate'],other['controls'],v)
    trained = min(changes.values())>0 and (sites!='centerline' or q['flags']['mechanism'])
    plan = allocate(spec,scores['cases'],sites) if trained else None
    if plan and (set(plan['parents'].values())-set(d['arms']) or plan['fits']>spec['max_fits']):
        raise ValueError('Crossing lacks a matched parent or exceeds the allocation')
    return dict(parent=parent,study=d['study'],base=joint,implementation=head,sites=sites,objective=name,
                authority=identity,registered=digest(reg),result=digest(r),report=digest(report),
                loss_registration=digest(other),loss_result=digest(v),loss_report=digest(report2),
                eligible=bool(plan),plan=plan,objective_changes=changes,objective_arm=v['candidate'],
                revision=loss['revision'],objective_verdict=report2['review'],interaction_verdict=report['review'],
                cases=scores['cases'],area=q['area'],reason=(
                    'The objective did not pass its original comparisons and review.' if not trained else
                    'No supported combination shared this head.' if not plan else
                    'The training objective and matched joint parents passed their independent requirements.'))


def study_name(parent,sites):
    return slug(sites+'-'+parent)


def decision(root,parent,sites):
    folder = root/'objective-matrix'/study_name(parent,sites)
    screen_file,proposal,review = (read(folder/(k+'.json')) for k in ('screening','proposal','review'))
    q = screen(root,parent,sites)
    if (not q['eligible'] or screen_file['question']!=q or proposal['screening']!=digest(screen_file)
            or proposal['response_digest']!=digest(proposal['hypotheses'])
            or review['proposal']!=digest(proposal) or review['response_digest']!=digest(review['review'])):
        raise ValueError('Unbound factorial extension')
    v = review['review']
    queries = read(folder/'queries.json')
    records = [read(folder/(slug(x['id'])+'.json')) for x in queries]
    papers = {p['id'] for row in records for p in row['papers']}
    if (len(queries)!=2 or [x['arguments']['query'] for x in queries]!=proposal['hypotheses']['queries']
            or any(x['server']!='valency' or x['query']!=request or x['plan']!=digest(proposal)
                   for x,request in zip(records,queries,strict=True))
            or review['searches']!=[digest(x) for x in records]
            or set(v['sources'])-{x['id'] for x in v['screening'] if x['status']=='included'}
            or {x['id'] for x in v['screening']}!=papers or len(v['screening'])!=len(papers)):
        raise ValueError('Inconsistent search records')
    return q,review


def design(root,parent,sites):
    p,identity = rules(root)
    q,review = decision(root,parent,sites)
    if (review['review']['action']!='compare' or review['review']['fit']!='exact'
            or review['review']['data']!='available'):
        raise ValueError('No investigator authorization')
    d = read(PUBLIC/q['base']/'design.json')
    prior = read(PUBLIC/q['objective']/'design.json')
    return dict(operator='objective-matrix',proposal=study_name(parent,sites),area=q['area'],parent=d['parent'],
                study=d['study'],search=d['search'],cycle=root.name,seed_offset=d['seed_offset'],sites=sites,
                source_trial=q['base'],objective=q['objective'],implementation=q['implementation'],origin=parent,
                authority=identity,commission=digest(review),factor='head',recipe=prior['recipe'],revision=q['revision'],
                grids=p['grids'],limits=dict(p['limits'],max_fits=q['plan']['fits']),**q['plan'])
