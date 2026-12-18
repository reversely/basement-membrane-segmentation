"""Phase 5 G. Compare frozen predictions within fixed seams and common interiors."""
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
from scipy import ndimage as ndi

from . import grid_features, grid_plan
from .data import GROUPS, MARKED, MANIFEST, _read_array, study_field
from .encoder import cache_spec, open_cache, sha256
from .engine import root_for, verify_committed_artifacts
from .evidence import area_cutoff, reference, selection_weights
from .geometry import comparison, routes
from .ledger import Ledger, canonical, digest_bytes
from .mechanisms import corridors
from .metrics import binary_metrics
from .model_state import load_fitted
from .progress import latest_event, progress
from .provenance import verify_runtime
from .smoothing import write_record


def partition(ref,shape):
    seam = grid_features.seam_mask(shape)
    triples,ids = [],[]
    for chain,path in enumerate(ref['paths']):
        for number,triple in enumerate(routes([path],ref['pitch'],shape=shape)):
            triples.append(triple)
            ids.append(f'route:{chain}:1000:0:{number}')
    points = np.asarray(triples,dtype=float).reshape(-1,3,101,2)
    # Include the entire bilinear footprint of each central-half pair of routes.
    middle = points[:,:2,25:76]
    touched = ndi.map_coordinates(seam.astype(float),middle.reshape(-1,2).T,order=1,
                                  mode='nearest').reshape(len(points),2,51)
    return dict(seam=seam,route_seam=(touched>0).any(axis=(1,2)),points=points,ids=ids)


def evaluate_map(score,threshold,truth,ref,zones):
    cutoff,tie = area_cutoff(score,.02)
    weights = selection_weights(score,cutoff,tie)
    peak,_,_ = corridors(score,ref)
    preference,_ = comparison(score,zones['points']) if zones['ids'] else (np.empty(0),None)
    selected = score>=threshold
    site_seam = zones['seam'][tuple(ref['centres'].astype(int).T)]
    record = {}
    for name in ('whole','seam','interior'):
        def subset(mask):
            return np.ones_like(mask) if name=='whole' else (mask if name=='seam' else ~mask)
        area = subset(zones['seam'])
        skeleton = ref['skeleton'] & area
        low = (ref['strata']=='low') & subset(site_seam)
        eligible = subset(zones['route_seam'])
        record[name] = dict(binary_metrics(selected[area],truth[area]),
                            pixels=int(area.sum()),skeleton=int(skeleton.sum()),
                            R=float(weights[skeleton].mean()) if skeleton.any() else None,
                            sites=int(low.sum()),F=float((peak[low]>cutoff).mean()) if low.any() else None,
                            routes=int(eligible.sum()),P=float(preference[eligible].mean()) if eligible.any() else None)
    record['choices'] = preference.tolist()
    return record


def pairing(fields,a,b):
    result = {}
    for part in ('whole','interior','seam'):
        result[part] = {}
        for metric in ('dice','precision','recall','R','F','P'):
            pairs = [(v['scores'][a][part][metric],v['scores'][b][part][metric]) for v in fields.values()]
            result[part][metric] = None if any(None in p for p in pairs) else mean(x-y for x,y in pairs)
    return result


def follow_up(original,half,whole,half_seam,whole_seam):
    actions = []
    if None not in (original,half,whole) and original*half<0 and original*whole>0:
        actions.append('average')
    if None not in (half_seam,whole_seam) and half_seam<0 and whole_seam<0:
        actions.append('overlap')
    return actions


def summarize(fields,search):
    if set(fields)!=set(GROUPS)-{search}:
        raise ValueError('Incomplete grid regions')
    regions = {}
    actions = {'average':[],'overlap':[]}
    half,whole = (str(n) for n in grid_features.OFFSETS)
    for fold,records in sorted(fields.items()):
        if set(records)!={f for f,v in MARKED.items() if v['group']==fold}:
            raise ValueError('Incomplete grid fields')
        comparisons = {}
        for m in ('W+E','E'):
            for variant in (m,m+'@'+half,m+'@'+whole):
                comparisons[variant+' vs W'] = pairing(records,variant,'W')
                if variant!=m:
                    comparisons[variant+' vs '+m] = pairing(records,variant,m)
        baseline = comparisons['W+E vs W']['interior']['P']
        interior = [comparisons[f'W+E@{n} vs W']['interior']['P'] for n in (half,whole)]
        seam = [comparisons[f'W+E@{n} vs W+E']['seam']['P'] for n in (half,whole)]
        todo = follow_up(baseline,*interior,*seam)
        regions[fold] = dict(comparisons=comparisons,actions=todo)
        for name in todo:
            actions[name].append(fold)
    return dict(regions=regions,actions=actions)


