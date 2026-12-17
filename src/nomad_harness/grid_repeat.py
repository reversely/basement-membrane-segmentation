"""Estimate the grid effect on the existing second draw without another selection or refit."""
import json
from pathlib import Path
import time

import numpy as np

from . import grid_inference, grid_scoring, map_evidence
from .confirmation import validated_arm
from .data import MARKED, MANIFEST, _read_array, study_field
from .encoder import sha256
from .engine import root_for, verify_committed_artifacts
from .grid_evaluation import load_model
from .ledger import Ledger
from .metrics import binary_metrics, calibrate
from .progress import progress
from .provenance import verify_runtime
from .smoothing import write_record


def plan_repeat(root,ledger):
    records = ledger.rows('confirmation')
    plans = []
    for path in sorted((root/'grid-actions').glob('*/*/results.json')):
        evidence = json.loads(path.read_text())
        p,action = evidence['plan'],evidence['action']
        search,parent = p['search'],p['parent']
        result = grid_scoring.summarize(evidence['fields'],p,action)
        if result!=evidence['summary']:
            raise ValueError('Changed development comparison')
        if result['comparisons'][parent]['mean']['dice']<=0:
            continue
        source = root/'confirmation'/(search+'.plan.json')
        fixed = json.loads(source.read_text())
        if fixed['method']!=parent:
            continue
        arms = {m:validated_arm(records,search,m) for m in (parent,'W')}
        for fold in p['folds']:
            if arms[parent][fold]['coordinates']!=arms['W'][fold]['coordinates']:
                raise ValueError('Confirmation training samples differ')
        plans.append(dict(search=search,action=action,original=sha256(path),confirmation=sha256(source),
                          offset=fixed['seed_offset'],arms=arms,grid=p,implementation=sha256(__file__),
                          first=result['comparisons'][parent]['mean']['dice'],
                          prediction='Mean paired Dice stays positive versus the original grid on the second draw.'))
    return plans


def infer(root,directory,config,plan,fold,job,update):
    start,cpu = time.monotonic(),time.process_time()
    grid,action = plan['grid'],plan['action']
    head,receipt = load_model(root,job)
    if job['seed_offset']!=plan['offset'] or not job['seed_offset']:
        raise ValueError('Original training draw supplied for repeat')
    split = dict(grid,parent_heads={f:a['head'] for f,a in plan['arms'][grid['parent']].items()})
    training,validation = grid_inference.partition(split,fold,receipt)
    scoring = lambda image,pitch:grid_inference.predict(config,root/'grid'/'features',image,pitch,head,grid,action)
    scores,masks,fit = {},{},{}
    for field in training:
        update(f'Calibrating {fold} on {field}')
        image,masks[field],pitch = study_field(field,Path(config['data_root']))
        scores[field],fit[field] = scoring(image,pitch)
    threshold = calibrate(scores,masks,{f:MARKED[f]['group'] for f in training})
    del scores,masks
    output = {}
    for field in validation:
        update(f'Predicting {field} on the second draw')
        spec = MARKED[field]['image']
        image = _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx']))
        score,row = scoring(image,spec['axis_i_step_nm'])
        row['artifact'] = grid_inference.save_map(root,directory,field,score)
        output[field] = row
    return dict(plan=plan,fold=fold,training=fit,fields=output,threshold=threshold,
                original_threshold=receipt['threshold'],seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu)


def difference(a,b):
    return {k:map_evidence.difference(a[k],b[k]) for k in ('dice','precision','recall')}


def evaluate(root,config,plan,outputs,jobs):
    fields,regions = {},{}
    for fold,items in plan['grid']['folds'].items():
        result = outputs[fold]
        if result['plan']!=plan or result['fold']!=fold or sorted(result['fields'])!=items:
            raise ValueError('Grid repeat partition changed')
        fields[fold] = {}
        for field in items:
            score = grid_inference.verified_score(root,field,result['fields'][field])
            _,truth,_ = study_field(field,Path(config['data_root']))
            original = json.loads(jobs[fold]['receipt'])['fields'][field]
            changed = binary_metrics(score>=result['threshold'],truth)
            held = binary_metrics(score>=result['original_threshold'],truth)
            row = dict(parent=original,changed=changed,frozen_cutoff=held,delta=difference(changed,original),
                       cutoff_diagnostic=difference(held,original))
            for name,mask in [('calibrated',score>=result['threshold']),('frozen',score>=result['original_threshold'])]:
                row[name] = dict(missed=int((truth & ~mask).sum()),extra=int((~truth & mask).sum()))
            fields[fold][field] = row
        regions[fold] = {name:map_evidence.aggregate(v[name] for v in fields[fold].values())
                         for name in ('parent','changed','delta','cutoff_diagnostic')}
    means = {name:map_evidence.aggregate(v[name] for v in regions.values())
             for name in ('parent','changed','delta','cutoff_diagnostic')}
    return dict(fields=fields,regions=regions,means=means,
                positive=means['delta']['dice']>0,signs=map_evidence.classify_signs(
                    {k:v['delta']['dice'] for k,v in regions.items()}))


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Use only development data')
    verify_runtime(config['runtime'])
    ledger = Ledger(root/'ledger.sqlite')
    try:
        verify_committed_artifacts(ledger)
        plans = plan_repeat(root,ledger)
        records = ledger.rows('confirmation')
    finally:
        ledger.close()
    total = sum(len(p['grid']['folds']) for p in plans)
    with progress(root,'grid-repeat','Testing the overlap gain on the second draw',total) as update:
        done = 0
        for p in plans:
            directory = root/'grid-repeat'/p['search']/p['action']
            directory.mkdir(exist_ok=True,parents=True)
            path = directory/'plan.json'
            if path.is_file() and json.loads(path.read_text())!=p:
                raise ValueError('Changed second-draw intervention')
            write_record(path,p)
            jobs = {j['fold']:j for j in records if j['method']==p['grid']['parent'] and j['search']==p['search']}
            outputs = {}
            for fold in p['grid']['folds']:
                path = directory/(fold+'.json')
                if not path.exists():
                    result = infer(root,directory,config,p,fold,jobs[fold],lambda s:update(done,s))
                    write_record(path,result)
                outputs[fold] = json.loads(path.read_text())
                done += 1
            update(done,'Measuring paired changes in segmentation')
            result = evaluate(root,config,p,outputs,jobs)
            path = directory/'results.json'
            payload = dict(plan=p,outputs=outputs,results=result)
            if path.exists() and json.loads(path.read_text())!=payload:
                raise ValueError('Second-draw grid result changed')
            write_record(path,payload)
            print(p['search'],result['means'],flush=True)
