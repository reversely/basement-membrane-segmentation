"""Measure new segmentation procedures and their exact controls in one private search."""
from pathlib import Path
from statistics import mean
import tempfile

import numpy as np

from . import (contrast_probe, encoder_triggers, evidence, losses, map_evidence, mechanisms,
               smoothing, study_evidence, study_products, study_queue, study_review, study_roles)
from .data import MARKED, study_field
from .ledger import digest_bytes
from .research import digest
from .study_roles import Split, seal, verify


def _load(config, storage, split, method, product, field):
    study_products.verify_product(storage,product)
    fitted = product['fitted']
    if Split(**fitted['split']) != split or product['record']['method'] != method:
        raise ValueError('Unmatched procedure or partition')
    score,mask = study_products.verified_prediction(config,storage,fitted,field,product['predictions'][field])
    with np.load(study_products.verify_archive(storage,product['artifact_hash']),allow_pickle=False) as z:
        if not np.array_equal(z[field],score):
            raise ValueError('Evaluation maps disagree with original predictions')
    return score,mask


def observe(config, storage, plan, fold, field, products):
    """Open preverified maps only after the controller completes every scored split."""
    verify(plan)
    search = plan['search']
    methods = [*plan['arms'],*plan['controls']]
    if (set(products) != set(methods) or len(set(methods)) != len(methods)
            or field not in encoder_triggers._scope(search)[fold]):
        raise ValueError('Unmatched held-out field or method')
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = evidence.reference(image,truth,pitch)
    sources,measurements,profiles,ranked,observed,reviews = {},{},{},{},{},{}
    details = dict(methods={},annotations={k:v.tolist() for k,v in losses.site_details(truth,ref).items()})
    for m in methods:
        product = products[m]
        record = product['record']
        control = m in plan['controls']
        split = Split(search,fold,'inner' if control else 'adaptive')
        score,mask = _load(config,storage,split,m,product,field)
        compact = study_products.compact(product)
        key = study_queue.identity(split,m)
        if control:
            if (plan['control_jobs'][m][fold] != key
                    or compact['receipt_digest'] != plan['control_receipts'][m][fold]):
                raise ValueError('Changed matched benchmark')
        elif record['source_digest'] != plan['operations'][m]:
            raise ValueError('Changed adaptive implementation')
        threshold = record['threshold']
        source = dict(job=key,score=digest_bytes(score.tobytes()),mask=digest_bytes(mask.tobytes()),
                      threshold=threshold,product=product['receipt'],fit=record['fit'],
                      receipt_digest=compact['receipt_digest'],coordinates=record['coordinate_digest'])
        values,profiles[m],ranked[m],observed[m] = study_evidence._measure(score,threshold,truth,ref)
        if any(values[k] != v for k,v in record['fields'][field].items()):
            raise ValueError('Primary segmentation differs from its sealed product')
        reviews[m] = study_review.observe(search,fold,field,m,image=image,truth=truth,pitch=pitch,
                                          score=score,threshold=threshold,metrics=dict(values,job=key))
        work = reviews[m]['details']
        values.update({k:r['value'] for k,r in work['results']['contrast']['summary'].items()})
        sources[m],measurements[m] = source,values
        details['methods'][m] = dict(profiles=profiles[m],review=work,
                                     ranks={k:v.tolist() for k,v in ranked[m]['sites'].items()})
        if not control:
            sensitivity = evidence.evaluate(score,truth,ref,threshold)
            if sensitivity['areas']['0.02']['profiles']['records'] != profiles[m]:
                raise ValueError('Changed profiles during sensitivity assessment')
            details['methods'][m]['diagnostics'] = sensitivity
    if len({v['coordinates'] for v in sources.values()}) != 1:
        raise ValueError('Unpaired training draws')
    directory = Path(storage)/'reports'/digest([plan['id'],fold,field])
    directory.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        pending = Path(tmp)/'details.gz'
        key = map_evidence.save_details(pending,details)
        path = directory/(key+'.gz')
        if path.exists():
            if digest_bytes(path.read_bytes()) != key:
                raise ValueError('Changed field details')
        else:
            pending.replace(path)
    contrasts = {}
    for arm in plan['arms']:
        others = [m for m in methods if m != arm]
        effects,counts = {},{}
        for other in others:
            paired = {k:map_evidence.difference(measurements[arm][k],measurements[other][k])
                      for k in map_evidence.ENDPOINTS}
            shared = smoothing.shared_errors(profiles[arm],profiles[other])
            for k in ('Err','displacement_nm'):
                paired[k] = shared[k]
            effects[other] = dict(effects=paired,shared=shared,
                review=map_evidence.paired_review(reviews[arm]['details'],reviews[other]['details']),
                recall=losses.changes(ranked[arm],ranked[other],truth,ref['strata']))
            counts[arm+' vs '+other] = mechanisms.loss_counts(observed[other],observed[arm],ref)
        contrasts[arm] = dict(field=field,inputs=sources,assessment=dict(methods=measurements,losses=counts,
            comparisons=effects,details=key,worklists={m:v['summary']['contrast'] for m,v in reviews.items()}))
    return seal(dict(search=search,fold=fold,field=field,plan=plan['receipt'],contrasts=contrasts,
                     reviews=reviews,source=sources,details=key))


