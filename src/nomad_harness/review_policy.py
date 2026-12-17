"""Decide which stage of a review list can account for a paired loss."""
from collections import Counter
from statistics import mean


STAGES = ('search','tracing','suppression','budget','assignment')


def first_stage(records,budget='Q10'):
    """Retain count changes per target. A hit displaced by a competing assignment is distinct."""
    lost,gained = Counter(),Counter()
    targets = 0
    for item in records:
        row = item[budget]
        targets += row['targets']
        if set(row['lost'])&set(row['gained']) or len(row['lost'])+len(row['gained'])>row['targets']:
            raise ValueError('Invalid target changes')
        lost.update(row['lost'].values())
        gained.update(row['gained'].values())
    if (set(lost)|set(gained))-set(STAGES):
        raise ValueError('Unknown loss stage')
    counts = {stage:{'lost':lost[stage],'gained':gained[stage]} for stage in STAGES}
    earliest = next((s for s in STAGES if lost[s]>gained[s]),None)
    return dict(first=earliest,counts=counts,targets=targets)


def review_action(stage):
    if stage=='tracing':
        return 'T'
    if stage in ('suppression','budget','assignment'):
        return 'V'
    if stage=='search':
        return 'search'
    if stage is not None:
        raise ValueError('Unrecognized review stage')
    return None


def delta(rows,measure):
    pairs = [(x['after'][measure]['value'],x['before'][measure]['value']) for x in rows]
    return None if not pairs or any(None in v for v in pairs) else mean(a-b for a,b in pairs)


def diagnose(rows,geometry):
    """A single observation opens a frozen probe. New training requires recurring evidence."""
    q = {key:delta(rows,key) for key in ('Q5','Q10','Q20')}
    stages = first_stage([r['changes'] for r in rows])
    gain = any(geometry[k] is not None and geometry[k]>0 for k in ('R','F'))
    error = geometry['Err']
    placement = gain and error is not None and error>0
    retrieval = gain and q['Q10'] is not None and q['Q10']<0
    plateau = (geometry['F'] is not None and geometry['F']>0 and q['Q10'] is not None
               and q['Q10']<=0)
    actions = []
    if placement:
        actions.append('M')
    review = review_action(stages['first'])
    if (retrieval or plateau) and review:
        actions.append(review)
    return dict(reach_gain=gain,placement_loss=placement,error_available=error is not None,
                retrieval_loss=retrieval,faint_gain_without_retrieval=plateau,
                changes=q,stages=stages,actions=actions)
