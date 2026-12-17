"""Training-calibrated smoothing and conditional placement comparisons on real inner maps."""
import gzip
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
from scipy.ndimage import gaussian_filter

from .data import GROUPS, MARKED, study_field
from .encoder import open_cache, predict_from_tokens, sha256
from .engine import root_for
from .evidence import area_cutoff, profile_evidence, reference, route_evidence, selection_weights
from .ledger import Ledger, canonical, digest_bytes
from .methods import predict
from .metrics import binary_metrics, calibrate
from .model_state import load_fitted
from .provenance import verify_runtime
from .supervision import lock_controller

SCALES = (50, 100)
ENDPOINTS = ('dice', 'precision', 'recall', 'R', 'F', 'P', 'Err', 'displacement_nm')


def smooth(score, pitch, scale):
    if scale not in SCALES or not np.isfinite(pitch) or pitch <= 0:
        raise ValueError('Invalid physical smoothing scale')
    return gaussian_filter(score, scale / pitch, mode='reflect')


def cutoffs(config, fitted, training):
    maps, masks = {}, {}
    groups = {f: MARKED[f]['group'] for f in training}
    for field in training:
        image, masks[field], pitch = study_field(field, Path(config['data_root']))
        if fitted.method == 'W+E':
            tokens, _ = open_cache(config['encoder_cache'], image, config['encoder_identity'])
            maps[field] = predict_from_tokens(tokens, image, pitch, fitted)
        else:
            maps[field] = predict(image, pitch, fitted, 'study')
    return {scale: calibrate({f: smooth(maps[f], MARKED[f]['image']['axis_i_step_nm'], scale)
                              for f in training}, masks, groups) for scale in SCALES}


def measure(score, truth, ref, threshold, placement=None):
    cutoff, tie = area_cutoff(score, .02)
    weights = selection_weights(score, cutoff, tie)
    profiles = profile_evidence(score, score if placement is None else placement, ref, cutoff)
    routes = route_evidence(score, truth, ref, cutoff, tie)
    all_sites = profiles['summary']['all']
    values = dict(binary_metrics(score >= threshold, truth), threshold=threshold, area_cutoff=cutoff,
                  R=float(weights[ref['skeleton']].mean()) if ref['skeleton'].any() else None,
                  F=profiles['summary']['low']['reach'], P=routes['P'], routes=routes['eligible'],
                  Err=all_sites['median_absolute_error'], displacement_nm=all_sites['median_displacement_nm'],
                  sites=all_sites['eligible'], reached=all_sites['reached'],
                  selection_bias=all_sites['selection_bias'], placement_bias=all_sites['placement_bias'])
    return values, profiles['records']


def paired(rows, candidate, parent):
    def difference(fields, metric):
        pairs = [(arms[candidate][metric], arms[parent][metric]) for arms in fields.values()]
        return None if any(None in pair for pair in pairs) else mean(a-b for a,b in pairs)
    if len(rows) != len(GROUPS)-1 or any(not fields for fields in rows.values()):
        raise ValueError('Incomplete inner comparison')
    effects = {region: {m: difference(fields, m) for m in ENDPOINTS} for region, fields in rows.items()}
    average = {}
    for metric in ENDPOINTS:
        xs = [v[metric] for v in effects.values()]
        average[metric] = mean(xs) if None not in xs else None
    return {'regions': effects, 'mean': average}


def shared_errors(left, right):
    """Subtract the two medians over identical reached sites."""
    if [r['id'] for r in left] != [r['id'] for r in right]:
        raise ValueError('Mismatched site identities')
    pairs = [(a,b) for a,b in zip(left,right) if a['reached'] and b['reached']]
    if any(a['reference_contrast'] != b['reference_contrast'] for a,b in pairs):
        raise ValueError('Reference contrast changed')
    result = {'eligible':len(left),'shared':len(pairs),
              'shared_fraction':len(pairs)/len(left) if left else None}
    for key, measure_value in [('Err',lambda r:abs(r['placed_contrast']-r['reference_contrast'])),
                               ('displacement_nm',lambda r:abs(r['displacement_nm']))]:
        result[key] = (float(np.median([measure_value(a) for a,_ in pairs]) -
                             np.median([measure_value(b) for _,b in pairs])) if pairs else None)
    return result


