"""Diagnose every accepted brightness arm against its control, parent and W."""
import json
from pathlib import Path
import time

import numpy as np

from . import map_evidence
from .data import MARKED, study_field
from .encoder import sha256
from .engine import root_for, verify_committed_artifacts
from .evidence import reference
from .ledger import Ledger
from .progress import progress
from .provenance import verify_runtime
from .smoothing import write_record


def plans(root,ledger):
    from .workflow import replay_trials
    complete,summaries = replay_trials(root,ledger)
    if not complete:
        raise ValueError('Finish matched brightness comparisons and contrast probes')
    results = []
    for key in sorted(summaries):
        search,parent = key.split('/')
        path = root/'contrast'/search/parent/'results.json'
        data = json.loads(path.read_text())
        plan = data['plan']
        candidate,control = plan['methods']
        comparators = list(dict.fromkeys((control,parent,'W')))
        results.append(dict(search=search,parent=parent,candidate=candidate,comparators=comparators,
            folds={fold:sorted(f for f,v in MARKED.items() if v['group']==fold) for fold in plan['folds']},
            implementation=sha256(__file__),assessment=map_evidence.source(),contrast=sha256(path),
            hypothesis='Improved Dice with less recall reflects threshold movement or persistent spatial loss.'))
    return results


def sources(root,plan,jobs,fold,field):
    s = plan['search']
    result = {}
    for m in [plan['candidate'],*plan['comparators']]:
        job = jobs[s,fold,m]
        path = root/'review'/s/fold/m/(field+'.json')
        receipt = json.loads(job['receipt'])
        review = json.loads(path.read_text())
        if (job['state']!='committed' or job['seed_offset']!=0 or job['key']!=review['job']
                or field not in receipt['fields'] or set(receipt['fields'])!=set(plan['folds'][fold])
                or review['field']!=field or review['score_hash']!=job['artifact_hash']
                or review['pool_hash']!=sha256(path.with_suffix('.proposals.json'))):
            raise ValueError('Changed or incomplete brightness assessment input')
        result[m] = dict(job=job['key'],threshold=receipt['threshold'],score=job['artifact_hash'],
                         review=sha256(path),proposals=review['pool_hash'])
    return result


def field_record(root,config,plan,fold,field,inputs,path):
    start,cpu = time.monotonic(),time.process_time()
    scores,pools,thresholds = {},{},{}
    for m,item in inputs.items():
        with np.load(root/'objects'/(item['score']+'.npz'),allow_pickle=False) as data:
            scores[m] = data[field]
        directory = root/'review'/plan['search']/fold/m
        pools[m] = json.loads((directory/(field+'.proposals.json')).read_text())
        thresholds[m] = item['threshold']
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    assessment = map_evidence.inspect_maps(image,truth,ref,scores,thresholds,pools,
                                           plan['candidate'],plan['comparators'],path.with_suffix('.json.gz'))
    return dict(assessment=assessment,field=field,inputs=inputs,seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu)


def verify(record,root,jobs,plan,fold,field,inputs,path,contrast):
    assessment = record['assessment']
    if (record['field']!=field or record['inputs']!=inputs
            or assessment['details']!=sha256(path.with_suffix('.json.gz'))):
        raise ValueError('Changed brightness site data')
    s = plan['search']
    for method in inputs:
        item = assessment['methods'][method]
        metrics = json.loads(jobs[s,fold,method]['receipt'])['fields'][field]
        if any(item[k]!=v for k,v in metrics.items()):
            raise ValueError('Changed segmentation score')
        if method in contrast['methods']:
            baseline = contrast['methods'][method]['original']
            if any(item[k]!=baseline[k] for k in ('R','F','P','Err','displacement_nm','threshold')):
                raise ValueError('Different geometry from the original contrast assessment')
        reviewed = json.loads((root/'review'/s/fold/method/(field+'.json')).read_text())
        if assessment['worklists'][method]!=reviewed['results']['contrast']['summary']:
            raise ValueError('Changed worklist assignment')
    for other,row in assessment['comparisons'].items():
        for key,diff in row['effects'].items():
            expected = (row['shared'][key] if key in ('Err','displacement_nm') else
                        map_evidence.difference(assessment['methods'][plan['candidate']][key],
                                                assessment['methods'][other][key]))
            if expected!=diff:
                raise ValueError('Changed brightness effect')


def process(root,config,ledger,work,update=None):
    jobs = {(j['search'],j['fold'],j['method']):j for phase in ('inner','adaptive')
            for j in ledger.rows(phase)}
    done,summaries = 0,{}
    for p in work:
        search,method = p['search'],p['candidate']
        directory = root/'assessment'/search/method
        if update:
            directory.mkdir(exist_ok=True,parents=True)
        reference_path = root/'contrast'/search/p['parent']/'results.json'
        contrast = json.loads(reference_path.read_text())
        fields = {}
        for fold,items in p['folds'].items():
            fields[fold] = {}
            for field in items:
                if update:
                    update(done,f'{search} sealed, checking {method} on {field}')
                path = directory/(field+'.json')
                inputs = sources(root,p,jobs,fold,field)
                base = contrast['fields'][fold][field]
                if update and not path.exists():
                    row = field_record(root,config,p,fold,field,inputs,path)
                    verify(row,root,jobs,p,fold,field,inputs,path,base)
                    write_record(path,row)
                row = json.loads(path.read_text())
                verify(row,root,jobs,p,fold,field,inputs,path,base)
                fields[fold][field] = row
                done += 1
        summary = map_evidence.summarize(fields,search,method,p['comparators'],parent=p['parent'])
        report = dict(plan=p,fields=fields,summary=summary)
        path = directory/'results.json'
        if update and not path.exists():
            write_record(path,report)
        if report!=json.loads(path.read_text()):
            raise ValueError('Adaptive diagnosis replay mismatch')
        summaries[search+'/'+method] = {key:v['mean'] for key,v in summary.items()}
    return summaries


def replay(root,ledger):
    path = root/'assessment'/'plans.json'
    if not path.exists():
        return True,{}
    work = plans(root,ledger)
    if work!=json.loads(path.read_text()):
        raise ValueError('Changed adaptive assessment assignment')
    if any(not (path.parent/p['search']/p['candidate']/'results.json').exists() for p in work):
        return False,{}
    config = json.loads((root/'config.json').read_text())
    return True,process(root,config,ledger,work)


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Development runs only')
    verify_runtime(config['runtime'])
    ledger = Ledger(root/'ledger.sqlite')
    try:
        verify_committed_artifacts(ledger)
        work = plans(root,ledger)
        count = sum(len(items) for p in work for items in p['folds'].values())
        with progress(root,'assessment','Diagnosing brightness gains and losses',count) as update:
            directory = root/'assessment'
            directory.mkdir(exist_ok=True)
            path = directory/'plans.json'
            if path.exists() and work!=json.loads(path.read_text()):
                raise ValueError('Incompatible brightness assessment')
            write_record(path,work)
            process(root,config,ledger,work,update)
    finally:
        ledger.close()
