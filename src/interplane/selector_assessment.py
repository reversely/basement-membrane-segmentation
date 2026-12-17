"""One native reveal after the complete ranking lock. The unit is a review slot."""
from fractions import Fraction
from statistics import mean

import numpy as np

from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.trial_control import read
from . import context_ranking as ranking, selector_sources
from .paths import locations


def sample(site,pitch,stations,drawing):
    xs = np.arange(-site['radius'],site['radius']+1)
    cols = site['x']+xs[abs(xs*pitch)<=200]
    rows = np.unique(np.asarray(site['rows'])[np.abs(stations)<=20])
    truth = drawing[np.ix_(rows,cols)]
    return dict(pixels=truth.size,marked=int(truth.sum()),hit=bool(truth.any()),
                origin=[site['x'],site['y']],rows=rows.tolist(),columns=[int(cols[0]),int(cols[-1])])


def reveal(record,prediction):
    request = record['request']
    f = request['field']
    if f not in MARKED or prediction['fold']!=MARKED[f]['group']:
        raise ValueError('Evaluation requires a signed acquisition and its excluded fold')
    _,drawing,pitch = study_field(f,locations()['data'])
    if pitch!=request['pitch'][0] or drawing is None:
        raise ValueError('Unverified native drawing or pitch')
    sites = prediction['sites']
    measured = {ranking.key(s):sample(s,pitch,request['stations'],drawing) for s in sites}
    original = read(selector_sources.RELEASE)['outcomes']['cases']
    cases = [c for c in original if c['field']==f]
    selected = prediction['rankings']['w']['selected']
    if (len(measured)!=record['footprint']['eligible'] or len(cases)!=len(selected)
            or selected!=list(map(ranking.key,record['sites']))):
        raise ValueError('The locked W selection is incomplete')
    for j,(site,case) in enumerate(zip(selected,cases,strict=True),1):
        r = measured[site]
        if (case['id']!=f+'-'+str(j) or case['group']!=prediction['fold'] or case['origin']!=r['origin']
                or any(case['scores']['image'][k]!=r[k] for k in ('pixels','marked'))):
            raise ValueError('Changed denominator or drawing in '+case['id'])
        r['archived'] = case['id']
    return measured


def outcome(rank,reference,samples):
    selected = set(rank['selected'])
    control = set(reference['selected'])
    slots = len(selected)
    if (len(control)!=slots or not slots or set(samples)!=set(rank['order'])
            or not (control|selected)<=samples.keys()):
        raise ValueError('Unpaired review slots')
    hits = {k for k,v in samples.items() if v['hit']}
    cutoff = set(rank['at'])
    n = len(cutoff)
    h = len(cutoff&hits)
    fixed = len(set(rank['above'])&hits)
    open_slots = slots-len(rank['above'])
    if (not 0<open_slots<=n or selected-set(rank['above'])!=selected&cutoff
            or len(selected&cutoff)!=open_slots):
        raise ValueError('Invalid fourth-place tie block')
    return dict(slots=slots,hits=len(selected&hits),empty=len(selected-hits),shared=len(selected&control),
                gained=sorted((selected-control)&hits),lost=sorted((control-selected)&hits),
                retained=sorted(selected&control&hits),cutoff_tie=n>open_slots,
                low=fixed+max(0,open_slots-(n-h)),high=fixed+min(open_slots,h),
                pixels=sum(samples[k]['pixels'] for k in selected),marked=sum(samples[k]['marked'] for k in selected))


def rate(fields,arm,bound='hits'):
    groups = {}
    total = n = 0
    for g in GROUPS:
        rows = [fields[f]['arms'][arm] for f,v in MARKED.items() if v['group']==g]
        hits,slots = sum(r[bound] for r in rows),sum(r['slots'] for r in rows)
        groups[g] = Fraction(hits,slots)
        total += hits
        n += slots
    return groups,total,n


def contrast(fields,arm,case):
    # Strict inequalities are evaluated on exact rational numbers, including ties at zero.
    left,right = {'actual':('hits','hits'),'adverse':('low','high'),'favorable':('high','low')}[case]
    a,hits,n = rate(fields,arm,left)
    b,base,m = rate(fields,'w',right)
    if n!=m:
        raise ValueError('Different review budgets')
    differences = {g:a[g]-b[g] for g in GROUPS}
    without = {g:mean(v for h,v in differences.items() if g!=h) for g in GROUPS}
    wins = sum(v>0 for v in differences.values())
    equal = mean(differences.values())
    checks = dict(pooled=hits>base,balanced=equal>0,regions=wins>=3,without=min(without.values())>0)
    return dict(hits=hits,control=base,slots=n,pooled=(hits-base)/n,
                region_mean=float(equal),relative=float(equal/mean(b.values())) if sum(b.values()) else None,
                regions={g:float(v) for g,v in differences.items()},wins=wins,
                leave_out={g:float(v) for g,v in without.items()},checks=checks,passed=all(checks.values()))


def summarize(predictions,samples):
    if set(samples)!=set(MARKED):
        raise ValueError('Missing a scored field')
    fields = {}
    for f,observations in samples.items():
        ranks = predictions[f]['rankings']
        stats = {a:outcome(ranks[a],ranks['w'],observations) for a in ranking.ARMS}
        h = sum(s['hit'] for s in observations.values())
        fields[f] = dict(group=MARKED[f]['group'],opportunities=len(observations),available=h,
                         ceiling=min(stats['w']['slots'],h),arms=stats)
    scores = {}
    for arm in ranking.ARMS:
        groups,hits,n = rate(fields,arm)
        rows = [r['arms'][arm] for r in fields.values()]
        scores[arm] = dict(hits=hits,slots=n,pooled=hits/n,region_mean=float(mean(groups.values())),
                           regions={g:float(v) for g,v in groups.items()},
                           marked=sum(r['marked'] for r in rows),pixels=sum(r['pixels'] for r in rows),
                           tied=[f for f,r in fields.items() if r['arms'][arm]['cutoff_tie']])
    effects = {a:{b:contrast(fields,a,b) for b in ('actual','adverse','favorable')}
               for a in ranking.ARMS if a!='w'}
    primary = effects['late']
    decision = ('support' if primary['adverse']['passed'] else 'unresolved' if primary['favorable']['passed']
                else 'reject')
    return dict(decision=decision,prediction_met=decision=='support',fields=fields,scores=scores,effects=effects,
                opportunities=sum(r['opportunities'] for r in fields.values()),
                unscored=sum(len(p['sites']) for f,p in predictions.items() if f not in MARKED),
                available=sum(r['available'] for r in fields.values()),ceiling=sum(r['ceiling'] for r in fields.values()))
