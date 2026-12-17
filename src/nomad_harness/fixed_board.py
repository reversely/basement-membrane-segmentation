"""Rank registered fixed hypotheses using the archived W+E predictions and native pixel counts."""
from .comparisons import compare
from .data import GROUPS, MARKED


def counts(stats):
    p,q,k = (stats[m] for m in ('painted','predicted','intersection'))
    if not (p>0 and 0<=k<=min(p,q) and all(type(x) is int for x in (p,q,k))):
        raise ValueError('Impossible overlap counts')
    scores = dict(dice=2*k/(p+q),precision=k/q if q else None,recall=k/p)
    if any(stats[m]!=x for m,x in scores.items()):
        raise ValueError('Native counts and metrics disagree')
    return scores


def paired(fields,arm,ref,groups=GROUPS):
    def scores(key):
        return {f:counts(x['metrics'][key]['whole']) for f,x in fields.items()}
    return compare(scores(ref),scores(arm),groups)


def eligible(topic):
    d = topic['registration']['design']
    r = topic['outcome']['results']
    if d['operator']=='five-region':
        yield r['candidate'],r,('overlap-archive','overlap-linear',r['control'])
    elif d['operator']=='five-combinations':
        for name in d['admitted']:
            arm = 'overlap-'+name
            yield arm,r['cases'][arm],['overlap-'+k for k in d['controls'][name]]


def board(topics,archive):
    rows = []
    for topic in topics.values():
        if 'outcome' not in topic or 'registration' not in topic:
            continue
        d = topic['registration']['design']
        release = topic['outcome']
        for arm,r,controls in eligible(topic):
            if (d['search']!='all' or d['study']!=archive['run'] or d['parent']!='W+E'
                    or not arm.startswith('overlap-') or r['reference']!='overlap-archive' or arm!=r['candidate']):
                raise ValueError('A different scope cannot enter the fixed ranking')
            fields = release['results']['fields']
            scores = {}
            for f in MARKED:
                expected = archive['fields'][f]['changed']
                original = fields[f]['metrics'][r['reference']]['whole']
                if any(expected[k]!=original[k] for k in ('painted','predicted','intersection')):
                    raise ValueError('Different reference masks')
                if any(fields[f]['metrics'][k]['whole']['painted']!=expected['painted'] for k in (*controls,arm)):
                    raise ValueError('Unequal reference drawings')
            for k in controls:
                match = paired(fields,arm,k)
                if match!=r['comparisons'][k]['estimate']:
                    raise ValueError('A reported comparison differs from the field counts')
                scores[k] = match['delta']['dice']
            effect = r['comparisons'][r['reference']]
            estimate = effect['estimate']
            supported = min(scores.values())>0
            if (supported!=r['prediction_met'] or estimate['parent']!=archive['estimate']['candidate']
                    or r['mask_gain']!=(estimate['delta']['dice']>0)):
                raise ValueError('Inconsistent fixed comparison decision')
            rows.append(dict(trial=topic['id'],title=topic['title'],arm=arm,completed=release['completed'],
                             controls=scores,supported=supported,primary=arm==release['results']['candidate'],
                             reference=estimate['parent'],diagnostics=effect['metrics'],
                             **{k:v for k,v in estimate.items() if k!='parent'}))
    rows.sort(key=lambda x:(-x['candidate']['dice'],x['trial'],x['arm']))
    return dict(fixed_results=rows,best_fixed=next((r for r in rows if r['supported']),None))
