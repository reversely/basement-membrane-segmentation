"""Admit every compatible matched factor and enumerate the complete factorial design."""
from itertools import combinations
from statistics import mean

from .comparisons import compare
from .score_review import outcome
from .trial_control import digest


def subsets(items):
    factors = tuple(sorted(items))
    for count in range(len(factors)+1):
        yield from combinations(factors,count)


def cell(parts):
    return '-'.join(sorted(parts)) or 'parent'


def original_score(result,arm):
    return 'original' if arm=='parent' else 'original-'+arm


def assess(name,policy):
    plan,release = outcome(name)
    d,r = plan['design'],release['results']
    if (d['seed_offset']!=0 or d['operator'] not in policy['eligible_factors'] or
            [r['control'],r['candidate']]!=d['arms'] or d['parent']!='W+E'):
        return
    scope = {g:dict(coordinates=base['receipt']['coordinate_digest'],training=base['receipt']['train_fields'],
                    validation=sorted(base['receipt']['fields']),threshold=base['receipt']['threshold'],
                    model=base['receipt']['fitted_state_hash'],scores=base['archive']) for g,base in plan['inputs'].items()}
    arms = {k:(original_score(r,k) if d['operator']=='course' else k)
            for k in ('parent',r['control'],r['candidate'])}
    def metrics(arm):
        return {f:row['metrics'][arms[arm]]['whole'] for f,row in r['fields'].items()}
    contrasts = {role:compare(metrics(other),metrics(r['candidate']),scope)
                 for role,other in [('parent','parent'),('control',r['control'])]}
    joint = [g for g in scope if all(row['regions'][g]['delta']['dice']>0 for row in contrasts.values())]
    gains = {k:row['delta']['dice'] for k,row in contrasts.items()}
    group = dict(study=d['study'],search=d['search'],parent=d['parent'],draw=d['seed_offset'],
                 encoder=plan['encoder'],inputs=scope)
    return dict(trial=name,factor=d['operator'],arm=r['candidate'],control=r['control'],
                registration=release['registration'],result=release['result_digest'],group=digest(group),
                gains=gains,within=joint,comparisons=contrasts,
                eligible=min(gains.values())>0 and len(joint)>=policy['minimum_regions'])


def groups(plan,policy):
    if (policy['grid']!='original' or policy['order']!='all-subsets' or policy['endpoint']!='dice'
            or set(policy['required_contrasts'])!={'parent','control'} or policy['minimum_regions']<2):
        raise ValueError('Unsupported factorial rule')
    channels = {}
    for name in plan['seeds']:
        from .trial_control import PUBLIC,read
        d = read(PUBLIC/name/'design.json')
        if d['operator'] not in policy['eligible_factors']:
            continue
        group = d['study'],d['search'],d['seed_offset']
        channels.setdefault(group,[]).append(name)
    available = {}
    for (study,search,offset),members in channels.items():
        if len(members)<2 or not all((PUBLIC/k/'results.json').is_file() for k in members):
            continue
        evidence = [assess(name,policy) for name in members]
        if len({r['group'] for r in evidence})!=1:
            raise ValueError('Cannot combine changes with mismatched samples, features or references')
        active = {r['factor']:r for r in evidence if r['eligible']}
        if len(active)!=sum(r['eligible'] for r in evidence):
            raise ValueError('A factor needs one unambiguous treatment')
        if len(active)<2:
            continue
        group_id = 'joint-'+search.lower()+'-'+str(offset)
        cells = {cell(part):list(part) for part in subsets(active)}
        fits = sum(len(part)>1 for part in cells.values())*len(evidence[0]['comparisons']['parent']['regions'])
        best = min(active,key=lambda factor:(-active[factor]['gains']['parent'],factor))
        available[group_id] = dict(name=group_id,study=study,search=search,offset=offset,factors=active,
                  all_assessments=evidence,primary=cell(active),best_single=best,cells=cells,fits=fits)
    return available


def contrasts(cells,fields,groups,best):
    def metrics(name):
        return {f:v['scores'][name]['whole'] for f,v in fields.items()}
    def paired(a,b):
        return compare(metrics(a),metrics(b),groups)
    effects = {}
    for name,parts in cells.items():
        if not parts:
            continue
        effects[name] = dict(parent=paired('parent',name),best=paired(best,name),
                             additions={a:paired(cell(set(parts)-{a}),name) for a in parts})
    def score(part,metric='dice'):
        if not part:
            return effects[best]['parent']['parent'][metric]
        return effects[cell(part)]['parent']['candidate'][metric]
    # Finite differences use the same reference, fields and weights for every cell.
    interactions,conditional = {},[]
    factors = set(max(cells.values(),key=len))
    for parts in cells.values():
        if len(parts)<2:
            continue
        interactions[cell(parts)] = sum((-1)**(len(parts)-len(p))*score(p) for p in subsets(parts))
        if len(parts)==2:
            a,b = parts
            for base in subsets(factors-set(parts)):
                value = score((*base,a,b))-score((*base,a))-score((*base,b))+score(base)
                conditional.append(dict(first=a,second=b,condition=cell(base),interaction=value))
    return effects,interactions,conditional
