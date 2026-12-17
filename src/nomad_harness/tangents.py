"""Phase 5 T. Compare original and recovered proposals at identical review budgets."""
import json
from pathlib import Path
from statistics import mean

import numpy as np

from .data import GROUPS, MARKED, MANIFEST, _read_array, study_field
from .encoder import sha256
from .engine import root_for
from .proposals import propose
from .review import assign, targets
from .smoothing import write_record
from .supervision import lock_controller


def evaluate(root, data, directory, key, receipt):
    field = receipt['field']
    source = root/'review'/key
    sealed = source.with_suffix('.proposals.json')
    obj = root/'objects'/(receipt['score_hash']+'.npz')
    if sha256(obj)!=obj.stem or sha256(sealed)!=receipt['pool_hash']:
        raise ValueError('Changed parent input')
    original = json.loads(sealed.read_text())
    spec = MARKED[field]['image']
    pitch = spec['axis_i_step_nm']
    image = _read_array(data,spec,tuple(MANIFEST['shape_yx']))
    with np.load(obj,allow_pickle=False) as maps:
        trial = propose(image,maps[field],pitch,recover_tangents=True)
    if [p for p in trial['pool'] if 'orientation' not in p]!=original['pool']:
        raise ValueError('Original positions changed')
    additions = [p for p in trial['pool'] if 'orientation' in p]
    path = directory/key
    path.parent.mkdir(parents=True,exist_ok=True)
    proposals = path.with_suffix('.proposals.json')
    write_record(proposals,trial)
    digest = sha256(proposals)
    _,mask,_ = study_field(field,data)
    intervals,_,_,smooth = targets(image,mask,pitch)
    baseline = assign(original['worklists']['contrast'],intervals,pitch,smooth)
    if baseline != receipt['results']['contrast']:
        raise ValueError('Original assignments changed')
    points = trial['worklists']['contrast']
    changed = assign(points,intervals,pitch,smooth)
    if sha256(proposals)!=digest:
        raise ValueError('Changed worklist')
    record = dict(parent=sha256(source),proposals=digest,added=len(additions),
                  additional_ids=[[p['chain'],p['position']] for p in additions],
                  worklist=points,baseline=baseline['summary'],changed=changed)
    write_record(path,record)
    return record


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires development scores')
    data = Path(config['data_root'])
    directory = root/'tangents'
    directory.mkdir(exist_ok=True)
    with (root/'review'/'evaluation.lock').open('a+b') as lock:
        lock_controller(lock)
        traces = json.loads((root/'retrieval.json').read_text())
        strong, receipts, triggers = {}, {}, {}
        for key, record in traces.items():
            path = root/'review'/key
            if sha256(path)!=record['receipt_hash']:
                raise ValueError('Stale retrieval trace')
            info = receipts[key] = json.loads(path.read_text())
            search, fold, method, _ = key.split('/')
            field = info['field']
            if search==fold or MARKED[field]['group']!=fold:
                raise ValueError('Invalid development split')
            if not any(t['orders']['contrast']['Q10']=='tracing' for t in record['targets'].values()):
                continue
            if field not in strong:
                intervals = targets(*study_field(field,data))[0]
                strong[field] = {t['id'] for t in intervals[len(intervals)-len(intervals)//4:]}
            if any(x['interval'] in strong[field] for x in info['results']['contrast']['matches'][:10]):
                triggers.setdefault((search,method),[]).append(key)
        report = {}
        for (search,method), causes in sorted(triggers.items()):
            fields = {}
            for fold in sorted(set(GROUPS)-{search}):
                fields[fold] = {}
                for field in sorted(f for f,v in MARKED.items() if v['group']==fold):
                    key = f'{search}/{fold}/{method}/{field}.json'
                    print('Testing tensor orientation',key,flush=True)
                    fields[fold][field] = evaluate(root,data,directory,key,receipts[key])
            effects = {}
            for budget in ('Q5','Q10','Q20'):
                regions = {}
                for fold, rows in fields.items():
                    pairs = [(r['changed']['summary'][budget]['value'],r['baseline'][budget]['value'])
                             for r in rows.values()]
                    regions[fold] = None if any(None in p for p in pairs) else mean(a-b for a,b in pairs)
                effects[budget] = dict(regions=regions,mean=None if None in regions.values()
                                       else mean(regions.values()))
            report[search+'/'+method] = dict(triggers=causes,fields=fields,effects=effects)
        write_record(directory/'results.json',report)
