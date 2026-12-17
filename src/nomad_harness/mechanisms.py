"""Paired error investigation. Only complete inner-search evidence enters the policy."""
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
from scipy import ndimage as ndi

from .data import GROUPS, MARKED, study_field
from .encoder import sha256
from .engine import root_for
from .evidence import area_cutoff, reference, route_evidence, selection_weights
from .ledger import Ledger, digest_bytes
from .provenance import verify_runtime
from .smoothing import write_record
from .supervision import lock_controller

PAIRS = (('W', 'L'), ('W+E', 'W'), ('W+E', 'E'))
FRACTIONS = (.01, .02, .04)


def corridors(score, ref):
    """Use physical positions along the same normal for both apertures."""
    pitch = ref['pitch']
    limit = int(np.floor(250/pitch))
    offsets = np.arange(-limit, limit+1)*pitch
    points = ref['centres'][:, None, :] + ref['normals'][:, None, :]*(offsets/pitch)[None, :, None]
    if (points < 0).any() or (points > np.array(score.shape)-1).any():
        raise ValueError('Out-of-bounds diagnostic corridor')
    values = ndi.map_coordinates(score, points.reshape(-1, 2).T, order=1, output=np.float64)
    values = values.reshape(len(points), len(offsets))
    narrow = np.abs(offsets) <= 100
    best = np.argmax(values, axis=1)
    return values[:, narrow].max(axis=1), values.max(axis=1), offsets[best]


def endpoints(score, ref, truth):
    if not np.isfinite(score).all() or np.ptp(score) == 0:
        raise ValueError('Flat or invalid parent requires repair')
    peak, extended, distance = corridors(score, ref)
    low = ref['strata'] == 'low'
    result = {}
    for area in FRACTIONS:
        cutoff, tie = area_cutoff(score, area)
        weights = selection_weights(score, cutoff, tie)
        result[str(area)] = dict(R=float(weights[ref['skeleton']].mean()),
                                 F=float((peak[low] > cutoff).mean()) if low.any() else None,
                                 cutoff=cutoff)
        if area == .02:
            route = route_evidence(score, truth, ref, cutoff, tie)
            result.update({k: route[k] for k in ('P', 'high_bend_P', 'low_overlap_P', 'eligible')})
            result['shifted_P'] = route_evidence(score, truth, ref, cutoff, tie, phase=.5)['P']
            result['chord_P'] = mean(r['chord_preference'] for r in route['records']) if route['eligible'] else None
    return result, peak, extended, distance


def loss_counts(before, after, ref):
    initial, parent_peak, _, _ = before
    changed, peak, extended, offsets = after
    cutoff = changed['0.02']['cutoff']
    lost = (ref['strata'] == 'low') & (parent_peak > initial['0.02']['cutoff']) & (peak <= cutoff)
    displaced = lost & (extended > cutoff) & (np.abs(offsets) > 100)
    return dict(lost=int(lost.sum()), displaced=int(displaced.sum()), rank=int((lost & ~displaced).sum()),
                sites=[dict(id=ref['ids'][i], contrast=float(ref['contrast100'][i]),
                            offset_nm=float(offsets[i]), cause='displacement' if displaced[i] else 'rank')
                       for i in np.flatnonzero(lost)])


def regional(fields, a, b):
    def effect(key, fraction=None):
        values = []
        for methods in fields.values():
            x, y = methods[a], methods[b]
            if fraction:
                x, y = x[str(fraction)], y[str(fraction)]
            if x[key] is None or y[key] is None:
                return None
            values.append(x[key]-y[key])
        return mean(values)
    effects = {name: effect(name) for name in ('dice','precision','recall','P','high_bend_P','low_overlap_P',
                                                'shifted_P','chord_P')}
    effects['areas'] = {str(f): {k:effect(k, f) for k in ('R','F')} for f in FRACTIONS}
    causes = [v['losses'][a+' vs '+b] for v in fields.values()]
    fractions = [c['rank']/c['lost'] for c in causes if c['lost']]
    effects['rank_fraction'] = mean(fractions) if fractions else None
    effects['lost'] = sum(v['lost'] for v in causes)
    return effects


def interpret(effects, parent):
    """Apply Phase 5 section 5.2 separately per development region."""
    central = effects['areas']['0.02']
    findings, actions = [], set()
    if effects['dice'] > 0 and effects['recall'] < 0:
        findings.append('Recall loss requires calibrated-mask and equal-area comparison')
    if effects['dice'] > 0 or central['R'] > 0:
        if effects['P'] is not None and effects['P'] < 0:
            checks = [effects[k] for k in ('high_bend_P','low_overlap_P','shifted_P')]
            if None in checks:
                findings.append('Missing route evidence')
            elif all(v < 0 for v in checks):
                findings.append('Route loss persisted across geometry checks')
                actions.add('D')
                if 'E' in parent:
                    actions.add('G')
            else:
                findings.append('Route loss depends on geometry')
        if central['F'] is not None and central['F'] <= 0:
            area_effects = [values['F'] for values in effects['areas'].values()]
            fraction = effects['rank_fraction']
            if None in area_effects:
                findings.append('Missing faint-site evidence')
            elif any(delta > 0 for delta in area_effects):
                findings.append('Faint-site trade-off depends on area')
            elif fraction is None:
                findings.append('Faint-site plateau')
            else:
                if fraction >= .5:
                    actions.add('B')
                if fraction <= .5:
                    actions.add('D')
    if 'W' not in parent:
        actions.discard('D')
    return dict(findings=findings, actions=sorted(actions))


