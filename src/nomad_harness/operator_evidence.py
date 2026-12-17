"""Independent verification of all arms in an accepted implementation comparison."""
from pathlib import Path
import json
import time

import numpy as np

from . import map_evidence, role_dispatch, role_numeric
from .data import MARKED, MANIFEST, _read_array, study_field
from .encoder import sha256
from .engine import root_for
from .evidence import reference
from .ledger import Ledger
from .progress import progress
from .proposals import propose
from .research import ResearchStore, digest
from .smoothing import write_record


def accepted_outputs(store,storage,binding,brief,parent):
    rows = role_dispatch.bound_jobs(store,binding,brief)
    if any(row['state']!='committed' for row in rows):
        raise ValueError('All splits and both implementations must finish before scoring')
    events = {}
    for event in store.db.execute("SELECT payload FROM history WHERE search=? AND kind='fit_committed'",
                                  (binding['scope'],)):
        record = json.loads(event['payload'])
        if record['job'] in events:
            raise ValueError('Duplicate fit commit')
        events[record['job']] = record['receipt']
    records = {}
    for row in rows:
        fold = binding['splits'][row['split']]
        job = row['id']
        parts = role_dispatch.read_parts(store,job)
        fields = sorted(f for f,v in MARKED.items() if v['group']==fold)
        if set(parts)!={'fit',*fields} or digest(parts)!=events.get(job):
            raise ValueError('Incomplete or altered fit results')
        role_dispatch.validate_parts(storage,parts,store.fit_source(job),row['arm'],binding['search'],
                                     fold,parent[fold]['coordinates'])
        records.setdefault(fold,{})[row['arm']] = dict(job=job,revision=row['revision'],parts=parts)
    return records


def read_output(storage,item):
    return role_numeric.array(storage/'objects'/(item['score']+'.npy'),role_numeric.SHAPE,np.float32)


def seal_worklists(storage,config,records,update):
    directory = storage/'worklists'
    directory.mkdir(exist_ok=True)
    index = {}
    count = 0
    for fold,arms in sorted(records.items()):
        for method,row in sorted(arms.items()):
            for field,item in row['parts'].items():
                if field=='fit':
                    continue
                update(count,f'{method}, ordering proposals on {field}')
                key = method+'/'+field
                path = directory/(key+'.json')
                path.parent.mkdir(exist_ok=True)
                spec = MARKED[field]['image']
                image = _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx']))
                pool = propose(image,read_output(storage,item),spec['axis_i_step_nm'])
                if path.exists():
                    if json.loads(path.read_text())!=pool:
                        raise ValueError('Changed sealed worklist')
                else:
                    write_record(path,pool)
                index[key] = dict(pool_hash=sha256(path),score=item['score'],producer=digest(row),fold=fold)
                count += 1
    path = directory/'index.json'
    if path.exists() and json.loads(path.read_text())!=index:
        raise ValueError('Changed worklist index')
    write_record(path,index)
    return index


def reproduction(root,job,storage,arm,field,score):
    """Audit on a separate path. Neither archived map nor fixed metric enters evaluation."""
    receipt = json.loads(job['receipt'])
    fitted = arm['parts']['fit']
    if digest(receipt['training_coordinates'])!=fitted['coordinates']:
        raise ValueError('Independent fit used a different sample')
    received = role_numeric.array(storage/'objects'/(arm['parts'][field]['mask']+'.npy'),
                                  role_numeric.SHAPE,np.bool_)
    with np.load(root/'objects'/(job['artifact_hash']+'.npz'),allow_pickle=False) as archive:
        original = archive[field]
    return dict(archive=job['artifact_hash'],reference_state=receipt['fitted_state_hash'],
                identical_state=receipt['fitted_state_hash']==fitted['fit'],
                threshold_difference=fitted['threshold']-receipt['threshold'],
                score_max_abs=float(np.max(np.abs(score-original))),
                changed_pixels=int(np.sum(received!=(original>=receipt['threshold']))))


def evaluate(root,storage,config,binding,brief,arms,jobs,fold,field,index,path):
    start,cpu = time.monotonic(),time.process_time()
    s = binding['search']
    parent = brief['contract']['parent_operator']
    local,control = brief['arms']
    thresholds,scores,pools,parents = {},{},{},{}
    for method,arm in arms.items():
        item = arm['parts'][field]
        key = method+'/'+field
        pool = storage/'worklists'/(key+'.json')
        if index[key]!=dict(pool_hash=sha256(pool),score=item['score'],producer=digest(arm),fold=fold):
            raise ValueError('Unverified validation proposals')
        scores[method] = read_output(storage,item)
        thresholds[method] = arm['parts']['fit']['threshold']
        pools[method] = json.loads(pool.read_text())
        parents[method] = digest(arm)
    job = jobs[fold,parent]
    parent_review = root/'review'/s/fold/parent/(field+'.json')
    previous = json.loads(parent_review.read_text())
    pool = parent_review.with_suffix('.proposals.json')
    if previous['score_hash']!=job['artifact_hash'] or previous['pool_hash']!=sha256(pool):
        raise ValueError('Changed parent worklist')
    with np.load(root/'objects'/(job['artifact_hash']+'.npz'),allow_pickle=False) as archive:
        scores[parent] = archive[field]
    thresholds[parent] = json.loads(job['receipt'])['threshold']
    pools[parent] = json.loads(pool.read_text())
    parents[parent] = job['artifact_hash']
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    assessment = map_evidence.inspect_maps(image,truth,ref,scores,thresholds,pools,local,[control,parent],
                                           path.with_suffix('.json.gz'))
    audit = {m:reproduction(root,jobs[fold,m],storage,arm,field,scores[m]) for m,arm in arms.items()}
    return dict(search=s,fold=fold,field=field,inputs=parents,assessment=assessment,reproduction=audit,
                implementation=sha256(__file__),source=map_evidence.source(),seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu)


