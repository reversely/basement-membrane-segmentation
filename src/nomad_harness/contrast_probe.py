"""Phase 5 B. Reuse frozen heads and training thresholds on a matched contrast perturbation."""
import hashlib
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np

from . import joint
from .data import GROUPS, MARKED, study_field
from .encoder import (cache_spec, extract_cache, load_encoder, open_cache,
                      predict_from_tokens, sha256)
from .engine import root_for, verify_committed_artifacts
from .evidence import reference
from .ledger import Ledger
from .methods import predict
from .model_state import load_fitted
from .progress import progress
from .provenance import verify_runtime
from .smoothing import measure, shared_errors, write_record
from .trials import check_draws


def half_contrast(image):
    if image.dtype!=np.uint8:
        raise ValueError('Expected native grey levels')
    midpoint = np.iinfo(image.dtype).max/2
    return np.rint(midpoint+(image.astype(float)-midpoint)/2).astype(image.dtype)


def score(method, model, image, pitch, tokens):
    if method!=model.method:
        raise ValueError('Head method mismatch')
    if method in joint.BRANCHES:
        return joint.predict(model,tokens,image,pitch)
    if method=='W+E':
        return predict_from_tokens(tokens,image,pitch,model)
    return predict(image,pitch,model,'study')


def paired_field(candidate, control):
    changes = {}
    for state in ('original','half'):
        a,b = candidate[state],control[state]
        changes[state] = {key:a[key]-b[key] if None not in (a[key],b[key]) else None
                          for key in ('dice','precision','recall','R','F','P')}
    for metric in ('R','F'):
        orig,half = (changes[state][metric] for state in ('original','half'))
        changes[metric+'_retention'] = half-orig if None not in (orig,half) else None
    return changes


def average(rows):
    rows = list(rows)
    result = {}
    for key, item in rows[0].items():
        values = [row[key] for row in rows]
        if isinstance(item,dict):
            result[key] = average(values)
        else:
            result[key] = mean(values) if None not in values else None
    return result


def interpret(values):
    observed = values['original']['F']
    retention = values['F_retention']
    if observed is None or retention is None:
        return 'unavailable'
    if observed>0 and retention>0:
        return 'native benefit with improved retention'
    if observed>0:
        return 'native benefit without improved retention'
    if values['half']['F']>0:
        return 'perturbation-specific'
    return 'no faint-site advantage'


def summarize(fields,plan):
    if set(fields)!=set(GROUPS)-{plan['search']}:
        raise ValueError('Incomplete brightness comparison')
    local,global_arm = plan['methods']
    parent = plan['parent']
    pairs = [(local,global_arm),(local,parent),(global_arm,parent)]
    result = {}
    for a,b in pairs:
        regions = {}
        for fold,records in fields.items():
            if set(records)!={k for k,v in MARKED.items() if v['group']==fold}:
                raise ValueError('Incomplete brightness fields')
            regions[fold] = average(x['effects'][a+' vs '+b] for x in records.values())
        result[a+' vs '+b] = dict(regions=regions,mean=average(regions.values()),
                                  findings={f:interpret(v) for f,v in regions.items()})
    return result


def field_record(root, config, plan, field, jobs, encoder, directory):
    started, cpu = time.monotonic(),time.process_time()
    image,truth,pitch = study_field(field,Path(config['data_root']))
    half = half_contrast(image)
    ref = reference(image,truth,pitch)
    tokens = perturbed = None
    if plan['parent']=='W+E':
        identity = config['encoder_identity']
        tokens,_ = open_cache(config['encoder_cache'],image,identity)
        cache = directory/'features'
        key,_ = cache_spec(half,identity)
        if not (cache/(key+'.json')).exists():
            if 'model' not in encoder:
                encoder['model'] = load_encoder(Path(config['encoder_checkpoint']),identity['checkpoint_sha256'])
            extract_cache(cache,half,identity,encoder['model'])
        perturbed,_ = open_cache(cache,half,identity)
    methods,sites = {},{}
    local,global_arm = plan['methods']
    parent = plan['parent']
    for method in (parent,local,global_arm):
        job = jobs[method]
        receipt = json.loads(job['receipt'])
        state = root/'objects'/(receipt['fitted_state_hash']+'.npz')
        model = (joint.LinearHead.load(state) if method in joint.BRANCHES else load_fitted(state,'study'))
        raw = score(method,model,image,pitch,tokens)
        with np.load(root/'objects'/(job['artifact_hash']+'.npz'),allow_pickle=False) as obj:
            if not np.array_equal(raw,obj[field]):
                raise ValueError('Original prediction could not be reproduced')
        changed = score(method,model,half,pitch,perturbed)
        observed,sites[method] = measure(raw,truth,ref,receipt['threshold'])
        edited,_ = measure(changed,truth,ref,receipt['threshold'])
        if any(observed[k]!=v for k,v in receipt['fields'][field].items()):
            raise ValueError('Original metrics changed')
        methods[method] = dict(original=observed,half=edited,source=job['artifact_hash'],
                               head=state.stem,half_score_digest=hashlib.sha256(changed.tobytes()).hexdigest())
    effects = {}
    for a,b in ((local,global_arm),(local,parent),(global_arm,parent)):
        values = paired_field(methods[a],methods[b])
        shared = shared_errors(sites[a],sites[b])
        values['original'].update(Err=shared['Err'],displacement_nm=shared['displacement_nm'],
                                  shared_fraction=shared['shared_fraction'])
        effects[a+' vs '+b] = values
    return dict(methods=methods,effects=effects,wall_seconds=time.monotonic()-started,
                cpu_seconds=time.process_time()-cpu)


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires development evidence')
    verify_runtime(config['runtime'])
    directory = root/'contrast'
    directory.mkdir(exist_ok=True)
    plans = [plan for path in sorted((root/'trials').glob('*-brightness.json'))
             for plan in json.loads(path.read_text()) if plan['methods']]
    if not plans:
        raise ValueError('Missing brightness comparisons')
    total = sum(v['group'] in p['folds'] for p in plans for v in MARKED.values())
    with progress(root,'contrast','Checking brightness robustness',total) as update:
        ledger = Ledger(root/'ledger.sqlite')
        try:
            verify_committed_artifacts(ledger)
            check_draws(ledger,plans)
            rows = [*ledger.rows('inner'),*ledger.rows('adaptive')]
        finally:
            ledger.close()
        done,encoder = 0,{}
        for plan in plans:
            search,parent = plan['search'],plan['parent']
            target = directory/search/parent
            target.mkdir(parents=True,exist_ok=True)
            fields = {}
            for fold in plan['folds']:
                fields[fold] = {}
                jobs = {r['method']:r for r in rows if r['search']==search and r['fold']==fold}
                for field in sorted(f for f,v in MARKED.items() if v['group']==fold):
                    update(done,f'{search} sealed, {parent} and both controls on {field}')
                    path = target/(field+'.json')
                    if path.exists():
                        row = json.loads(path.read_text())
                        if (row['implementation']!=sha256(__file__) or set(row['methods'])!={parent,*plan['methods']}
                                or any(r['source']!=jobs[m]['artifact_hash'] for m,r in row['methods'].items())):
                            raise ValueError('Changed brightness probe inputs')
                    else:
                        row = field_record(root,config,plan,field,jobs,encoder,directory)
                        row['implementation'] = sha256(__file__)
                        write_record(path,row)
                    fields[fold][field] = row
                    done += 1
            result = summarize(fields,plan)
            write_record(target/'results.json',dict(plan=plan,fields=fields,evidence=result))