def summarize(records):
    if len(records) != len(GROUPS)-1:
        raise ValueError('All four validation regions are required')
    result = {}
    for a, b in PAIRS:
        effects = {fold:regional(fields,a,b) for fold,fields in sorted(records.items())}
        findings = {fold:interpret(effect,a) for fold,effect in effects.items()}
        observed = {action:sorted(fold for fold,v in findings.items() if action in v['actions'])
                    for action in ('B','D','G')}
        result[a+' vs '+b] = dict(regions=effects, findings=findings,
                                 recurring={k:v for k,v in observed.items() if len(v)>=2})
    return result


def inspect_search(root, config, search, jobs, ledger):
    rows = {(job['fold'],job['method']):job for job in jobs}
    expected = {(f,m) for f in GROUPS if f != search for m in config['methods']}
    if len(rows) != len(jobs) or set(rows) != expected:
        raise ValueError('Incomplete or duplicate matched comparison')
    records = {}
    for fold in GROUPS:
        if fold == search:
            continue
        fields = records[fold] = {}
        coords = None
        validation = {f for f in MARKED if MARKED[f]['group'] == fold}
        training = {f for f in MARKED if MARKED[f]['group'] not in (fold,search)}
        for method in config['methods']:
            row = rows[fold,method]
            event = ledger.db.execute("SELECT detail FROM events WHERE kind='committed' AND "
                                      "json_extract(detail,'$.key')=?", (row['key'],)).fetchone()
            if not event or json.loads(event[0])['receipt_hash'] != digest_bytes(row['receipt'].encode()):
                raise ValueError('Corrupt development receipt')
            receipt = json.loads(row['receipt'])
            if set(receipt['train_fields']) != training or set(receipt['fields']) != validation:
                raise ValueError('Invalid fold')
            if coords is not None and coords != receipt['training_coordinates']:
                raise ValueError('Mismatched training coordinates')
            coords = receipt['training_coordinates']
            path = root/'objects'/(row['artifact_hash']+'.npz')
            if sha256(path) != path.stem or json.loads(event[0])['hash'] != path.stem:
                raise ValueError('Corrupt prediction')
        for field in sorted(validation):
            print('Analyzing', search, fold, field, flush=True)
            image, truth, pitch = study_field(field, Path(config['data_root']))
            ref = reference(image,truth,pitch)
            methods = fields[field] = {}
            observations = {}
            for method in config['methods']:
                row = rows[fold,method]
                with np.load(root/'objects'/(row['artifact_hash']+'.npz'), allow_pickle=False) as maps:
                    observation = observations[method] = endpoints(maps[field],ref,truth)
                methods[method] = {**json.loads(row['receipt'])['fields'][field], **observation[0],
                                   'score_hash':row['artifact_hash']}
            methods['losses'] = {a+' vs '+b:loss_counts(observations[b],observations[a],ref) for a,b in PAIRS}
    return dict(search=search, fields=records, evidence=summarize(records), implementation=sha256(__file__))


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope') != 'development':
        raise ValueError('Development evidence required')
    verify_runtime(config['runtime'])
    directory = root/'mechanisms'
    directory.mkdir(exist_ok=True)
    with (directory/'analysis.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            for search in GROUPS:
                path = directory/(search+'.json')
                if path.exists():
                    if json.loads(path.read_text())['implementation'] != sha256(__file__):
                        raise ValueError('Changed analysis. Preserve earlier results.')
                    continue
                print('Waiting for matched arms', search, flush=True)
                while True:
                    jobs = [r for r in ledger.rows('inner') if r['search']==search and r['state']=='committed']
                    if len(jobs) == (len(GROUPS)-1)*len(config['methods']):
                        break
                    if ledger.state()['state'] != 'running' or time.time()-ledger.db.execute(
                            'SELECT started FROM study').fetchone()[0] > config['max_wall_seconds']:
                        raise RuntimeError('Incomplete inner comparison')
                    time.sleep(15)
                started = time.monotonic()
                report = inspect_search(root, config, search, jobs, ledger)
                report['wall_seconds'] = time.monotonic()-started
                write_record(path, report)
                print(search, {k:v['recurring'] for k,v in report['evidence'].items()}, flush=True)
        finally:
            ledger.close()
