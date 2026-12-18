"""Phase 4 map controls and the alignment discriminator for Phase 5."""
from copy import deepcopy
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
from scipy import ndimage as ndi

from .data import GROUPS, MARKED, study_field
from .encoder import open_cache, predict_from_tokens, sha256
from .engine import root_for
from .evidence import area_cutoff, reference, route_evidence, selection_weights
from .ledger import Ledger
from .mechanisms import corridors
from .methods import _native
from .model_state import load_fitted
from .provenance import verify_runtime
from .smoothing import write_record
from .supervision import lock_controller


def half_roll(array):
    if any(n%2 for n in array.shape):
        raise ValueError('Half-field roll requires even dimensions')
    return np.roll(array, tuple(n//2 for n in array.shape), axis=(0,1))


def displaced_encoder(image, pitch, fitted, tokens, original):
    """Shift only the encoder contribution before adding W and the intercept."""
    if fitted.method != 'W+E':
        raise ValueError('Joint head required')
    coeff = fitted.head.coef_[0]/fitted.scaler.scale_
    bias = np.float32(fitted.head.intercept_[0]-np.dot(coeff,fitted.scaler.mean_))
    projection = deepcopy(fitted)
    projection.head.coef_[0,:9] = 0
    projection.head.intercept_[0] = 0
    projection.scaler.mean_[:] = 0
    learned = predict_from_tokens(tokens,image,pitch,projection)
    native = np.einsum('c,yxc->yx',coeff[:9],_native(image,pitch,'W'),optimize=False).astype(np.float32)
    if not np.array_equal(learned+native+bias,original):
        raise ValueError('Joint head reconstruction failed')
    return half_roll(learned)+native+bias


def controls(image, pitch):
    yield 'constant', np.zeros_like(image,dtype=np.float32)
    y,x = np.ogrid[:image.shape[0],:image.shape[1]]
    yield 'location', ((y-(image.shape[0]-1)/2)**2+(x-(image.shape[1]-1)/2)**2).astype(np.float32)
    yield 'intensity', image.astype(np.float32)
    yield 'low_gradient', -ndi.gaussian_gradient_magnitude(image.astype(np.float32),20/pitch)


def audit(score,truth,ref):
    cutoff,tie = area_cutoff(score,.02)
    R = float(np.mean(selection_weights(score,cutoff,tie)[ref['skeleton']],dtype=np.float64))
    routes = route_evidence(score,truth,ref,cutoff,tie)
    low = ref['strata']=='low'
    peaks,_,_ = corridors(score,ref)
    return dict(R=R,F=float((peaks[low]>cutoff).mean()) if low.any() else None,
                P=routes['P'], routes=routes['eligible'], low_sites=int(low.sum()))


def alignment(baseline,observed):
    """A partial loss preserves both hypotheses. Missing route evidence opens neither."""
    actions = {'N':set(),'G':set()}
    details = {}
    for group,fields in observed.items():
        def average(method,metric):
            source = fields if method=='shift_E' else baseline[group]
            values = [v[method][metric] if method=='shift_E' or metric=='P'
                      else v[method]['0.02'][metric] for v in source.values()]
            return mean(values) if None not in values else None
        base, joint = average('W','P'), average('W+E','P')
        details[group] = {}
        if base is None or joint is None or joint>=base:
            continue
        for endpoint in ('R','F'):
            w,we,shift = (average(m,endpoint) for m in ('W','W+E','shift_E'))
            if None in (w,we,shift) or we<=w:
                continue
            details[group][endpoint] = dict(W=w, joint=we, displaced=shift)
            if shift>w:
                actions['N'].add(group)
            if shift<we:
                actions['G'].add(group)
    return dict(details=details, recurring={k:sorted(v) for k,v in actions.items() if len(v)>=2})


def analyze(root, ledger, config, report):
    started,cpu = time.monotonic(),time.process_time()
    search = report['search']
    results = {}
    for fold, fields in report['fields'].items():
        if fold==search or set(fields)!={k for k,v in MARKED.items() if v['group']==fold}:
            raise ValueError('Invalid fold membership')
        results[fold] = {}
        row = ledger.db.execute("SELECT receipt FROM jobs WHERE key=? AND state='committed'",
                                (f'inner/{search}/{fold}/W+E/0',)).fetchone()
        digest = json.loads(row[0])['fitted_state_hash']
        state = root/'objects'/(digest+'.npz')
        if sha256(state)!=digest:
            raise ValueError('Head digest mismatch')
        fitted = load_fitted(state,'study')
        for field, methods in fields.items():
            print(search,fold,field,'fixed-area controls',flush=True)
            image,truth,pitch = study_field(field,Path(config['data_root']))
            ref = reference(image,truth,pitch)
            values = results[fold][field] = {}
            for name,score in controls(image,pitch):
                values[name] = audit(score,truth,ref)
            arithmetic = values['constant']
            if not np.isclose(arithmetic['R'],.02) or arithmetic['P'] not in (None,.5):
                raise ValueError('Constant control failed')
            for method in config['methods']:
                path = root/'objects'/(methods[method]['score_hash']+'.npz')
                if sha256(path)!=path.stem:
                    raise ValueError('Score digest mismatch')
                with np.load(path,allow_pickle=False) as archive:
                    original = archive[field]
                values['roll_'+method] = audit(half_roll(original),truth,ref)
                if method=='W+E':
                    tokens,_ = open_cache(config['encoder_cache'],image,config['encoder_identity'])
                    values['shift_E'] = audit(displaced_encoder(image,pitch,fitted,tokens,original),truth,ref)
    return dict(search=search, fields=results, alignment=alignment(report['fields'],results),
                wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
                implementation=sha256(__file__))


def investigate(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires native development evidence')
    verify_runtime(config['runtime'])
    directory = root/'controls'
    directory.mkdir(exist_ok=True)
    with (directory/'analysis.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            for search in GROUPS:
                source = root/'mechanisms'/(search+'.json')
                target = directory/(search+'.json')
                if target.exists():
                    old = json.loads(target.read_text())
                    if old['source']!=sha256(source) or old['implementation']!=sha256(__file__):
                        raise ValueError('Changed control inputs or code')
                    continue
                print('Waiting for matched arms',search,flush=True)
                while not source.exists():
                    started = ledger.db.execute('SELECT started FROM study').fetchone()[0]
                    if ledger.state()['state'] not in ('running','complete') or time.time()-started>config['max_wall_seconds']:
                        raise RuntimeError('Incomplete comparison')
                    time.sleep(15)
                report = json.loads(source.read_text())
                if report['search']!=search or set(report['fields'])!=set(GROUPS)-{search}:
                    raise ValueError('Invalid search evidence')
                result = analyze(root,ledger,config,report)
                result['source'] = sha256(source)
                write_record(target,result)
                print(search,result['alignment'],flush=True)
        finally:
            ledger.close()