def summarize(fields,search,brief):
    local,control = brief['arms']
    parent = brief['contract']['parent_operator']
    effects = map_evidence.summarize(fields,search,local,[control,parent],parent=parent)
    audits = [x for rows in fields.values() for r in rows.values() for x in r['reproduction'].values()]
    return dict(effects=effects,images=len(audits),identical_scores=sum(v['score_max_abs']==0 for v in audits),
                identical_thresholds=sum(v['threshold_difference']==0 for v in audits),
                maximum_score_difference=max(v['score_max_abs'] for v in audits),
                changed_binary_pixels=sum(v['changed_pixels'] for v in audits))


def collect(root,storage,config,binding,brief,records,index,update=None):
    s = binding['search']
    ledger = Ledger(root/'ledger.sqlite')
    try:
        jobs = {(r['fold'],r['method']):r for phase in ('inner','adaptive') for r in ledger.rows(phase)
                if r['search']==s and r['state']=='committed'}
    finally:
        ledger.close()
    fields,done = {},0
    directory = storage/'evaluation'
    if update:
        directory.mkdir(exist_ok=True)
    for fold,arms in sorted(records.items()):
        rows = fields[fold] = {}
        for field in sorted(f for f,v in MARKED.items() if v['group']==fold):
            path = directory/(field+'.json')
            if update:
                update(done,'Scoring matched predictions on '+field)
                if not path.exists():
                    write_record(path,evaluate(root,storage,config,binding,brief,arms,jobs,fold,field,index,path))
            item = json.loads(path.read_text())
            if (item['field']!=field or item['fold']!=fold or item['search']!=s
                    or item['source']!=map_evidence.source() or item['implementation']!=sha256(__file__)
                    or sha256(path.with_suffix('.json.gz'))!=item['assessment']['details']):
                raise ValueError('Changed operator evidence')
            for m,arm in arms.items():
                row = arm['parts'][field]
                key = m+'/'+field
                if (digest(arm)!=item['inputs'][m] or index[key]['pool_hash']!=sha256(storage/'worklists'/(key+'.json'))
                        or index[key]['score']!=row['score'] or index[key]['producer']!=digest(arm)
                        or index[key]['fold']!=fold):
                    raise ValueError('Changed isolated score or review input')
                if item['reproduction'][m]!=reproduction(root,jobs[fold,m],storage,arm,field,read_output(storage,row)):
                    raise ValueError('Changed reproduction report')
            rows[field] = item
            done += 1
    summary = summarize(fields,s,brief)
    report = dict(binding=binding,records=records,worklists=index,fields=fields,summary=summary)
    path = directory/'results.json'
    if update and not path.exists():
        write_record(path,report)
    if report!=json.loads(path.read_text()):
        raise ValueError('Changed evaluation summary')
    return report


def run(study_id,search,replay=False):
    root = root_for(study_id)
    config,binding,brief,parent = role_dispatch.inputs(root,search)
    storage = root/'verification'/search
    store = ResearchStore(root/'research.sqlite')
    try:
        records = accepted_outputs(store,storage,binding,brief,parent)
        n = sum(v['group']!=search for v in MARKED.values())
        if replay:
            index = json.loads((storage/'worklists'/'index.json').read_text())
            report = collect(root,storage,config,binding,brief,records,index)
        else:
            with progress(root,'operator-review','Sealing review lists from isolated predictions',n*len(brief['arms'])) as update:
                index = seal_worklists(storage,config,records,update)
            with progress(root,'operator-score','Checking segmentation and review reproducibility',n) as update:
                report = collect(root,storage,config,binding,brief,records,index,update)
        event = dict(brief=binding['id'],digest=digest(report),summary=report['summary'])
        stored = [json.loads(r[0]) for r in store.db.execute(
            "SELECT payload FROM history WHERE search=? AND kind='operator_measured'",(binding['scope'],))]
        if not replay and not stored:
            with store.db:
                store.record(binding['scope'],'operator_measured',event)
        elif stored!=[event]:
            raise ValueError('Measurement history mismatch')
        print(json.dumps({k:v for k,v in report['summary'].items() if k!='effects'}),flush=True)
        return report
    finally:
        store.close()
