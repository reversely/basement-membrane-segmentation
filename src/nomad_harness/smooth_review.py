"""Recover the review evidence missing from the calibration-only smoothing analysis."""
import gzip
import json
from pathlib import Path
import time

import numpy as np

from . import map_evidence, proposals, review, review_policy, smoothing
from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .encoder import sha256
from .engine import root_for, verify_committed_artifacts
from .evidence import reference
from .ledger import Ledger, digest_bytes
from .metrics import binary_metrics
from .progress import progress
from .provenance import verify_runtime
from .smoothing import write_record


def inputs(root,ledger):
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires precomputed development maps')
    verify_runtime(config['runtime'])
    verify_committed_artifacts(ledger)
    rows = {r['key']:r for r in ledger.rows('inner') if r['state']=='committed'}
    reports = {}
    for search in GROUPS:
        for parent in ('W','W+E'):
            path = root/'smoothing'/search/parent/'comparison.json'
            data = json.loads(path.read_text())
            if (data['search']!=search or data['parent']!=parent
                    or set(data['fields'])!=set(GROUPS)-{search}
                    or set(data['scales'])!={str(s) for s in smoothing.SCALES}
                    or data['implementation']!=sha256(smoothing.__file__)):
                raise ValueError('Invalid smoothing report or partition')
            for fold,items in data['fields'].items():
                job = rows[f'inner/{search}/{fold}/{parent}/0']
                if (set(items)!={f for f,v in MARKED.items() if v['group']==fold}
                        or job['artifact_hash']!=data['sources'][fold]['score']):
                    raise ValueError('Changed smoothing input')
            for scale,record in data['scales'].items():
                if smoothing.paired_profiles(data['fields'],path.parent,scale)!=record['smoothing']:
                    raise ValueError('Changed placement input')
            reports[search,parent] = data,sha256(path)
    return config,reports


def registered(source):
    return dict(smoothing=source,review=sha256(__file__),proposals=sha256(proposals.__file__),
                diagnosis=sha256(review_policy.__file__),metrics=map_evidence.source())


def inspect_field(root,config,report,source,fold,field,scale,traces,directory):
    start,cpu = time.monotonic(),time.process_time()
    search,parent = report['search'],report['parent']
    key = f'{search}/{fold}/{parent}/{field}.json'
    original = root/'review'/key
    before = json.loads(original.read_text())
    trace = traces[key]
    score_hash = report['sources'][fold]['score']
    if (trace['receipt_hash']!=sha256(original) or before['score_hash']!=score_hash
            or before['pool_hash']!=sha256(original.with_suffix('.proposals.json'))):
        raise ValueError('Changed review baseline')
    spec = MARKED[field]['image']
    pitch = spec['axis_i_step_nm']
    data = Path(config['data_root'])
    image = _read_array(data,spec,tuple(MANIFEST['shape_yx']))
    with np.load(root/'objects'/(score_hash+'.npz'),allow_pickle=False) as obj:
        smoothed = smoothing.smooth(obj[field],pitch,int(scale))
    proposed = proposals.propose(image,smoothed,pitch)
    sealed = directory/(field+'.proposals.json')
    write_record(sealed,proposed)
    pool_hash = sha256(sealed)
    _,truth,_ = study_field(field,data)
    threshold = report['fields'][fold][field][scale]['threshold']
    metrics = binary_metrics(smoothed>=threshold,truth)
    if any(report['fields'][fold][field][scale][k]!=v for k,v in metrics.items()):
        raise ValueError('Changed smoothed mask')
    targets = review.targets(image,truth,pitch)
    work = map_evidence.review_results(smoothed,pitch,targets,proposed)
    if pool_hash!=sha256(sealed):
        raise ValueError('Changed proposals')
    summary = {mode:v['summary'] for mode,v in work['results'].items()}
    digest = map_evidence.save_details(directory/(field+'.json.gz'),work)
    return dict(source=registered(source),field=field,scale=scale,fold=fold,search=search,parent=parent,
                review=trace['receipt_hash'],before=before['results']['contrast']['summary'],
                after=summary['contrast'],orders=summary,changes=map_evidence.paired_review(work,trace),
                details=digest,proposals=pool_hash,score=digest_bytes(smoothed.tobytes()),
                seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)


def check(root,item,report,source,fold,field,scale,traces,directory):
    key = f"{report['search']}/{fold}/{report['parent']}/{field}.json"
    path = root/'review'/key
    with gzip.open(directory/(field+'.json.gz'),'rt') as stream:
        details = json.load(stream)
    if (item['source']!=registered(source) or item['scale']!=scale or item['field']!=field
            or item['fold']!=fold or item['search']!=report['search'] or item['parent']!=report['parent']
            or item['proposals']!=sha256(directory/(field+'.proposals.json'))
            or item['details']!=sha256(directory/(field+'.json.gz')) or item['review']!=sha256(path)
            or item['review']!=traces[key]['receipt_hash']
            or item['before']!=json.loads(path.read_text())['results']['contrast']['summary']
            or item['changes']!=map_evidence.paired_review(details,traces[key])
            or item['orders']!={k:v['summary'] for k,v in details['results'].items()}
            or item['orders']['contrast']!=item['after']):
        raise ValueError('Smoothing review evidence changed')


def summarize(fields,geometry):
    if set(fields)!=set(geometry) or len(fields)!=len(GROUPS)-1:
        raise ValueError('Incomplete smoothing review partition')
    regions = {}
    for fold,records in fields.items():
        if set(records)!={f for f,v in MARKED.items() if v['group']==fold}:
            raise ValueError('Invalid validation images')
        regions[fold] = review_policy.diagnose(list(records.values()),geometry[fold])
    actions = {a:sorted(f for f,r in regions.items() if a in r['actions']) for a in ('M','V','T','search')}
    return dict(regions=regions,actions=actions,mean=map_evidence.aggregate(v['changes'] for v in regions.values()))


