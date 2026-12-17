"""Trusted, paired evaluation of already sealed segmentation maps and review lists."""
import gzip
import json
from statistics import mean

import numpy as np

from . import evidence, losses, mechanisms, retrieval, review, smoothing
from .data import GROUPS, MARKED
from .encoder import sha256


ENDPOINTS = ('dice','precision','recall','R','F','P','Err','displacement_nm','Q5','Q10','Q20')


def source():
    return {'measurement':sha256(__file__),**{
        m.__name__:sha256(m.__file__) for m in (evidence,losses,mechanisms,retrieval,review,smoothing)}}


def available_mean(values):
    values = list(values)
    return mean(values) if values and None not in values else None


def difference(a,b):
    return None if None in (a,b) else a-b


def aggregate(records):
    rows = list(records)
    if not rows or any(row.keys()!=rows[0].keys() for row in rows):
        raise ValueError('Incomplete set of paired measurements')
    return {key:available_mean(v[key] for v in rows) for key in rows[0]}


def save_details(path,value):
    """Keep full site and route records locally. The portable report references their digest."""
    data = json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    pending = path.with_suffix('.pending')
    pending.write_bytes(gzip.compress(data,compresslevel=5,mtime=0))
    pending.replace(path)
    return sha256(path)


def review_results(score,pitch,targets,proposals):
    intervals,excluded,tied,smoothed = targets
    results = {mode:review.assign(positions,intervals,pitch,smoothed)
               for mode,positions in proposals['worklists'].items()}
    trace = retrieval.classify(score,pitch,intervals,proposals,results)
    return dict(results=results,targets=trace,eligible=len(intervals),excluded=excluded,
                boundary_tie=tied,pool_size=len(proposals['pool']))


def paired_review(after,before):
    now,prior = after['targets'],before['targets']
    if now.keys()!=prior.keys():
        raise ValueError('Mismatched review targets')
    output = {}
    for key in ('Q5','Q10','Q20'):
        gained,lost = {},{}
        for target,entry in now.items():
            old = prior[target]['orders']['contrast'][key]
            new = entry['orders']['contrast'][key]
            if old=='retrieved' and new!='retrieved':
                lost[target] = new
            if old!='retrieved' and new=='retrieved':
                gained[target] = old
        output[key] = dict(gained=gained,lost=lost,targets=len(now))
    return output


def primary(score,threshold,truth,ref,work,placement=None):
    results,sites = smoothing.measure(score,truth,ref,threshold,placement)
    matched = losses.measurements(score,threshold,truth,ref)
    observation = mechanisms.endpoints(score,ref,truth)
    checks = observation[0]
    if (any(results[k]!=v for k,v in matched['metrics'].items())
            or results['P']!=checks['P'] or results['routes']!=checks['eligible']
            or any(results[k]!=checks['0.02'][k] for k in ('R','F'))):
        raise ValueError('Disagreement between primary and diagnostic measurements')
    results.update(checks)
    results.update({k:r['value'] for k,r in work['results']['contrast']['summary'].items()})
    return results,sites,matched,observation


def inspect_maps(image,truth,ref,scores,thresholds,pools,candidate,comparators,details,placements=None):
    """Evaluate only after the caller has verified every map and proposal digest."""
    methods = [candidate,*comparators]
    if len(methods)!=len(set(methods)) or any(set(v)!=set(methods) for v in (scores,thresholds,pools)):
        raise ValueError('Inconsistent comparison inputs')
    targets = review.targets(image,truth,ref['pitch'])
    work,metrics,sites,matched,observed = {},{},{},{},{}
    archive = {}
    for method in methods:
        score = scores[method]
        work[method] = review_results(score,ref['pitch'],targets,pools[method])
        placement = None if placements is None else placements.get(method)
        metrics[method],sites[method],matched[method],observed[method] = primary(
            score,thresholds[method],truth,ref,work[method],placement)
        archive[method] = dict(profiles=sites[method],review=work[method],
                               ranks={k:v.tolist() for k,v in matched[method]['sites'].items()})
    # Full Phase 4 sensitivity record for the new map. Keep the registered parent identities.
    full = evidence.evaluate(scores[candidate],truth,ref,thresholds[candidate],
                             None if placements is None else placements.get(candidate))
    for area,record in full['areas'].items():
        if any(record[k]!=metrics[candidate][area][k] for k in ('R','F','cutoff')):
            raise ValueError('Changed equal-area result')
    if full['areas']['0.02']['profiles']['records']!=sites[candidate]:
        raise ValueError('Changed site identities or placement')
    annotations = {k:v.tolist() for k,v in losses.site_details(truth,ref).items()}
    comparisons = {}
    counts = {}
    for method in comparators:
        counts[candidate+' vs '+method] = mechanisms.loss_counts(observed[method],observed[candidate],ref)
        differences = {k:difference(metrics[candidate][k],metrics[method][k]) for k in ENDPOINTS}
        shared = smoothing.shared_errors(sites[candidate],sites[method])
        for k in ('Err','displacement_nm'):
            differences[k] = shared[k]
        comparisons[method] = dict(effects=differences,shared=shared,
            review=paired_review(work[candidate],work[method]),
            recall=losses.changes(matched[candidate],matched[method],truth,ref['strata']))
    digest = save_details(details,dict(methods=archive,annotations=annotations,diagnostics=full))
    return dict(methods=metrics,losses=counts,comparisons=comparisons,details=digest,
                worklists={m:work[m]['results']['contrast']['summary'] for m in methods})


def classify_signs(regions):
    signs = dict(support=[],contradiction=[],tie=[],unavailable=[])
    for key,value in sorted(regions.items()):
        state = ('unavailable' if value is None else 'support' if value>0 else
                 'contradiction' if value<0 else 'tie')
        signs[state].append(key)
    yes,no = len(signs['support']),len(signs['contradiction'])
    if yes and no:
        result = 'mixed'
    elif yes>=2:
        result = 'recurring support'
    elif no>=2:
        result = 'recurring contradiction'
    elif yes or no:
        result = 'localized'
    else:
        result = 'tied' if signs['tie'] else 'unavailable'
    return dict(**signs,result=result)


def summarize(fields,search,candidate,comparators,*,parent):
    if set(fields)!=set(GROUPS)-{search}:
        raise ValueError('Incomplete validation regions')
    result = {}
    for other in comparators:
        regions,diagnosis = {},{}
        for fold,records in fields.items():
            if set(records)!={f for f,v in MARKED.items() if v['group']==fold}:
                raise ValueError('Missing or foreign validation image')
            rows = {f:r['assessment'] for f,r in records.items()}
            matched = {f:r['comparisons'][other] for f,r in rows.items()}
            regions[fold] = aggregate(v['effects'] for v in matched.values())
            anatomy = mechanisms.regional({f:{**r['methods'],'losses':r['losses']} for f,r in rows.items()},
                                          candidate,other)
            recall = losses.decide({f:v['recall'] for f,v in matched.items()})
            if any(recall[k]!=regions[fold][k] for k in ('dice','precision','recall')):
                raise ValueError('Different paired mask measurements')
            diagnosis[fold] = dict(geometry=anatomy,decision=mechanisms.interpret(anatomy,parent),
                                   recall=recall)
        def oriented(key,value):
            return -value if value is not None and key in ('Err','displacement_nm') else value
        result[other] = dict(regions=regions,mean=aggregate(regions.values()),diagnosis=diagnosis,
                             signs={k:classify_signs({f:oriented(k,v[k]) for f,v in regions.items()})
                                    for k in ENDPOINTS})
    return result