def load_model(root, job):
    receipt = json.loads(job['receipt'])
    path = root/'objects'/(receipt['fitted_state_hash']+'.npz')
    if sha256(path)!=path.stem:
        raise ValueError('Changed fitted state')
    model = load_fitted(path,'study')
    if model.method!=job['method']:
        raise ValueError('Foreign model')
    return model,receipt


def analyze_field(root, config, field, jobs, expected):
    start,cpu = time.monotonic(),time.process_time()
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    zones = partition(ref,image.shape)
    base,meta = open_cache(config['encoder_cache'],image,config['encoder_identity'])
    arrays = {0:base}
    digests = {'0':meta['sha256']}
    for offset in grid_features.OFFSETS:
        arrays[offset],digests[str(offset)] = grid_features.features(config,root/'grid'/'features',image,{},offset)
    scores,heads = {},{}
    for method in ('W','W+E','E'):
        job = jobs[method]
        if job['artifact_hash']!=expected[method]['score']:
            raise ValueError('Unbound grid scores')
        with np.load(root/'objects'/(job['artifact_hash']+'.npz'),allow_pickle=False) as archive:
            original = archive[field]
        model,receipt = load_model(root,job)
        heads[method] = receipt['fitted_state_hash']
        for offset,tokens in arrays.items():
            if method=='W' and offset:
                continue
            score = original if method=='W' else grid_features.predict(model,image,pitch,tokens,offset)
            if offset==0 and not np.array_equal(score,original):
                raise ValueError('Original grid did not reproduce the original map exactly')
            name = method if offset==0 else f'{method}@{offset}'
            item = scores[name] = evaluate_map(score,receipt['threshold'],truth,ref,zones)
            if offset==0:
                if any(item['whole'][key]!=v for key,v in receipt['fields'][field].items()):
                    raise ValueError('Baseline binary metrics changed')
                if any(item['whole'][k]!=expected[method][k] for k in ('P','F','R')):
                    raise ValueError('Baseline geometry changed')
    return dict(field=field,heads=heads,tokens=digests,scores=scores,route_ids=zones['ids'],
                route_seam=zones['route_seam'].tolist(),implementation=sha256(__file__),
                seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)


def token_sources(root,config,field):
    """Read-only integrity checks. Replay must never invoke the encoder."""
    image = _read_array(Path(config['data_root']),MARKED[field]['image'],tuple(MANIFEST['shape_yx']))
    identity = config['encoder_identity']
    _,meta = open_cache(config['encoder_cache'],image,identity)
    result = {'0':meta['sha256']}
    for offset in grid_features.OFFSETS:
        _,inputs = cache_spec(image,identity)
        inputs.update(translation=[offset,offset],stride=grid_features.CORE,
                      implementation=sha256(grid_features.__file__))
        stem = root/'grid'/'features'/digest_bytes(canonical(inputs).encode())
        receipt = json.loads(stem.with_suffix('.json').read_text())
        if receipt['inputs']!=inputs or receipt['sha256']!=sha256(stem.with_suffix('.npy')):
            raise ValueError('Changed shifted features')
        result[str(offset)] = receipt['sha256']
    return result


