"""Stage-by-stage native evaluation, only after the complete blind segmentation barrier."""
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.spatial import cKDTree

from . import grid_evaluation, map_evidence, metrics, review
from .comparisons import compare
from .course_trial import longest_missed
from .data import GROUPS, MARKED, study_field
from .evidence import reference
from .trial_control import read, write


def field_mean(rows):
    return mean(mean(rows[f] for f,m in MARKED.items() if m['group']==g) for g in GROUPS)


def difference(fields,arm,other,stat):
    pairs = {f:(r['metrics'][arm]['whole'][stat],r['metrics'][other]['whole'][stat]) for f,r in fields.items()}
    if any(a is None or b is None for a,b in pairs.values()):
        return None
    return field_mean({f:a-b for f,(a,b) in pairs.items()})


def marked_points(truth,sites,pitch,raw,filtered,prompts):
    """Retain signed prompts with their original evidence and continuous distance to the closest drawn course."""
    tree = cKDTree(sites)
    records = []
    for (x,y),label in zip(prompts['points'],prompts['labels'],strict=True):
        gap,site = tree.query((y,x))
        records.append(dict(x=x,y=y,label=label,marked=bool(truth[y,x]),site=int(site),distance_nm=float(gap*pitch),
                            coarse=float(raw[y,x]),filtered=float(filtered[y,x]),
                            rejected=bool(raw[y,x]>.5 and not filtered[y,x])))
    return records


def stages(truth,ref,pitch,masks,raw,filtered,prompts,directory):
    sites = np.argwhere(ref['skeleton'])
    signed = {k:marked_points(truth,sites,pitch,raw,filtered,p) for k,p in prompts.items()}
    counts = {}
    for k,rows in signed.items():
        missing = ~masks[k][tuple(sites.T)]
        counts[k] = dict(positive=sum(p['label']==1 for p in rows),
                         negative=sum(p['label']==0 for p in rows),
                         positive_on_drawing=sum(p['marked'] and p['label']==1 for p in rows),
                         negative_on_drawing=sum(p['marked'] and p['label']==0 for p in rows),
                         negative_rejected=sum(p['rejected'] and p['label']==0 for p in rows),
                         negative_rejected_marked=sum(p['rejected'] and p['marked'] and p['label']==0 for p in rows),
                         negative_near_miss=sum(p['label']==0 and bool(missing[p['site']]) for p in rows))
    if counts['protected']['negative_rejected']:
        raise ValueError('Rejected foreground used as a protected negative')
    source_positive = [r for r in signed['source'] if r['label']]
    if [r for r in signed['protected'] if r['label']]!=source_positive:
        raise ValueError('Different positive prompts')
    # A site may touch more than one chain. Attribute a signed point to the same site on each such chain.
    lookup = {tuple(pt):i for i,pt in enumerate(sites)}
    trace = []
    for idx,path in enumerate(ref['paths']):
        points = path.astype(int)
        pos = tuple(points.T)
        keys = {lookup[tuple(pt)] for pt in points}
        reaches = {k:v[pos] for k,v in masks.items()}
        steps = np.linalg.norm(np.diff(path,axis=0),axis=1)*pitch
        weights = (np.r_[0,steps]+np.r_[steps,0])/2
        max_gap = {}
        for arm,found in reaches.items():
            run,maximum = 0.,0.
            for visible,weight in zip(found,weights,strict=True):
                run = 0. if visible else run+weight
                maximum = max(maximum,run)
            max_gap[arm] = float(maximum)
        trace.append(dict(chain=idx,sites=len(points),length_nm=float(steps.sum()),
                          reached={k:int(v.sum()) for k,v in reaches.items()},longest_nm=max_gap,
                          assigned_prompts={k:[i for i,r in enumerate(v) if r['site'] in keys]
                                             for k,v in signed.items()}))
    write(directory/'intervals.json',dict(prompts=signed,chains=trace))
    a,b,c = [masks[k][tuple(sites.T)] for k in ('coarse','area','extent')]
    if np.any(b & ~a) or np.any(c & ~b):
        raise ValueError('Filtering created foreground')
    return dict(sites=len(sites),absent=int((~a).sum()),lost_area=int((a&~b).sum()),
                lost_extent=int((b&~c).sum()),retained=int(c.sum()),signed=counts,
                decoder={k:dict(reached=int(v[tuple(sites.T)].sum()),
                    regained_after_rejection=int(((a&~c)&v[tuple(sites.T)]).sum()),
                    lost_after_retention=int((c&~v[tuple(sites.T)]).sum()))
                    for k,v in masks.items() if k in prompts}),trace


