"""Recalibrate frozen grid interventions and seal label-free validation outputs."""
import json
from pathlib import Path
import time

import numpy as np

from . import grid_features, grid_interventions, proposals
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .encoder import cache_spec, open_cache, sha256
from .engine import root_for, verify_committed_artifacts
from .grid_evaluation import load_model
from .ledger import Ledger, canonical, digest_bytes
from .metrics import calibrate
from .progress import latest_event, progress
from .provenance import verify_runtime
from .smoothing import write_record


def source():
    return {name:sha256(path) for name,path in [
        ('inference',__file__),('proposals',proposals.__file__),
        ('projection',grid_features.__file__),('preparation',grid_interventions.__file__)]}


def partition(plan,fold,receipt):
    search = plan['search']
    if search not in GROUPS or set(plan['folds'])!=set(GROUPS)-{search} or fold not in plan['folds']:
        raise ValueError('Invalid grid split')
    train = sorted(f for f,v in MARKED.items() if v['group'] not in (search,fold))
    test = sorted(f for f,v in MARKED.items() if v['group']==fold)
    if (sorted(receipt['train_fields'])!=train or receipt['method']!=plan['parent']
            or receipt['fitted_state_hash']!=plan['parent_heads'][fold]
            or sorted(receipt['fields'])!=test or plan['folds'][fold]!=test):
        raise ValueError('Grid intervention would change a training or validation fold')
    return train,test


def grids(plan,action):
    if action not in plan['questions'] or not plan['questions'][action]:
        raise ValueError('Grid action has no triggering region')
    if action=='average':
        return ((0,grid_features.CORE),(plan['offset'],grid_features.CORE))
    if action=='overlap':
        return ((0,plan['stride']),)
    raise ValueError('Unregistered intervention')


def read_grid(config,directory,image,offset,stride):
    identity = config['encoder_identity']
    if offset==0 and stride==grid_features.CORE:
        tokens,meta = open_cache(config['encoder_cache'],image,identity)
        return tokens,meta['sha256']
    _,inputs = cache_spec(image,identity)
    inputs.update(translation=[offset,offset],stride=stride,implementation=sha256(grid_features.__file__))
    key = digest_bytes(canonical(inputs).encode())
    if not (directory/(key+'.json')).is_file():
        raise ValueError('Required frozen feature cache was not prepared')
    return grid_features.features(config,directory,image,{},offset,stride)


def predict(config,directory,image,pitch,model,plan,action):
    started,cpu = time.monotonic(),time.process_time()
    scores,sources = [],[]
    for offset,stride in grids(plan,action):
        tokens,digest = read_grid(config,directory,image,offset,stride)
        sources.append(digest)
        scores.append(grid_features.predict(model,image,pitch,tokens,offset,stride))
    score = scores[0] if len(scores)==1 else np.mean(scores,axis=0,dtype=np.float64).astype(np.float32)
    if score.shape!=image.shape or not np.isfinite(score).all() or np.ptp(score)==0:
        raise ValueError('Invalid frozen grid prediction')
    record = dict(features=sources,shape=list(score.shape),dtype=str(score.dtype),
                  score_bytes=digest_bytes(score.tobytes()),seconds=time.monotonic()-started,
                  cpu_seconds=time.process_time()-cpu)
    return score,record


def save_map(root,directory,field,score):
    pending = directory/(field+'.pending.npz')
    np.savez(pending,**{field:score})
    digest = sha256(pending)
    target = root/'objects'/(digest+'.npz')
    if target.exists():
        if sha256(target)!=digest:
            raise ValueError('Corrupt prior prediction')
        pending.unlink()
    else:
        pending.replace(target)
    return digest