def paired_profiles(fields, directory, key):
    result = paired(fields,key,'raw')
    sites = {}
    for fold, region in fields.items():
        for field in region:
            with gzip.open(directory/f'{field}.json.gz','rt') as stream:
                records = json.load(stream)
            sites[field] = shared_errors(records[key],records['raw'])
        for metric in ('Err','displacement_nm'):
            values = [sites[field][metric] for field in region]
            result['regions'][fold][metric] = mean(values) if None not in values else None
    for metric in ('Err','displacement_nm'):
        values = [v[metric] for v in result['regions'].values()]
        result['mean'][metric] = mean(values) if None not in values else None
    result['shared_sites'] = sites
    return result


def placement_trigger(effects):
    return [region for region, values in effects.items()
            if values['Err'] is not None and values['Err'] > 0
            and any(values[name] is not None and values[name] > 0 for name in ('R', 'F'))]


def check_invariants(before, after):
    for name in ('dice', 'precision', 'recall', 'R', 'F', 'P', 'reached', 'area_cutoff'):
        if before[name] != after[name]:
            raise ValueError('Placement changed search endpoint ' + name)


def write_record(path, value):
    staged = path.with_suffix('.pending')
    staged.write_bytes(canonical(value).encode())
    staged.replace(path)


def analyze(root, config, search, method, jobs, directory):
    started, cpu = time.monotonic(), time.process_time()
    fields, parents, splits = {}, {}, {}
    for job in jobs:
        fold = job['fold']
        receipt = json.loads(job['receipt'])
        training = sorted(f for f in MARKED if MARKED[f]['group'] not in (search, fold))
        validation = sorted(f for f in MARKED if MARKED[f]['group'] == fold)
        if (fold == search or sorted(receipt['train_fields']) != training or
                sorted(receipt['fields']) != validation or receipt['method'] != method):
            raise ValueError('Invalid development partition')
        state = root/'objects'/(receipt['fitted_state_hash']+'.npz')
        scores = root/'objects'/(job['artifact_hash']+'.npz')
        if sha256(state) != receipt['fitted_state_hash'] or sha256(scores) != job['artifact_hash']:
            raise ValueError('Corrupt model or map')
        fitted = load_fitted(state, 'study')
        if fitted.method != method:
            raise ValueError('Mismatched smoothing parent')
        parents[fold] = dict(state=state.stem, score=scores.stem, job=job['key'])
        thresholds = cutoffs(config, fitted, training)
        fields[fold] = {}
        with np.load(scores, allow_pickle=False) as maps:
            for field in validation:
                print(search, method, fold, field, 'measuring raw and smoothed maps', flush=True)
                image, truth, pitch = study_field(field, Path(config['data_root']))
                ref = reference(image, truth, pitch)
                raw = maps[field]
                arms, sites = {}, {}
                arms['raw'], sites['raw'] = measure(raw, truth, ref, receipt['threshold'])
                if arms['raw']['dice'] != receipt['fields'][field]['dice']:
                    raise ValueError('Raw Dice changed during smoothing evaluation')
                for scale in SCALES:
                    key = str(scale)
                    arms[key], sites[key] = measure(smooth(raw, pitch, scale), truth, ref, thresholds[scale])
                fields[fold][field] = arms
                with gzip.open(directory/f'{field}.json.gz', 'wt') as output:
                    json.dump(sites, output)
    return compare_scales(root,config,search,method,directory,fields,parents,started,cpu)