def evaluate(config,field,directory,prediction,prior,baseline,parent_arm):
    path,receipt = prediction
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    zones = grid_evaluation.partition(ref,image.shape)
    targets = review.targets(image,truth,ref['pitch'])
    masks,measurements,extra,thresholds = {},{},{},{}
    for arm,rule in receipt['cutoffs'].items():
        score = np.load(path/(arm+'.npy'),allow_pickle=False)
        cutoff = rule['above']
        mask = score>cutoff
        native = arm in ('unpruned','source','protected')
        if native and not np.array_equal(mask,np.load(path/(arm+'-mask.npy'),allow_pickle=False)):
            raise ValueError('Decoder mask changed before scoring')
        # The calibrated grid evaluator uses >=. This next float represents exactly the same strict cutoff.
        bound = np.nextafter(np.float32(cutoff),np.float32(np.inf)).item()
        if not np.array_equal(mask,score>=bound):
            raise ValueError('Threshold convention changed')
        thresholds[arm] = bound
        masks[arm] = mask
        primary = metrics.binary_metrics(mask,truth)
        whole = dict(primary,R=None,F=None,P=None,Q10=None)
        if rule['rankable']:
            record = grid_evaluation.evaluate_map(score,bound,truth,ref,zones)['whole']
            if any(record[k]!=v for k,v in primary.items()):
                raise ValueError('Mask metric mismatch')
            whole.update(record)
            if native:
                staged = map_evidence.review_results(score,pitch,targets,read(path/(arm+'.proposals.json')))
                whole['Q10'] = staged['results']['contrast']['summary']['Q10']['value']
        measurements[arm] = dict(whole=whole)
        extra[arm] = longest_missed(mask,truth,pitch)
    for name in ['overlap-archive',parent_arm]:
        previous = prior['metrics'][name]['whole']
        src,registered = baseline[name]
        cut = registered['thresholds']['overlap']
        values = np.load(src/'overlap.npy',allow_pickle=False)
        mask = values>=cut
        prior_score = metrics.binary_metrics(mask,truth)
        if (any(prior_score[k]!=previous[k] for k in prior_score)
                or longest_missed(mask,truth,pitch)!=prior['extra'][name] or cut!=prior['thresholds'][name]):
            raise ValueError('Changed fixed prediction')
        staged = map_evidence.review_results(values,pitch,targets,read(src/'overlap.proposals.json'))
        measurements[name] = dict(whole=dict(previous,Q10=staged['results']['contrast']['summary']['Q10']['value']))
        extra[name],thresholds[name] = prior['extra'][name],cut
    stage,trace = stages(truth,ref,pitch,masks,np.load(path/'coarse.npy',allow_pickle=False),
                         np.load(path/'extent.npy',allow_pickle=False),receipt['prompts'],directory)
    if (stage['absent']+stage['lost_area']+stage['lost_extent']+stage['retained']!=stage['sites']
            or any(mean(i['longest_nm'][k] for i in trace)!=extra[k] for k in masks)):
        raise ValueError('Incomplete chain accounting')
    return dict(metrics=measurements,extra=extra,thresholds=thresholds,stages=stage)


def summarize(d,fields):
    primary,control = d['primary'],d['control']
    ref = 'overlap-archive'
    comparisons = {}
    def scores(k):
        return {f:r['metrics'][k]['whole'] for f,r in fields.items()}
    for other in [*d['arms'],ref,d['motivation']['arm']]:
        if other==primary:
            continue
        paired = compare(scores(other),scores(primary),GROUPS)
        effects = {k:difference(fields,primary,other,k) for k in ('R','F','P','Q10')}
        gaps = {f:r['extra'][primary]-r['extra'][other] for f,r in fields.items()}
        by_region = {g:mean(v for f,v in gaps.items() if MARKED[f]['group']==g) for g in GROUPS}
        comparisons[other] = dict(estimate=paired,metrics=dict(**paired['delta'],**effects,displacement_nm=None),
            omissions_nm=field_mean(gaps),region_omissions=by_region)
    guards = {k:comparisons[k]['estimate']['delta']['dice'] for k in d['safeguards']}
    mechanism = comparisons[control]['omissions_nm']<0 and min(guards.values())>=0
    controls = [ref,d['motivation']['arm'],d['raw_parent'],*d['safeguards']]
    gains = {k:comparisons[k]['estimate']['delta']['dice'] for k in controls}
    alternatives = {k:compare(scores(ref),scores(k),GROUPS) for k in d['arms']}
    return dict(candidate=primary,control=control,fields=fields,reference=ref,comparisons=comparisons,
                stage_scores=alternatives,mask_gain=gains[ref]>0,prediction_met=min(gains.values())>0,
                guards=guards,mechanism=mechanism,threshold_rule='strict above for native probabilities and logits')