def seal_fold(root,config,plan,action,fold,job,update):
    model,receipt = load_model(root,job)
    training,validation = partition(plan,fold,receipt)
    search = plan['search']
    directory = root/'grid-actions'/search/action/fold
    directory.mkdir(exist_ok=True,parents=True)
    path = directory/'outputs.json'
    if path.exists():
        return verify_fold(root,config,plan,action,fold,job)
    start,cpu = time.monotonic(),time.process_time()
    inputs = Path(config['data_root'])
    features = root/'grid'/'features'
    maps,masks,fit = {},{},{}
    for field in training:
        update('calibration on '+field)
        image,masks[field],pitch = study_field(field,inputs)
        maps[field],fit[field] = predict(config,features,image,pitch,model,plan,action)
    update('selecting a training threshold')
    threshold = calibrate(maps,masks,{f:MARKED[f]['group'] for f in training})
    del maps,masks
    outputs = {}
    for field in validation:
        update('predicting '+field)
        spec = MARKED[field]['image']
        image = _read_array(inputs,spec,tuple(MANIFEST['shape_yx']))
        pitch = spec['axis_i_step_nm']
        score,result = predict(config,features,image,pitch,model,plan,action)
        result['artifact'] = save_map(root,directory,field,score)
        proposal_path = directory/(field+'.proposals.json')
        update('sealing review positions for '+field)
        write_record(proposal_path,proposals.propose(image,score,pitch))
        result['proposals'] = sha256(proposal_path)
        outputs[field] = result
    result = dict(search=search,action=action,fold=fold,training=fit,fields=outputs,threshold=threshold,
                  source=source(),plan=digest_bytes(canonical(plan).encode()),parent=job['key'],
                  head=receipt['fitted_state_hash'],seconds=time.monotonic()-start,
                  cpu_seconds=time.process_time()-cpu)
    write_record(path,result)
    return result


def verified_score(root,field,row):
    digest = row['artifact']
    path = root/'objects'/(digest+'.npz')
    if len(digest)!=64 or any(c not in 'abcdef0123456789' for c in digest) or sha256(path)!=digest:
        raise ValueError('Invalid intervention artifact')
    with np.load(path,allow_pickle=False) as data:
        if data.files!=[field]:
            raise ValueError('Unexpected prediction keys')
        score = data[field]
    if (list(score.shape)!=list(MANIFEST['shape_yx']) or score.dtype!=np.float32
            or not np.isfinite(score).all() or digest_bytes(score.tobytes())!=row['score_bytes']):
        raise ValueError('Changed intervention predictions')
    return score


def verify_fold(root,config,plan,action,fold,job,sources=None):
    directory = root/'grid-actions'/plan['search']/action/fold
    result = json.loads((directory/'outputs.json').read_text())
    training,validation = partition(plan,fold,json.loads(job['receipt']))
    if (result['plan']!=digest_bytes(canonical(plan).encode()) or result['search']!=plan['search']
            or result['source']!=source() or result['action']!=action or result['fold']!=fold
            or result['parent']!=job['key'] or result['head']!=plan['parent_heads'][fold]
            or sorted(result['training'])!=training or sorted(result['fields'])!=validation
            or not np.isfinite(result['threshold'])):
        raise ValueError('Invalid intervention metadata')
    sources = {} if sources is None else sources
    for f,row in {**result['training'],**result['fields']}.items():
        if (action,f) not in sources:
            image = _read_array(Path(config['data_root']),MARKED[f]['image'],tuple(MANIFEST['shape_yx']))
            sources[action,f] = [read_grid(config,root/'grid'/'features',image,*pair)[1]
                                 for pair in grids(plan,action)]
        if row['features']!=sources[action,f]:
            raise ValueError('Changed intervention features')
        if f in validation:
            verified_score(root,f,row)
            if sha256(directory/(f+'.proposals.json'))!=row['proposals']:
                raise ValueError('Changed review proposals')
    return result


def inputs(root,ledger):
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires a development run')
    verify_runtime(config['runtime'])
    verify_committed_artifacts(ledger)
    event = latest_event(root/'operations'/'grid-prepare.jsonl')
    if not event or event['status']!='complete':
        raise ValueError('Prepare the authorized grid features first')
    plans = grid_interventions.plans(root,ledger)
    if plans!=json.loads((root/'grid-actions'/'plan.json').read_text()):
        raise ValueError('Changed grid intervention plan')
    rows = {(r['search'],r['fold'],r['method']):r for r in ledger.rows('inner') if r['state']=='committed'}
    return config,plans,rows


def infer(study_id):
    root = root_for(study_id)
    ledger = Ledger(root/'ledger.sqlite')
    try:
        config,plans,rows = inputs(root,ledger)
    finally:
        ledger.close()
    work = [(p,a,f) for p in plans for a in p['questions'] for f in p['folds']]
    with progress(root,'grid-infer','Calibrating and sealing grid predictions',len(work)) as update:
        for i,(plan,action,fold) in enumerate(work):
            s = plan['search']
            prefix = f'{s} sealed, {action} / {fold}, '
            seal_fold(root,config,plan,action,fold,rows[s,fold,plan['parent']],
                      lambda message:update(i,prefix+message))
