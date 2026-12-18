"""Second-draw verification of the leading real development method in each search."""
import json
import os
from pathlib import Path
from statistics import mean

import numpy as np

from .data import GROUPS, MARKED, MANIFEST, _read_array
from .encoder import open_cache, predict_from_tokens, sha256
from .engine import _phase, root_for, verify_committed_artifacts
from .ledger import Ledger, canonical, digest_bytes
from .methods import predict
from .model_state import load_fitted
from .provenance import verify_runtime
from .smoothing import write_record
from .supervision import lock_controller, stop_stale_worker


def winner(scores):
    if 'W' not in scores or not all(np.isfinite(v) for v in scores.values()):
        raise ValueError('Missing reference or nonfinite score')
    return min(scores,key=lambda m:(-scores[m],m!='W',m))


def validated_arm(rows, search, method):
    expected = set(GROUPS)-{search}
    jobs = [r for r in rows if r['method']==method and r['search']==search]
    if len(jobs)!=len(expected) or {r['fold'] for r in jobs}!=expected:
        raise ValueError('Incomplete development folds')
    result = {}
    for job in jobs:
        if job['state']!='committed':
            raise ValueError('Uncommitted development evidence')
        receipt = json.loads(job['receipt'])
        fold = job['fold']
        fields = {k for k,v in MARKED.items() if v['group']==fold}
        training = {k for k,v in MARKED.items() if v['group'] not in (search,fold)}
        if (set(receipt['fields'])!=fields or set(receipt['training_coordinates'])!=training
                or receipt['method']!=method or receipt['fold']!=fold):
            raise ValueError('Invalid partition or method')
        result[fold] = dict(dice=mean(m['dice'] for m in receipt['fields'].values()),
                            coordinates=digest_bytes(canonical(receipt['training_coordinates']).encode()),
                            parent=job['artifact_hash'],head=receipt['fitted_state_hash'])
    return result


def plan(ledger,root,config,search):
    rows = ledger.rows('inner')
    arms = {m:validated_arm(rows,search,m) for m in config['methods']}
    for fold in arms['W']:
        if len({r[fold]['coordinates'] for r in arms.values()})!=1:
            raise ValueError('Mismatched first draw')
    scores = {m:mean(f['dice'] for f in records.values()) for m,records in arms.items()}
    sources = {}
    for name in ('mechanisms','controls','sampling'):
        source = root/name/(search+'.json')
        data = json.loads(source.read_text())
        if data['search']!=search:
            raise ValueError('Foreign evidence')
        sources[name] = sha256(source)
        if name=='mechanisms' and any(a['recurring'] for a in data['evidence'].values()):
            raise ValueError('Unresolved recurring mechanism')
        if name=='controls' and data['alignment']['recurring']:
            raise ValueError('Alignment follow-up pending')
        if name=='sampling' and any(v['eligible_for_refit'] for v in data['effects'].values()):
            raise ValueError('Sampling follow-up pending')
    for method in ('W','W+E'):
        path = root/'smoothing'/search/method/'comparison.json'
        data = json.loads(path.read_text())
        sources[method] = sha256(path)
        if (data['search']!=search or data['parent']!=method or set(data['fields'])!=set(arms[method])
                or any(v['score']!=arms[method][f]['parent'] for f,v in data['sources'].items())):
            raise ValueError('Invalid smoothed comparison')
        for scale in data['scales']:
            scores[f'{method}-smooth{scale}'] = mean(mean(x[scale]['dice'] for x in fs.values())
                                                    for fs in data['fields'].values())
    candidate = winner(scores)
    if candidate not in arms:
        raise ValueError('Smoothed winner requires transformed confirmation')
    return dict(search=search,method=candidate,means=scores,arms=arms,evidence=sources,
                implementation=sha256(__file__),seed_offset=10000)


