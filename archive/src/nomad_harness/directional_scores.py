"""Pair every localization result before applying the prespecified two-draw decision."""
from statistics import mean

from .comparisons import compare
from .data import GROUPS, MARKED


METRICS = ('Err','dice','precision','recall','reach','displacement_nm')


def delta(a, b):
    return b-a if a is not None and b is not None else None


def complete_average(values):
    return mean(values) if values and None not in values else None


def contrast(before, after, groups):
    estimate = compare(before,after,groups)
    changes = {f:{k:delta(a[k],after[f][k]) for k in METRICS} for f,a in before.items()}
    field_means = {k:complete_average([v[k] for v in changes.values()]) for k in METRICS}
    regions = {g:{k:complete_average([v[k] for f,v in changes.items() if MARKED[f]['group']==g])
                  for k in METRICS} for g in sorted(groups)}
    errors = [complete_average([v['Err'] for v in arm.values()]) for arm in (before,after)]
    relative = (field_means['Err']/errors[0] if errors[0] and field_means['Err'] is not None else None)
    return dict(estimate=estimate, changes=changes, mean=field_means, region_changes=regions,
                error=dict(before=errors[0],after=errors[1],delta=field_means['Err'],relative=relative))


def summarize(d, fields):
    groups = sorted(set(GROUPS)-{d['search']})
    names = [r['trial'] for r in d['draws']]
    expected = {f for f,v in MARKED.items() if v['group'] in groups}
    primary, anchor = d['primary'], d['reference']
    required = [k for k in d['arms'] if k != primary]
    if (set(fields) != expected or len(names)!=2 or len(set(names))!=2 or not set(d['guard']) <= expected
            or any(set(f)!=set(names) for f in fields.values())):
        raise ValueError('Missing held drawing or training draw')
    results = {}
    for name in names:
        rows = {f:v[name] for f,v in sorted(fields.items())}
        missing = {}
        for f,row in rows.items():
            if (any(set(row[k]) != set(d['arms']) for k in ('matched','deployed'))
                    or set(row['shared']) != set(required)
                    or len({v['reference'] for v in row['matched'].values()}) != 1):
                raise ValueError('Incomplete controls or mixed profile denominators')
            for k,v in row['matched'].items():
                if v['target'] != d['policy']['target']:
                    raise ValueError('Unregistered recall')
                if not v['available']:
                    missing.setdefault(f,{})[k] = v['reason']
        comparisons = {}
        for condition in ('deployed','matched'):
            if condition=='matched' and missing:
                continue
            scores = {k:{f:(v[condition][k]['metrics'] if condition=='matched' else v[condition][k])
                         for f,v in rows.items()} for k in d['arms']}
            comparisons[condition] = {k:contrast(scores[k],scores[primary],groups) for k in required}
        gates = None
        if not missing:
            matched = comparisons['matched']
            costs = {f:matched[anchor]['changes'][f]['Err'] for f in d['guard']}
            gates = dict(profile={k:v['error']['delta'] < 0 for k,v in matched.items()},
                         dice=matched[anchor]['estimate']['delta']['dice'] >= 0,
                         guard={f:value <= 0 for f,value in costs.items()})
        results[name] = dict(missing=missing, tests=gates, **comparisons)
    available = all(r['tests'] is not None for r in results.values())
    supported = all(v['tests']['dice'] and all(v['tests']['profile'].values())
                    for v in results.values()) if available else None
    consistent = all(all(v['tests']['guard'].values()) for v in results.values()) if available else None
    return dict(draws=results, available=available, prediction_met=supported, consistent=consistent,
                eligible=bool(supported and consistent))
