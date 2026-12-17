"""Evidence-bounded authorization for screened fixed-study source changes."""
from . import continuation_cycle, continuation_design
from .data import GROUPS
from .trial_control import PUBLIC, digest, read, slug, source


def rules(folder):
    policy = read(folder/'implementation.json')
    if (policy['version']!=1 or policy['scope']!='fixed-exploratory'
            or policy['admit']!='reviewed-retained-with-recurring-loss'
            or policy['arms']!=['unchanged','penalty'] or policy['max_fits']<1
            or set(policy['families'])!={'skeleton-recall','weakest-quarter'}
            or any(v['weight']!=1 or v['control_weight']!=0 for v in policy['families'].values())):
        raise ValueError('Unsupported implementation contract')
    return policy,digest(dict(policy=policy,protocol=source(folder/'implementation.md')))


def question(root,parent):
    """Only an outcome-bound retained investigator proposal can receive an implementation."""
    policy,identity = rules(root)
    folder = root/'continuations'/slug(parent)
    review,report = (read(folder/(k+'.json')) for k in ('review','report'))
    d = continuation_design.design(root,review)
    name = d['proposal']
    registration = read(PUBLIC/name/'registration.json')
    release = read(PUBLIC/name/'results.json')
    v = review['findings']
    method = v['method']
    packet = dict(prior=v,measured=continuation_cycle.evidence(release['results']))
    if (digest(registration)!=report['registration'] or registration['design']!=d
            or registration['protocol']!=source(PUBLIC/name/'protocol.md')
            or report['outcome']!=digest(release['results']) or report['outcome']!=release['result_digest']
            or report['registration']!=release['registration'] or report['prior']!=digest(review)
            or report['response_digest']!=digest(report['review']) or report['packet']!=digest(packet)):
        raise ValueError('Changed post-diagnostic implementation decision')
    p = read(PUBLIC/parent/'design.json')
    selected = {k['id'] for k in v['screening'] if k['status']=='included'}
    if (set(method['sources'])-selected or method['action']=='propose' and not method['sources']):
        raise ValueError('Unscreened intervention')
    retained = report['review']['method']=='retain' and method['action']=='propose'
    available = {k:a for k,a in policy['families'].items() if a['parent']==p['factor']} if retained else {}
    return dict(parent=parent,area=d['area'],factor=p['factor'],source=name,policy=identity,
                review=digest(review),interpretation=digest(report),proposal=method,available=available,
                trigger=v['evidence'],recurring=review['screening']['recurring'][v['evidence']],
                interpretation_text=report['review'],eligible=bool(available),fits=len(GROUPS)*len(policy['arms']),
                reason=('Eligible for a scoped feasibility assessment.' if available else
                        'No supported parent and data contract for the retained proposal.' if retained else
                        'The interpreting investigator did not retain this proposal.'))


def validate_choice(question,selection):
    k = selection['operator']
    if k!='defer' and (k not in question['available'] or not question['eligible']):
        raise ValueError('Operator outside the retained proposal')
    if (set(selection['citations'])!=set(question['proposal']['sources']) or
            len(selection['citations'])!=len(set(selection['citations'])) or
            any(not selection[x].strip() for x in ('reason','risk','prediction','control','reject_if'))):
        raise ValueError('Missing source or decision in implementation review')
    if k!='defer' and (selection['data']!='available' or selection['equivalence']!='exact'):
        raise ValueError('An implementation needs a matching objective and available inputs')


def design(folder,assignment,validation):
    q = assignment['question']
    policy,identity = rules(folder)
    parent = slug(q['parent'])
    if (identity!=q['policy'] or q!=question(folder,parent)
            or digest(assignment['decision'])!=assignment['response_digest']):
        raise ValueError('Changed authorization')
    v = assignment['decision']
    validate_choice(q,v)
    family = v['operator']
    if (family not in q['available'] or not validation['passed']
            or validation['assignment']!=digest(assignment) or validation['operator']!=family):
        raise ValueError('Implementation lacks independent validation')
    source_trial = read(PUBLIC/parent/'design.json')
    return dict(operator='fixed-loss',proposal=slug('loss-'+parent),cycle=folder.name,area=q['area'],
                source_trial=parent,diagnostic=q['source'],study=source_trial['study'],search='all',
                seed_offset=source_trial['seed_offset'],parent=source_trial['parent'],factor=source_trial['factor'],
                policy=identity,assignment=digest(assignment),validation=digest(validation),
                revision=validation['revision'],objective=family,recipe=policy['families'][family],
                arms=policy['arms'],primary='penalty',control='unchanged',
                limits=dict(policy['limits'],max_fits=q['fits']))
