"""Phase 5 recall discriminator on calibrated masks and fixed, paired reference sites."""
import json
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import ndimage as ndi

from .confirmation import validated_arm
from .data import GROUPS, MARKED, study_field
from .encoder import sha256
from .engine import root_for, verify_committed_artifacts
from .evidence import area_cutoff, reference
from .geometry import routes
from .ledger import Ledger
from .mechanisms import FRACTIONS, PAIRS, corridors
from .metrics import binary_metrics
from .progress import progress
from .provenance import verify_runtime
from .smoothing import SCALES, smooth, write_record


def measurements(score, threshold, truth, ref):
    mask = score >= threshold
    metrics = binary_metrics(mask, truth)
    peak, extended, offset = corridors(score, ref)
    xy = tuple(ref['centres'].astype(int).T)
    ranked = np.sort(score.ravel())
    rank = ranked.size - np.searchsorted(ranked, score[xy], side='right') + 1
    cutoffs = [area_cutoff(score, fraction)[0] for fraction in FRACTIONS]
    sites = dict(hit=mask[xy], rank=rank, peak=peak, extended=extended, offset_nm=offset,
                 reach=np.asarray([peak > c for c in cutoffs]))
    return dict(mask=mask, metrics=metrics, threshold=threshold, sites=sites, cutoffs=cutoffs)


def site_details(truth, ref):
    components, _ = ndi.label(truth, np.ones((3,3)))
    centres = ref['centres'].astype(int)
    # A shared endpoint can belong to more than one route. Preserve all memberships.
    index = {tuple(point): i for i, point in enumerate(centres)}
    memberships = []
    pitch = ref['pitch']
    for chain_id, path in enumerate(ref['paths']):
        distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1)*pitch)]
        for number, (points, _, _) in enumerate(routes([path], pitch, shape=truth.shape)):
            span = points[-1] - points[0]
            normal = np.array([-span[1], span[0]])/np.linalg.norm(span)
            bend = np.max(np.abs((points-points[0])@normal))*pitch
            # The geometry reference omits out-of-frame mirrors. Resolve by physical position.
            start = np.flatnonzero(np.all(np.isclose(path,points[0],rtol=0,atol=1e-9),axis=1))
            if len(start):
                origin = distance[start[0]]
            else:
                origins = np.arange(int(distance[-1]/1000))*1000
                anchors = np.stack([np.interp(origins,distance,v) for v in path.T],axis=1)
                origin = origins[np.argmin(np.linalg.norm(anchors-points[0],axis=1))]
            for point in path[(distance>=origin)&(distance<=origin+1000)]:
                i = index.get(tuple(point))
                if i is not None:
                    memberships.append((i,chain_id,number,bend))
    return dict(centres=centres, component=components[tuple(centres.T)],
                contrast=ref['contrast100'], stratum=ref['strata'],
                site_chain_route_bend_nm=np.asarray(memberships).reshape(-1,4))


def changes(candidate, parent, truth, strata):
    a, b = candidate['sites'], parent['sites']
    lost = b['hit'] & ~a['hit']
    per_area = {}
    for i, area in enumerate(FRACTIONS):
        before, after = b['reach'][i], a['reach'][i]
        persistent = lost & before & ~after
        outside = (a['extended']>candidate['cutoffs'][i]) & (np.abs(a['offset_nm'])>100)
        subset = {}
        for name, use in [('all',np.ones_like(lost)), ('low',strata=='low')]:
            subset[name] = dict(lost=int((lost & use).sum()), recovered=int((lost & after & use).sum()),
                neither=int((lost & ~before & ~after & use).sum()),
                displaced=int((persistent & outside & use).sum()),
                rank=int((persistent & ~outside & use).sum()))
        per_area[str(area)] = subset
    removed = parent['mask'] & ~candidate['mask']
    added = candidate['mask'] & ~parent['mask']
    metrics = {k: (candidate['metrics'][k]-parent['metrics'][k]
                   if None not in (candidate['metrics'][k], parent['metrics'][k]) else None)
               for k in ('dice','precision','recall')}
    return dict(**metrics, areas=per_area, painted_lost=int((removed & truth).sum()),
                painted_gained=int((added & truth).sum()), extra_removed=int((removed & ~truth).sum()),
                extra_added=int((added & ~truth).sum()), sites_gained=int((a['hit'] & ~b['hit']).sum()))


