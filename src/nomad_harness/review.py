"""Evaluate sealed predicted worklists against independently defined intervals."""
import json
from pathlib import Path
import time

import numpy as np
from scipy import ndimage as ndi

from .data import MARKED, MANIFEST, _read_array, study_field
from .encoder import sha256
from .engine import root_for
from .evidence import contrast, profile_fits, tangent_normal
from .geometry import routes, chains, thin
from .ledger import Ledger, digest_bytes
from .proposals import propose
from .smoothing import write_record
from .supervision import lock_controller


def targets(image,mask,pitch):
    smooth = ndi.gaussian_filter(image.astype(float),10/pitch,mode='reflect')
    intervals = []
    excluded = []
    for chain,path in enumerate(chains(thin(mask))):
        for number,(points,_,_) in enumerate(routes([path],pitch,shape=image.shape)):
            identifier = f'route:{chain}:1000:0:{number}'
            middle = points[25:76]
            valid = []
            for i,p in enumerate(middle):
                normal = tangent_normal(path,p,pitch)
                if normal is not None and profile_fits(p,normal,pitch,image.shape):
                    valid.append((i,normal))
            if len(valid)<26:
                excluded.append(dict(id=identifier,valid=len(valid)))
                continue
            values = contrast(smooth,[middle[i] for i,_ in valid],[n for _,n in valid],pitch)
            intervals.append(dict(id=identifier,middle=middle,contrast=float(np.median(values)),
                                  normals={i:n for i,n in valid}))
    intervals.sort(key=lambda r:(r['contrast'],r['id']))
    count = len(intervals)//4
    tie = bool(count and intervals[count-1]['contrast']==intervals[count]['contrast'])
    for i,item in enumerate(intervals):
        item['low'] = i<count
    return intervals,excluded,tie,smooth


def distances(point,points):
    """Distance to each closed segment, including zero-length segments."""
    a = points[:,:-1]
    direction = points[:,1:]-a
    squared = np.sum(direction**2,axis=2)
    t = np.divide(np.sum((point-a)*direction,axis=2),squared,out=np.zeros_like(squared,dtype=float),
                  where=squared>0)
    return np.linalg.norm(point-a-np.clip(t,0,1)[:,:,None]*direction,axis=2).min(axis=1)


def assign(worklist,intervals,pitch,smooth):
    polylines = np.asarray([r['middle'] for r in intervals])
    used = set()
    matches = []
    for proposal in worklist:
        point = np.asarray(proposal['point'])
        d = distances(point,polylines)*pitch if len(polylines) else []
        options = sorted((v,intervals[i]['id'],i) for i,v in enumerate(d) if v<=100)
        best = next((row for row in options if row[1] not in used),None)
        record = dict(interval=None, low=False, competing=[row[1] for row in options])
        if best:
            distance,identifier,index = best
            used.add(identifier)
            item = intervals[index]
            record.update(interval=identifier,low=item['low'],distance_nm=float(distance))
            nearest = int(np.argmin(np.linalg.norm(item['middle']-point,axis=1)))
            normal = item['normals'].get(nearest)
            if normal is not None and profile_fits(point,normal,pitch,smooth.shape,extent=100):
                alt = contrast(smooth,[point],[normal],pitch)[0]
                record.update(reference_normal_contrast=float(alt),
                              predicted_normal_contrast=proposal['contrast'])
        matches.append(record)
    total = sum(r['low'] for r in intervals)
    summary = {}
    for budget in (5,10,20):
        prefix = matches[:budget]
        hits = sum(r['low'] for r in prefix)
        matched = sum(r['interval'] is not None for r in prefix)
        summary[f'Q{budget}'] = dict(value=hits/total if total else None, hits=hits, targets=total,
                                    returned=len(prefix), empty=budget-len(prefix),
                                    unmatched=len(prefix)-matched, covered_reference_nm=1000*matched)
    return dict(matches=matches,summary=summary)


def review_jobs(ledger,config):
    if config['profile']=='native-benchmark':
        return ledger.rows('native')
    return [*ledger.rows('inner'),*ledger.rows('adaptive')]


def evaluate(study_id, update=None):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config['profile'] not in ('native-benchmark','study'):
        raise ValueError('Real image run required')
    directory = root/'review'
    directory.mkdir(exist_ok=True)
    with (directory/'evaluation.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            while True:
                jobs = review_jobs(ledger,config)
                done = 0
                for job in jobs:
                    if job['state']!='committed':
                        continue
                    search,fold,method = job['search'],job['fold'],job['method']
                    if job['phase']!='native' and search==fold:
                        raise ValueError('Invalid inner partition')
                    path = directory/search/fold/method
                    path.mkdir(parents=True,exist_ok=True)
                    obj = root/'objects'/(job['artifact_hash']+'.npz')
                    fields = sorted(f for f,v in MARKED.items() if v['group']==fold)
                    if all((path/(f+'.json')).exists() for f in fields):
                        done += len(fields)
                        continue
                    if sha256(obj)!=obj.stem:
                        raise ValueError('Corrupt parent score')
                    for field in fields:
                        output = path/(field+'.json')
                        if output.exists():
                            done += 1
                            continue
                        if update:
                            update(done,f'{search} sealed, {method} on {field}')
                        print('Review',job['key'],field,flush=True)
                        started,cpu = time.monotonic(),time.process_time()
                        data = Path(config['data_root'])
                        spec = MARKED[field]['image']
                        image = _read_array(data,spec,tuple(MANIFEST['shape_yx']))
                        pitch = spec['axis_i_step_nm']
                        with np.load(obj,allow_pickle=False) as maps:
                            proposals = propose(image,maps[field],pitch)
                        sealed = path/(field+'.proposals.json')
                        write_record(sealed,proposals)
                        digest = sha256(sealed)
                        _,mask,_ = study_field(field,data)
                        intervals,exclusions,tie,smooth = targets(image,mask,pitch)
                        results = {order:assign(points,intervals,pitch,smooth)
                                   for order,points in proposals['worklists'].items()}
                        if sha256(sealed)!=digest:
                            raise ValueError('Changed proposal pool')
                        write_record(output,dict(job=job['key'],field=field,score_hash=obj.stem,
                                     pool_hash=digest,pool_size=len(proposals['pool']),eligible=len(intervals),
                                     exclusions=exclusions,boundary_tie=tie,results=results,
                                     wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu))
                        done += 1
                if all(j['state']=='committed' for j in jobs) and jobs:
                    return
                if ledger.state()['state']!='running':
                    raise RuntimeError('Incomplete study scores')
                started = ledger.db.execute('SELECT started FROM study').fetchone()[0]
                if time.time()-started>config['max_wall_seconds']:
                    raise TimeoutError('Study deadline reached')
                time.sleep(15)
        finally:
            ledger.close()
