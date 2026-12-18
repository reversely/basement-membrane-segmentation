"""Test centerline specificity only after a scored, independently reviewed positive training result."""
from . import fixed_board, implementation_design, loss_cycle
from .data import GROUPS, MARKED
from .implementation_records import omission_summary
from .trial_control import PUBLIC, digest, read, slug, source


def rules(root):
    p = read(root/'specificity.json')
    if (p['scope']!='fixed-exploratory' or p['version']!=1 or p['source']!='skeleton-recall'
            or p['admit']!='positive-all-controls-and-supported-objective' or p['intervention']!='uniform-painted'
            or p['arms']!=['foreground'] or p['primary']!='foreground' or p['reference']!='archive'
            or p['control']!='centerline' or p['required']!=['archive','linear','unchanged','centerline']
            or p['grids']!=['original','overlap'] or p['max_fits']!=len(GROUPS)
            or p['sample']!=dict(population='training-painted',replacement=False,count='one-per-thinned-site',
                                 order='row-major',generator='PCG64',seed='field-plus-training-offset')):
        raise ValueError('Unsupported anatomical specificity contract')
    return p,digest(dict(policy=p,protocol=source(root/'specificity.md')))


def question(root,parent):
    spec,identity = rules(root)
    folder = root/'implementations'/slug(parent)
    assignment,report,job = (read(folder/(k+'.json')) for k in ('assignment','report','job'))
    expected = implementation_design.design(root,assignment,read(folder/'validation.json'))
    if expected!=read(PUBLIC/job['name']/'design.json'):
        raise ValueError('Inactive source objective')
    if (folder/'transport.json').is_file():
        from .loss_transport import design
        new = read(folder/'transport.json')
        if new['prior']!=job:
            raise ValueError('Unbound objective recovery')
        job = new
        expected = design(expected,read(PUBLIC/job['name']/'transport.json'))
    name = slug(job['name'])
    path = PUBLIC/name
    reg,released = read(path/'registration.json'),read(path/'results.json')
    d,v = reg['design'],released['results']
    if (d!=expected or d!=read(path/'design.json') or d['proposal']!=name or digest(reg)!=job['registration']
            or d['cycle']!=root.name or d['source_trial']!=parent or reg['protocol']!=source(path/'protocol.md')
            or released['registration']!=digest(reg) or released['result_digest']!=digest(v)
            or report['registration']!=digest(reg) or report['outcome']!=digest(v)
            or report['packet']!=digest(loss_cycle.packet(assignment,reg,v))
            or report['response_digest']!=digest(report['review']) or set(v['fields'])!=set(MARKED)):
        raise ValueError('Objective decision does not reproduce')
    changes = {}
    for k in reg['controls']:
        e = fixed_board.paired(v['fields'],v['candidate'],k)
        if e!=v['comparisons'][k]['estimate']:
            raise ValueError('Changed signed comparison')
        changes[k] = e['delta']['dice']
    control = v['control']
    effect = v['comparisons'][control]
    lengths = omission_summary(v,control)
    flags = dict(dice=min(changes.values())>0,mechanism=report['review']['mechanism']=='supported',
                 shorter=lengths['region_mean']<0,reach=effect['metrics']['F']>=0,preference=effect['metrics']['P']>=0)
    if flags['dice']!=v['prediction_met']:
        raise ValueError('Unsupported objective advancement')
    allowed = d['objective']==spec['source'] and d['factor']=='head'
    missing = [k for k,v in flags.items() if not v]
    reason = ('Failed original checks · '+', '.join(missing)+'.' if missing else
              'No supported site-selection intervention for this objective.' if not allowed else
              'Every Dice and structural condition passed. Test whether the choice of training sites mattered.')
    return dict(implementation=parent,source=name,registration=digest(reg),outcome=digest(v),review=digest(report),
                policy=identity,revision=d['revision'],area=d['area'],flags=flags,eligible=allowed and not missing,
                reason=reason,prior=report['review'],metrics=effect['metrics'],changes=changes,omissions=lengths,
                controls=spec['required'],sample=spec['sample'],original_sources=assignment['decision']['citations'])


def validate(v,entries):
    rows = v['screening']
    included = {r['id'] for r in rows if r['status']=='included'}
    if (len(rows)!=len(entries) or set(entries)!={r['id'] for r in rows}
            or any(not x['reason'].strip() for x in rows) or any(not entries[k]['abstract'] for k in included)
            or set(v['sources'])-included or len(set(v['sources']))!=len(v['sources'])
            or any(not x.strip() for x in v.values() if isinstance(x,str))):
        raise ValueError('Incomplete area screening')
    if v['action']=='compare' and (v['data']!='available' or v['fit']!='exact'):
        raise ValueError('Different intervention or unavailable data')


def authority(root,parent):
    folder = root/'specificity'/slug(parent)
    q = question(root,parent)
    s,item,review = (read(folder/(k+'.json')) for k in ('screening','proposal','review'))
    v = review['review']
    if (s['question']!=q or not q['eligible'] or item['screening']!=digest(s)
            or digest(item['hypotheses'])!=item['response_digest'] or review['proposal']!=digest(item)
            or digest(v)!=review['response_digest']):
        raise ValueError('Unbound control proposal')
    records = [read(folder/(slug(x['id'])+'.json')) for x in read(folder/'queries.json')]
    if (len(records)!=2 or review['searches']!=[digest(r) for r in records]
            or any(x['server']!='valency' or x['plan']!=digest(item) for x in records)
            or [x['query']['arguments']['query'] for x in records]!=item['hypotheses']['queries']):
        raise ValueError('Unbound literature search')
    rows = {p['id']:p for x in records for p in x['papers']}
    included = {x['id'] for x in v['screening'] if x['status']=='included'}
    if ({p['id'] for p in v['screening']}!=set(rows) or len(v['screening'])!=len(rows)
            or set(v['sources'])-included or v['action']=='compare' and (v['data']!='available' or v['fit']!='exact')):
        raise ValueError('Unsupported source or investigator approval')
    return q,review


def design(root,parent):
    spec,identity = rules(root)
    q,review = authority(root,parent)
    if review['review']['action']!='compare':
        raise ValueError('No decision to compare')
    prev = read(PUBLIC/q['source']/'design.json')
    return dict(operator='site-control',proposal=slug('foreground-'+parent),source_trial=q['source'],
                implementation=parent,cycle=root.name,area=q['area'],study=prev['study'],search='all',
                parent=prev['parent'],factor=prev['factor'],seed_offset=prev['seed_offset'],revision=q['revision'],
                recipe=prev['recipe'],policy=identity,assignment=digest(review),sample=spec['sample'],
                arms=spec['arms'],primary=spec['primary'],control=spec['control'],grids=spec['grids'],
                required=spec['required'],limits=dict(spec['limits'],max_fits=spec['max_fits']))