def decide(fields):
    result = {}
    for metric in ('dice','precision','recall'):
        values = [field[metric] for field in fields.values()]
        result[metric] = None if None in values else mean(values)
    result['actions'] = []
    rows = [field['areas']['0.02']['low'] for field in fields.values()]
    ratios = [x['rank']/(x['rank']+x['displaced']) for x in rows if x['rank']+x['displaced']]
    result['rank_fraction'] = mean(ratios) if ratios else None
    if result['dice']<=0 or result['recall']>=0:
        result['finding'] = 'No paired Dice gain with recall loss'
    elif ratios:
        result['finding'] = 'Persistent low-contrast loss at equal area'
        if result['rank_fraction']>=.5:
            result['actions'].append('B')
        if result['rank_fraction']<=.5:
            result['actions'].append('D')
    elif any(r['recovered'] for r in rows):
        result['finding'] = 'Threshold sensitivity without paired low-contrast reach loss'
    else:
        result['finding'] = 'No discriminating low-contrast sites'
    return result


def pairs():
    result = [*PAIRS, ('E','W')]
    for method in ('W','W+E'):
        for scale in SCALES:
            candidate = f'{method}-smooth{scale}'
            result.append((candidate,method))
            if method != 'W':
                result.append((candidate,'W'))
    return result


def analyze_field(root, config, search, fold, field, jobs, reports, directory):
    image, truth, pitch = study_field(field, Path(config['data_root']))
    ref = reference(image,truth,pitch)
    details = site_details(truth,ref)
    arms, sources = {}, {}
    for method in config['methods']:
        job = jobs[search,fold,method]
        receipt = json.loads(job['receipt'])
        digest = sources[method] = job['artifact_hash']
        with np.load(root/'objects'/(digest+'.npz'),allow_pickle=False) as maps:
            score = maps[field]
        arms[method] = measurements(score,receipt['threshold'],truth,ref)
        if arms[method]['metrics'] != receipt['fields'][field]:
            raise ValueError('Raw mask reconstruction mismatch')
        if method in reports:
            report = reports[method]
            if report['sources'][fold]['score']!=digest:
                raise ValueError('Smoothing source mismatch')
            for scale in SCALES:
                expected = report['fields'][fold][field][str(scale)]
                value = measurements(smooth(score,pitch,scale),expected['threshold'],truth,ref)
                if any(expected[k]!=x for k,x in value['metrics'].items()):
                    raise ValueError('Smoothed calibration mismatch')
                arms[f'{method}-smooth{scale}'] = value
    for method, arm in arms.items():
        details.update({method+'_'+k:v for k,v in arm['sites'].items()})
        details[method+'_mask'] = np.packbits(arm['mask'])
    path = directory/(field+'.npz')
    pending = path.with_suffix('.pending.npz')
    np.savez_compressed(pending,**details)
    pending.replace(path)
    return dict(sources=sources, details=sha256(path), sites=len(ref['ids']),
                thresholds={m:[a['threshold'],*a['cutoffs']] for m,a in arms.items()},
                comparisons={a+' vs '+b:changes(arms[a],arms[b],truth,ref['strata']) for a,b in pairs()})


def summarize(records):
    result = {}
    for a,b in pairs():
        name = a+' vs '+b
        regions = {fold:decide({f:r['comparisons'][name] for f,r in rows.items()})
                   for fold,rows in records.items()}
        result[name] = dict(regions=regions,recurring={})
        for action in ('B','D'):
            observed = sorted(f for f,r in regions.items() if action in r['actions'])
            if len(observed)>=2 and 'W' in a:
                result[name]['recurring'][action] = observed
    return result


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Expected development run')
    verify_runtime(config['runtime'])
    total = (len(GROUPS)-1)*len(MARKED)
    with progress(root,'losses','Tracing recall losses',total) as update:
        ledger = Ledger(root/'ledger.sqlite')
        try:
            verify_committed_artifacts(ledger)
            rows = ledger.rows('inner')
        finally:
            ledger.close()
        jobs = {(r['search'],r['fold'],r['method']):r for r in rows}
        done = 0
        for search in GROUPS:
            start = {m:validated_arm(rows,search,m) for m in config['methods']}
            for fold in start['W']:
                if len({arm[fold]['coordinates'] for arm in start.values()})!=1:
                    raise ValueError('Mismatched draws')
            directory = root/'losses'/search
            directory.mkdir(parents=True,exist_ok=True)
            reports = {m:json.loads((root/'smoothing'/search/m/'comparison.json').read_text())
                       for m in ('W','W+E')}
            records = {}
            for fold in sorted(set(GROUPS)-{search}):
                records[fold] = {}
                for field in sorted(f for f,v in MARKED.items() if v['group']==fold):
                    update(done,f'{search} sealed, validating {fold}, field {field}')
                    records[fold][field] = analyze_field(root,config,search,fold,field,jobs,reports,directory)
                    done += 1
            outcomes = summarize(records)
            write_record(directory/'results.json',dict(search=search,fields=records,evidence=outcomes,
                                                       implementation=sha256(__file__)))
            print(search,{k:v['recurring'] for k,v in outcomes.items() if v['recurring']},flush=True)
