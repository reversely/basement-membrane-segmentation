"""Derive complete factorial contrasts from development-only observations."""
from .comparisons import compare
from .data import GROUPS


def brightness_design():
    """Both single changes, their combination, and a whole-image control on both parents."""
    parents = ('W', 'W+E')
    channels = ('B-local', 'B-global')
    comparisons = [parents]
    interactions = []
    for channel in channels:
        joint = channel + '+E'
        comparisons.extend([('W', channel), ('W+E', joint), (channel, joint), ('W', joint)])
        interactions.append(('W', channel, 'W+E', joint))
    comparisons.extend([('B-global', 'B-local'), ('B-global+E', 'B-local+E')])
    return dict(methods=sorted({m for pair in comparisons for m in pair}),
                comparisons=comparisons, interactions=interactions)


def summarize(arms, plan, groups=GROUPS):
    if set(arms) != set(plan['methods']):
        raise ValueError('Unfinished factorial design')
    effects = {}
    for parent, candidate in plan['comparisons']:
        effects[candidate + ' vs ' + parent] = compare(arms[parent], arms[candidate], groups)
    interactions = []
    for base, first, second, both in plan['interactions']:
        pairs = [compare(arms[before], arms[after], groups)
                 for before, after in ((base, both), (first, both), (second, both), (base, first))]
        interaction = pairs[2]['delta']['dice'] - pairs[3]['delta']['dice']
        interactions.append(dict(base=base, first=first, second=second, both=both,
                                 over_base=pairs[0], over_first=pairs[1], over_second=pairs[2],
                                 first_only=pairs[3], interaction=interaction,
                                 regions={g:pairs[2]['regions'][g]['delta']['dice'] -
                                          pairs[3]['regions'][g]['delta']['dice'] for g in sorted(groups)},
                                 improves_all=all(p['delta']['dice'] > 0 for p in pairs[:3])))
    return dict(effects=effects, interactions=interactions)


def existing_interactions(data):
    """Reconstruct complete interactions only within a single search and sampling draw."""
    plan = brightness_design()
    effects = {}
    for search, offset in sorted({(s, o) for s, _, o in data}):
        if not all((search, method, offset) in data for method in plan['methods']):
            continue
        arms = {method:data[search,method,offset] for method in plan['methods']}
        baseline = arms['W']['samples']
        groups = set(GROUPS)-{search}
        if set(baseline) != groups or any(arm['samples'] != baseline for arm in arms.values()):
            raise ValueError('Interaction uses different samples across arms')
        summary = summarize({m:a['fields'] for m,a in arms.items()},plan,groups)
        effects[search,offset] = dict(summary,coordinates=baseline)
    return effects