def measure_placement(root,config,report,fold,field,scale,directory):
    """Use the original scores only at samples admitted by the smoothed search response."""
    data = Path(config['data_root'])
    spec = MARKED[field]['image']
    image = _read_array(data,spec,tuple(MANIFEST['shape_yx']))
    pitch = spec['axis_i_step_nm']
    source = report['sources'][fold]['score']
    with np.load(root/'objects'/(source+'.npz'),allow_pickle=False) as obj:
        raw = obj[field]
    search = smoothing.smooth(raw,pitch,int(scale))
    placed = proposals.propose(image,search,pitch,placement=raw)
    path = directory/(field+'.placement.proposals.json')
    write_record(path,placed)
    bound = sha256(path)
    _,truth,_ = study_field(field,data)
    ref = reference(image,truth,pitch)
    original = report['fields'][fold][field]
    measurements,sites = smoothing.measure(search,truth,ref,original[scale]['threshold'],placement=raw)
    smoothing.check_invariants(original[scale],measurements)
    parent_path = root/'smoothing'/report['search']/report['parent']/(field+'.json.gz')
    with gzip.open(parent_path,'rt') as stream:
        previous = json.load(stream)
    if [x['reached'] for x in previous[scale]]!=[x['reached'] for x in sites]:
        raise ValueError('Placement changed admitted sites')
    paired = {k:smoothing.shared_errors(sites,previous[k]) for k in (scale,'raw')}
    work = map_evidence.review_results(search,pitch,review.targets(image,truth,pitch),placed)
    digest = map_evidence.save_details(directory/(field+'.placement.json.gz'),dict(work=work,sites=sites))
    if bound!=sha256(path):
        raise ValueError('Placement proposals changed')
    return dict(metrics=measurements,paired=paired,work=work['results']['contrast']['summary'],
                details=digest,proposals=bound)


def placement_effects(items,fields,scale):
    result = {}
    for baseline in (scale,'raw'):
        regions = {}
        for fold,records in items.items():
            rows = []
            for f,value in records.items():
                before = fields[fold][f]['after' if baseline==scale else 'before']
                rows.append(dict(Err=value['paired'][baseline]['Err'],
                                 displacement_nm=value['paired'][baseline]['displacement_nm'],
                                 Q10=map_evidence.difference(value['work']['Q10']['value'],before['Q10']['value'])))
            regions[fold] = map_evidence.aggregate(rows)
        result[baseline] = dict(regions=regions,mean=map_evidence.aggregate(regions.values()))
    return result


def run_all(root,config,reports,update=None):
    traces = json.loads((root/'retrieval.json').read_text())
    done,summaries = 0,{}
    for (search,parent),(report,source) in reports.items():
        for scale,record in report['scales'].items():
            directory = root/'smooth-review'/search/parent/scale
            if update:
                directory.mkdir(exist_ok=True,parents=True)
            fields = {}
            for fold,region in report['fields'].items():
                fields[fold] = {}
                for field in region:
                    path = directory/(field+'.json')
                    if update:
                        update(done,f'{search} sealed, {parent} at {scale} nm on {field}')
                        if not path.is_file():
                            write_record(path,inspect_field(root,config,report,source,fold,field,
                                                            scale,traces,directory))
                    item = json.loads(path.read_text())
                    check(root,item,report,source,fold,field,scale,traces,directory)
                    fields[fold][field] = item
                    done += 1
            result = summarize(fields,record['smoothing']['regions'])
            if result['actions']['M']:
                placed = {}
                for fold,region in fields.items():
                    placed[fold] = {}
                    for field in region:
                        path = directory/(field+'.placement.json')
                        if update and not path.exists():
                            update(done,f'{search} sealed, checking placement on {field}')
                            write_record(path,measure_placement(root,config,report,fold,field,scale,directory))
                        row = json.loads(path.read_text())
                        smoothing.check_invariants(report['fields'][fold][field][scale],row['metrics'])
                        if (row['details']!=sha256(directory/(field+'.placement.json.gz')) or
                                row['proposals']!=sha256(directory/(field+'.placement.proposals.json'))):
                            raise ValueError('Changed placement evidence')
                        placed[fold][field] = row
                result['placement'] = dict(fields=placed,comparisons=placement_effects(placed,fields,scale))
            payload = dict(search=search,parent=parent,scale=scale,fields=fields,summary=result)
            path = directory/'results.json'
            if update and not path.is_file():
                write_record(path,payload)
            if payload!=json.loads(path.read_text()):
                raise ValueError('Smoothing review replay mismatch')
            summaries[f'{search}/{parent}/{scale}'] = dict(actions=result['actions'],mean=result['mean'])
    return summaries


def replay(root,ledger):
    if not (root/'smooth-review').exists():
        return True,{}
    config,reports = inputs(root,ledger)
    if any(not (root/'smooth-review'/s/m/scale/'results.json').exists()
           for (s,m),(report,_) in reports.items() for scale in report['scales']):
        return False,{}
    return True,run_all(root,config,reports)


def investigate(study_id):
    root = root_for(study_id)
    ledger = Ledger(root/'ledger.sqlite')
    try:
        config,reports = inputs(root,ledger)
    finally:
        ledger.close()
    count = sum(len(fields)*len(r['scales']) for r,_ in reports.values() for fields in r['fields'].values())
    with progress(root,'smooth-review','Measuring retrieval after smoothing',count) as update:
        run_all(root,config,reports,update)