def compare_scales(root,config,search,method,directory,fields,parents,started,cpu):
    splits = {}
    for scale in SCALES:
        key = str(scale)
        effect = paired_profiles(fields, directory, key)
        triggers = placement_trigger(effect['regions'])
        decision = dict(smoothing=effect, triggering_regions=triggers, placement=None)
        if len(triggers) >= 2:
            for fold, region in fields.items():
                with np.load(root/'objects'/(parents[fold]['score']+'.npz'), allow_pickle=False) as maps:
                    for field, arms in region.items():
                        image, truth, pitch = study_field(field, Path(config['data_root']))
                        raw = maps[field]
                        adjusted, records = measure(smooth(raw, pitch, scale), truth,
                                                    reference(image, truth, pitch), arms[key]['threshold'], raw)
                        check_invariants(arms[key], adjusted)
                        arms[key+'M'] = adjusted
                        with gzip.open(directory/f'{field}-{key}M.json.gz', 'wt') as output:
                            json.dump(records, output)
            decision['placement'] = paired(fields, key+'M', key)
        splits[key] = decision
    return dict(search=search, parent=method, sources=parents, fields=fields, scales=splits,
                wall_seconds=time.monotonic()-started, cpu_seconds=time.process_time()-cpu,
                implementation=sha256(__file__))


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope') != 'development':
        raise ValueError('Requires a native development run')
    verify_runtime(config['runtime'])
    directory = root/'smoothing'
    directory.mkdir(exist_ok=True)
    with (directory/'analysis.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            while True:
                pending = False
                for search in GROUPS:
                    for method in ('W', 'W+E'):
                        target = directory/search/method
                        path = target/'comparison.json'
                        if path.exists():
                            if json.loads(path.read_text())['implementation'] != sha256(__file__):
                                raise ValueError('Changed analysis code. Preserve previous comparison.')
                            continue
                        jobs = [r for r in ledger.rows('inner') if r['search'] == search
                                and r['method'] == method and r['state'] == 'committed']
                        if {j['fold'] for j in jobs} != set(GROUPS)-{search} or len(jobs)!=len(GROUPS)-1:
                            pending = True
                            continue
                        for job in jobs:
                            event = ledger.db.execute("SELECT detail FROM events WHERE kind='committed' "
                                                      "AND json_extract(detail,'$.key')=? ORDER BY seq DESC LIMIT 1",
                                                      (job['key'],)).fetchone()
                            if not event or json.loads(event[0])['receipt_hash'] != digest_bytes(job['receipt'].encode()):
                                raise ValueError('Unverified parent receipt')
                        target.mkdir(parents=True, exist_ok=True)
                        previous = root/'superseded-unpaired-placement'/search/method
                        if (previous/'comparison.json').exists():
                            started, cpu = time.monotonic(), time.process_time()
                            old = json.loads((previous/'comparison.json').read_text())
                            for job in jobs:
                                source = old['sources'][job['fold']]
                                if source['score']!=job['artifact_hash'] or source['job']!=job['key']:
                                    raise ValueError('Previous map identity changed')
                            for region in old['fields'].values():
                                for field in region:
                                    original = previous/f'{field}.json.gz'
                                    (target/original.name).write_bytes(original.read_bytes())
                            result = compare_scales(root,config,search,method,target,old['fields'],
                                                    old['sources'],started,cpu)
                            result['previous_result'] = sha256(previous/'comparison.json')
                            result['cpu_seconds'] += old['cpu_seconds']
                            result['wall_seconds'] += old['wall_seconds']
                        else:
                            result = analyze(root, config, search, method, jobs, target)
                        write_record(path, result)
                        print(search, method, result['scales'], flush=True)
                if not pending:
                    return
                if ledger.state()['state'] != 'running':
                    raise RuntimeError('Incomplete comparison. Resume development first.')
                if time.time()-ledger.db.execute('SELECT started FROM study').fetchone()[0] > config['max_wall_seconds']:
                    raise TimeoutError('Development deadline exceeded')
                print('Waiting for complete four-region comparisons', flush=True)
                time.sleep(15)
        finally:
            ledger.close()