def check_field(item,field,jobs,expected,sources):
    if (item['implementation']!=sha256(__file__) or item['field']!=field
            or item['tokens']!=sources):
        raise ValueError('Invalid grid record or inputs')
    cuts = np.array(item['route_seam'],dtype=bool)
    if len(set(item['route_ids']))!=len(cuts) or len(item['route_ids'])!=len(cuts):
        raise ValueError('Duplicate or missing grid routes')
    names = {'W','E','W+E'} | {f'{m}@{d}' for m in ('E','W+E') for d in grid_features.OFFSETS}
    if set(item['scores'])!=names:
        raise ValueError('Incomplete grid arms')
    for name,result in item['scores'].items():
        choices = np.array(result['choices'])
        if choices.shape!=cuts.shape or not np.isin(choices,[0,.5,1]).all():
            raise ValueError('Invalid route choices')
        for part,values in [('whole',choices),('interior',choices[~cuts]),('seam',choices[cuts])]:
            row = result[part]
            if row['routes']!=len(values) or row['P']!=(float(values.mean()) if len(values) else None):
                raise ValueError('Changed grid preference')
            n,t,h = (row[k] for k in ('predicted','painted','intersection'))
            if (not 0<=h<=min(n,t)<=max(n,t)<=row['pixels'] or
                    row['dice']!=(2*h/(n+t) if n+t else None) or
                    row['precision']!=(h/n if n else None) or row['recall']!=(h/t if t else 0.)):
                raise ValueError('Inconsistent grid counts')
        for key in ('painted','predicted','intersection','skeleton','pixels','sites','routes'):
            if result['whole'][key]!=result['seam'][key]+result['interior'][key]:
                raise ValueError('Grid partitions do not sum to whole')
        if name in expected:
            job = jobs[name]
            receipt = json.loads(job['receipt'])
            if (expected[name]['score']!=job['artifact_hash']
                    or item['heads'][name]!=receipt['fitted_state_hash']
                    or any(result['whole'][k]!=v for k,v in receipt['fields'][field].items())
                    or any(result['whole'][k]!=expected[name][k] for k in ('R','F','P'))):
                raise ValueError('Changed grid baseline')


def replay(root,ledger):
    directory = root/'grid'
    if not directory.exists():
        return True,{}
    config = json.loads((root/'config.json').read_text())
    complete,results,sources = True,{},{}
    rows = ledger.rows('inner')
    for search in GROUPS:
        plan_path = directory/(search+'.plan.json')
        plan = grid_plan.plan(root,search)
        if json.loads(plan_path.read_text())!=plan:
            raise ValueError('Grid plan replay mismatch')
        path = directory/search/'results.json'
        if not plan['grid']:
            if path.exists():
                raise ValueError('Unplanned grid investigation')
            continue
        if not path.exists():
            complete = False
            continue
        report = json.loads(path.read_text())
        if (report['search']!=search or report['plan']!=sha256(plan_path)
                or summarize(report['fields'],search)!=report['evidence']):
            raise ValueError('Grid decision replay mismatch')
        for fold,records in plan['fields'].items():
            jobs = {r['method']:r for r in rows if r['search']==search and r['fold']==fold}
            for field,expected in records.items():
                if field not in sources:
                    sources[field] = token_sources(root,config,field)
                item = report['fields'][fold][field]
                if item!=json.loads((path.parent/(field+'.json')).read_text()):
                    raise ValueError('Changed grid field receipt')
                check_field(item,field,jobs,expected,sources[field])
        results[search] = report['evidence']['actions']
    return complete,results


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires trusted development scores')
    verify_runtime(config['runtime'])
    event = latest_event(root/'operations'/'grid-features.jsonl')
    if not event or event['status']!='complete':
        raise ValueError('Complete grid extraction before analysis')
    plans = [grid_plan.plan(root,s) for s in GROUPS]
    for p in plans:
        if p!=json.loads((root/'grid'/(p['search']+'.plan.json')).read_text()):
            raise ValueError('Grid plan changed')
    count = sum(len(fs) for p in plans if p['grid'] for fs in p['fields'].values())
    with progress(root,'grid','Testing seam and interior sensitivity',count) as update:
        ledger = Ledger(root/'ledger.sqlite')
        try:
            verify_committed_artifacts(ledger)
            rows = ledger.rows('inner')
        finally:
            ledger.close()
        done = 0
        for p in plans:
            if not p['grid']:
                continue
            search = p['search']
            directory = root/'grid'/search
            directory.mkdir(exist_ok=True)
            fields = {}
            for fold,records in p['fields'].items():
                jobs = {r['method']:r for r in rows if r['search']==search and r['fold']==fold}
                fields[fold] = {}
                for field,expected in records.items():
                    update(done,f'{search} sealed, checking both shifts on {field}')
                    path = directory/(field+'.json')
                    if path.exists():
                        row = json.loads(path.read_text())
                    else:
                        row = analyze_field(root,config,field,jobs,expected)
                    check_field(row,field,jobs,expected,token_sources(root,config,field))
                    if not path.exists():
                        write_record(path,row)
                    fields[fold][field] = row
                    done += 1
            report = dict(search=search,fields=fields,evidence=summarize(fields,search),
                          plan=sha256(directory.parent/(search+'.plan.json')))
            path = directory/'results.json'
            if path.exists() and json.loads(path.read_text())!=report:
                raise ValueError('Grid evidence changed')
            write_record(path,report)
