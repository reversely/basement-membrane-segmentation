"""Locate retrieval losses without feeding reference geometry into proposals."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from .data import MARKED, study_field
from .encoder import sha256
from .engine import root_for
from .evidence import area_cutoff
from .ledger import Ledger
from .proposals import ordered
from .review import distances, targets, review_jobs
from .progress import progress
from .smoothing import write_record
from .supervision import lock_controller


def survivors(pool, mode, pitch):
    """Continue greedy suppression past the final visible rank."""
    ranked = ordered(pool, mode)
    if not ranked:
        return []
    points = np.asarray([p['point'] for p in ranked])
    tree = cKDTree(points)
    removed = set()
    kept = []
    for i, item in enumerate(ranked):
        if i in removed:
            continue
        kept.append(item)
        for j in tree.query_ball_point(points[i], np.nextafter(500/pitch, np.inf)):
            if j > i and np.linalg.norm(points[i]-points[j])*pitch <= 500:
                removed.add(j)
    return kept


def nearby(tree, line, pitch):
    center = line.mean(axis=0)
    radius = np.linalg.norm(line-center, axis=1).max()+100/pitch
    indices = np.asarray(tree.query_ball_point(center, np.nextafter(radius, np.inf)), dtype=int)
    if not len(indices):
        return []
    points = tree.data[indices, None, :]
    lines = np.broadcast_to(line, (len(indices), *line.shape))
    return indices[distances(points, lines)*pitch <= 100].tolist()


def classify(score, pitch, intervals, proposals, results):
    cutoff, _ = area_cutoff(score, .02)
    selected = cKDTree(np.argwhere(score > cutoff))
    pool = proposals['pool']
    candidates = cKDTree(np.asarray([p['point'] for p in pool]).reshape(-1, 2))
    records = {}
    for item in intervals:
        if item['low']:
            line = item['middle']
            records[item['id']] = dict(selected=bool(nearby(selected, line, pitch)),
                                       generated=bool(nearby(candidates, line, pitch)), orders={})
    for mode, worklist in proposals['worklists'].items():
        kept = survivors(pool, mode, pitch)
        if kept[:20] != worklist:
            raise ValueError('Suppression disagrees with sealed worklist')
        tree = cKDTree(np.asarray([p['point'] for p in kept]).reshape(-1, 2))
        matches = results[mode]['matches']
        for item in intervals:
            if not item['low']:
                continue
            identifier = item['id']
            record = records[identifier]
            near = nearby(tree, item['middle'], pitch)
            rank = min(near)+1 if near else None
            hit = next((i+1 for i,m in enumerate(matches) if m['interval']==identifier), None)
            stages = {}
            for budget in (5, 10, 20):
                if hit and hit <= budget:
                    stage = 'retrieved'
                elif rank and rank <= budget:
                    stage = 'assignment'
                elif rank:
                    stage = 'budget'
                elif record['generated']:
                    stage = 'suppression'
                elif record['selected']:
                    stage = 'tracing'
                else:
                    stage = 'search'
                stages[f'Q{budget}'] = stage
            record['orders'][mode] = dict(first_nearby=rank, matched=hit, **stages)
        for key, summary in results[mode]['summary'].items():
            hits = sum(r['orders'][mode][key]=='retrieved' for r in records.values())
            if (hits, len(records)) != (summary['hits'], summary['targets']):
                raise ValueError('Retrieval trace disagrees with sealed assignments')
    return records


def refresh(study_id):
    from .review import evaluate
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    ledger = Ledger(root/'ledger.sqlite')
    try:
        jobs = review_jobs(ledger,config)
        if not jobs or any(j['state']!='committed' for j in jobs):
            raise ValueError('Requires completed matched comparisons')
        count = sum(len(json.loads(j['receipt'])['fields']) for j in jobs)
    finally:
        ledger.close()
    with progress(root,'review','Scoring review positions',count) as update:
        evaluate(study_id,update)
    with progress(root,'retrieval','Checking losses by review stage',count) as update:
        trace(study_id,update)


def trace(study_id,update=None):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    review = root/'review'
    with (review/'evaluation.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            jobs = review_jobs(ledger,config)
        finally:
            ledger.close()
        if not jobs or any(j['state']!='committed' for j in jobs):
            raise ValueError('Complete development or native fits required')
        cache, report = {}, {}
        for job in jobs:
            path = review/job['search']/job['fold']/job['method']
            obj = root/'objects'/(job['artifact_hash']+'.npz')
            if sha256(obj)!=obj.stem:
                raise ValueError('Changed score map')
            with np.load(obj, allow_pickle=False) as maps:
                for field in sorted(f for f,v in MARKED.items() if v['group']==job['fold']):
                    result = path/(field+'.json')
                    sealed = path/(field+'.proposals.json')
                    info = json.loads(result.read_text())
                    if (info['job'],info['field'],info['score_hash'],info['pool_hash']) != (
                            job['key'],field,obj.stem,sha256(sealed)):
                        raise ValueError('Invalid review binding')
                    pitch = MARKED[field]['image']['axis_i_step_nm']
                    if field not in cache:
                        image,mask,_ = study_field(field,Path(config['data_root']))
                        cache[field] = targets(image,mask,pitch)[0]
                    print('Tracing',job['key'],field,flush=True)
                    if update:
                        update(len(report),f"{job['method']} on {field}, validating {job['fold']}")
                    records = classify(maps[field],pitch,cache[field],json.loads(sealed.read_text()),
                                       info['results'])
                    report[result.relative_to(review).as_posix()] = dict(
                        receipt_hash=sha256(result), targets=records)
        write_record(root/'retrieval.json',report)