def assess(plan, rows):
    verify(plan)
    search = plan['search']
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds,rows)
    for fold, targets in rows.items():
        for field,row in targets.items():
            verify(row)
            if (row['search'],row['fold'],row['field'],row['plan']) != (search,fold,field,plan['receipt']):
                raise ValueError('Foreign matched assessment')
    cases = {}
    for arm in plan['arms']:
        others = [m for m in [*plan['arms'],*plan['controls']] if m != arm]
        fields = {g:{f:r['contrasts'][arm] for f,r in values.items()} for g,values in rows.items()}
        parent = plan['parent']
        if plan['family'] in ('G','S'):
            parent = plan['procedures'][arm]['method']
        summary = map_evidence.summarize(fields,search,arm,others,parent=parent)
        comparisons = {}
        for m,report in summary.items():
            baseline = mean(mean(v['assessment']['methods'][m]['dice'] for v in group.values())
                            for group in fields.values())
            effect = report['mean']['dice']
            comparisons[m] = dict(baseline=baseline,delta=effect,candidate=baseline+effect,
                                  relative=effect/baseline if baseline else None)
        cases[arm] = dict(plan=dict(search=search,folds=folds,parent=parent,candidate=arm,
                          comparators=others,authorization=plan['trigger']),
                          fields=fields,comparisons=summary,dice=comparisons)
    result = dict(search=search,cases=cases,plan=plan['receipt'],
                  fields={g:{f:v['receipt'] for f,v in group.items()} for g,group in rows.items()})
    if plan['stage']=='fixed_pitch':
        changes = {}
        for question,(a,b) in plan['questions'].items():
            estimates = {}
            for g,records in rows.items():
                def interaction(item):
                    v = item['contrasts'][a+'@fixed']['assessment']['methods']
                    return ((v[a+'@fixed']['dice']-v[b+'@fixed']['dice']) - (v[a]['dice']-v[b]['dice']))
                estimates[g] = mean(interaction(r) for r in records.values())
            changes[question] = dict(regions=estimates,mean=mean(estimates.values()),
                                     signs=map_evidence.classify_signs(estimates))
        result['fixed_minus_native'] = changes
    return seal(result)


def contrast(config, storage, plan, fold, field, products, changes):
    """The parent and both B arms keep their own exact trained state and cutoff."""
    verify(plan)
    methods = [*plan['arms'],plan['parent']]
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = evidence.reference(image,truth,pitch)
    target = digest_bytes(contrast_probe.half_contrast(image).tobytes())
    measures,profiles = {},{}
    for method in methods:
        product = products[method]
        split = Split(plan['search'],fold,'inner' if method==plan['parent'] else 'adaptive')
        original,_ = _load(config,storage,split,method,product,field)
        fit = product['fitted']
        row = changes[method]
        verify(row)
        if (row['field'] != field or row['fit'] != fit['receipt'] or row['probe'] != 'half_contrast'
                or row['source']['image'] != target or row['source']['pitch_nm'] != pitch):
            raise ValueError('Different frozen perturbation')
        score = study_roles.load(storage,row['score'])
        if not np.array_equal(score >= fit['threshold'],study_roles.load(storage,row['mask'],kind=np.bool_)):
            raise ValueError('Changed threshold after image edit')
        values,profiles[method] = smoothing.measure(original,truth,ref,fit['threshold'])
        modified,_ = smoothing.measure(score,truth,ref,fit['threshold'])
        measures[method] = dict(original=values,half=modified,head=fit['receipt'],prediction=row['receipt'])
    effects = {}
    for i,a in enumerate(methods):
        for b in methods[i+1:]:
            pair = contrast_probe.paired_field(measures[a],measures[b])
            shared = smoothing.shared_errors(profiles[a],profiles[b])
            pair['original'].update({k:shared[k] for k in ('Err','displacement_nm','shared_fraction')})
            effects[a+' vs '+b] = pair
    return seal(dict(field=field,fold=fold,methods=measures,effects=effects))
