"""Audit fixed-study evidence and authorize one training-only rate match for a recurrent loss."""
from statistics import mean

from .data import GROUPS, MARKED
from .fixed_board import paired
from .trial_control import PUBLIC, digest, read, slug, source


def rules(folder):
    spec = read(folder/'continuations.json')
    if (spec['version']!=1 or spec['sources']!=['five-region'] or spec['min_regions']<2
            or spec['objectives']!=['precision','recall'] or spec['limits']['max_fits']!=0
            or spec['searches_per_question']!=2 or spec['max_comparisons']<1):
        raise ValueError('Unsupported fixed follow-up protocol')
    return spec,digest(dict(policy=spec,protocol=source(folder/'continuations.md')))


def origin(folder,name):
    name = slug(name)
    p = read(PUBLIC/name/'registration.json')
    outcome = read(PUBLIC/name/'results.json')
    d,r = p['design'],outcome['results']
    report = read(folder/'reports'/(slug(d['source_trial'])+'.json'))
    if (d['proposal']!=name or d['cycle']!=folder.name or d['search']!='all' or d['operator']!='five-region'
            or d!=read(PUBLIC/name/'design.json') or p['protocol']!=source(PUBLIC/name/'protocol.md')
            or digest(p)!=outcome['registration'] or digest(r)!=outcome['result_digest']
            or report['trial']!=name or report['outcome']!=digest(r) or report['assignment']!=d['assignment']
            or r['reference']!='overlap-archive' or r['candidate']!='overlap-'+d['primary']
            or r['control']!='overlap-'+d['control'] or report['method_supported']!=r['prediction_met']):
        raise ValueError('Unmatched fixed study or investigator release')
    return p,outcome,report


def screen(folder,name):
    spec,_ = rules(folder)
    p,outcome,report = origin(folder,name)
    r = outcome['results']
    primary = r['candidate']
    changes,recurring,gains = {},{},{}
    for k in (r['reference'],'overlap-linear',r['control']):
        c = r['comparisons'][k]
        actual = paired(r['fields'],primary,k)
        if actual!=c['estimate']:
            raise ValueError('Non-reproducible fixed study comparison')
        gains[k] = actual['delta']['dice']
        by_region = {}
        for g in GROUPS:
            metrics = c['regions'][g]
            omissions = [s['extra'][primary]-s['extra'][k] for f,s in r['fields'].items() if MARKED[f]['group']==g]
            by_region[g] = dict(**{m:metrics[m] for m in ('dice','precision','recall','R','F','P','Q10')},
                                omission_nm=mean(omissions))
        for m in next(iter(by_region.values())):
            direction = 1 if m=='omission_nm' else -1
            worse = {g:row[m] for g,row in by_region.items() if row[m] is not None and row[m]*direction>0}
            if len(worse)>=spec['min_regions']:
                recurring[k+'/'+m] = worse
        changes[k] = dict(delta=actual['delta'],relative=actual['relative'],wins=actual['wins'])
    supported = min(gains.values())>0
    if supported!=r['prediction_met']:
        raise ValueError('Incorrect fixed support decision')
    reason = ('One or more matched Dice comparisons failed.' if not supported else
              'No loss recurred in two regions against a common comparator.' if not recurring else
              'The gain survived every control and a regional trade-off recurred.')
    return dict(source=name,area=p['design']['area'],registration=digest(p),outcome=digest(r),report=digest(report),
                candidate=primary,control=r['control'],changes=changes,recurring=recurring,
                eligible=supported and bool(recurring),reason=reason)


def design(folder,review):
    spec,identity = rules(folder)
    s = review['screening']
    name = s['source']
    decision = review['findings']
    if (s!=screen(folder,name) or not s['eligible'] or review['policy']!=identity or
            decision['action']!='measure' or decision['match'] not in spec['objectives']
            or digest(decision)!=review['response_digest'] or decision['evidence'] not in s['recurring']):
        raise ValueError('Unfunded fixed follow-up')
    d = read(PUBLIC/name/'design.json')
    return dict(proposal=slug('match-'+name),area=s['area'],cycle=folder.name,operator='match-rate',
                study=d['study'],source_trial=name,search='all',seed_offset=d['seed_offset'],
                arms=d['arms'],primary=d['primary'],control=d['control'],parent=d['parent'],match=decision['match'],
                review=digest(review),policy=identity,limits=spec['limits'])