def replay_head(root, config, search, plan):
    fold = sorted(plan['arms']['W'])[0]
    method = plan['method']
    record = plan['arms'][method][fold]
    field = next(f for f,v in MARKED.items() if v['group']==fold)
    spec = MARKED[field]['image']
    image = _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx']))
    fitted = load_fitted(root/'objects'/(record['head']+'.npz'),'study')
    pitch = spec['axis_i_step_nm']
    if 'E' in method:
        tokens,_ = open_cache(config['encoder_cache'],image,config['encoder_identity'])
        restored = predict_from_tokens(tokens,image,pitch,fitted)
    else:
        restored = predict(image,pitch,fitted,'study')
    with np.load(root/'objects'/(record['parent']+'.npz'),allow_pickle=False) as maps:
        if not np.array_equal(maps[field],restored):
            raise ValueError('Head replay mismatch')
    return field


def decision(ledger, brief):
    search,method = brief['search'],brief['method']
    if method=='W':
        return dict(selected='W',reason='Reference led initial comparison',regions={})
    rows = ledger.rows('confirmation')
    arms = {m:validated_arm(rows,search,m) for m in ('W',method)}
    effects = {}
    for fold,ref in arms['W'].items():
        contender = arms[method][fold]
        if (ref['coordinates']!=contender['coordinates']
                or ref['coordinates']==brief['arms']['W'][fold]['coordinates']):
            raise ValueError('Second draw is unchanged or mismatched')
        effects[fold] = contender['dice']-ref['dice']
    gain = mean(effects.values())
    return dict(selected=method if gain>0 else 'W',regions=effects,mean=gain,
                reason='Positive second draw' if gain>0 else 'Sampling sensitivity')


def confirm(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires development evidence')
    verify_runtime(config['runtime'])
    directory = root/'confirmation'
    directory.mkdir(exist_ok=True)
    with (root/'controller.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            ledger.init(study_id,config)
            verify_committed_artifacts(ledger)
            plans = [plan(ledger,root,config,s) for s in GROUPS]
            needed = 2*(len(GROUPS)-1)*sum(p['method']!='W' for p in plans)
            protected = (len(config['methods'])+1)*len(GROUPS)
            if len(ledger.rows())-len(ledger.rows('confirmation'))+needed+protected>config['max_successful_fits']:
                raise ValueError('Insufficient protected budget')
            for p in plans:
                path = directory/(p['search']+'.plan.json')
                if path.exists() and json.loads(path.read_text())!=p:
                    raise ValueError('Changed confirmation inputs')
                if not path.exists():
                    write_record(path,p)
            stale = root/'worker.pid'
            if stale.exists():
                stop_stale_worker(root,int(stale.read_text()))
                stale.unlink()
            for old in ledger.rows('confirmation'):
                if old['state']=='leased':
                    ledger.fail(old['key'],old['token'],'Controller recovery',config['max_attempts_per_job'])
            for p in plans:
                print(p['search'],p['method'],p['means'],flush=True)
                if p['method']!='W':
                    for fold in sorted(p['arms']['W']):
                        for m in ('W',p['method']):
                            ledger.enqueue('confirmation',p['search'],fold,m,p['seed_offset'])
            if len(ledger.rows('confirmation'))!=needed:
                raise ValueError('Foreign confirmation jobs')
            ledger.set_state('running','Second-draw confirmation. Outer groups remain sealed.')
            (root/'controller.pid').write_text(str(os.getpid()))
            try:
                with (root/'supervisor.log').open('a',buffering=1) as log:
                    if not _phase(ledger,'confirmation',root,config,log):
                        return
                verify_committed_artifacts(ledger)
                results = {}
                for p in plans:
                    field = replay_head(root,config,p['search'],p)
                    results[p['search']] = {**decision(ledger,p), 'replayed_field':field,
                                            'challenger':p['method']}
                write_record(directory/'results.json',results)
                ledger.set_state('complete','Second draw verified. No outer selection released.')
                print(results,flush=True)
            except Exception as exc:
                ledger.set_state('blocked',str(exc))
                raise
            finally:
                (root/'controller.pid').unlink(missing_ok=True)
        finally:
            ledger.close()
