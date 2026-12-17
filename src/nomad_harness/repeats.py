"""Read-only evaluation of repeat views using the manifest's signed translations."""
from pathlib import Path
import json
import time

import numpy as np
from scipy.ndimage import gaussian_filter

from .data import MANIFEST, MARKED, ROOT, study_field
from .encoder import extract_cache, identity, load_encoder, open_cache, predict_from_tokens, sha256
from .engine import root_for, verify_committed_artifacts
from .evidence import reference, area_cutoff, profile_evidence, profile_fits
from .geometry import routes, comparison
from .ledger import Ledger
from .methods import predict
from .model_state import load_fitted
from .smoothing import write_record
from .supervision import lock_controller


def common_sites(ref, target, offset):
    translated = ref['centres'] + offset
    keep = np.array([profile_fits(c,n,ref['pitch'],target.shape)
                     for c,n in zip(translated,ref['normals'])],dtype=bool)
    shared = {k:np.asarray(ref[k])[keep] for k in ('centres','normals','strata')}
    shared.update(ids=[i for i,k in zip(ref['ids'],keep) if k],pitch=ref['pitch'],smooth=ref['smooth'],
                  exclusions={'repeat_boundary':int((~keep).sum())})
    other = dict(shared,centres=translated[keep],
                 smooth=gaussian_filter(target.astype(np.float64),10/ref['pitch'],mode='reflect'))
    return shared, other


def joint_routes(first, second, triples, offset):
    shifted = triples + offset
    valid = np.all((shifted[:,:2]>=0)&(shifted[:,:2]<=np.asarray(second.shape)-1),axis=(1,2,3))
    a = comparison(first,triples[valid])[0]
    b = comparison(second,shifted[valid])[0]
    labels = ('reflection','tie','original')
    table = {x:{y:0 for y in labels} for x in labels}
    for u,v in zip(a,b):
        table[labels[int(2*u)]][labels[int(2*v)]] += 1
    return dict(eligible=int(valid.sum()),choices=table)


def joint_profiles(first, second, refs):
    records = [profile_evidence(score,score,ref,area_cutoff(score,.02)[0])['records']
               for score,ref in zip((first,second),refs)]
    if [s['id'] for s in records[0]] != [s['id'] for s in records[1]]:
        raise ValueError('Repeat site alignment mismatch')
    shared = [(a,b) for a,b in zip(*records) if a['reached'] and b['reached']]
    def difference(key):
        return float(np.median([abs(a[key]-b[key]) for a,b in shared])) if shared else None
    return dict(eligible=len(records[0]),jointly_reached=len(shared),
                reach=len(shared)/len(records[0]) if records[0] else None,
                reference_contrast_difference=difference('reference_contrast'),
                selected_contrast_difference=difference('placed_contrast'))


def evaluate(study_id, weights):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config['profile']!='native-benchmark':
        raise ValueError('Repeat export requires a completed fixed benchmark')
    directory = root/'repeats'
    directory.mkdir(exist_ok=True)
    with (directory/'evaluation.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            if ledger.state()['state']!='complete':
                raise ValueError('Incomplete source run')
            verify_committed_artifacts(ledger)
            jobs = {(j['fold'],j['method']):j for j in ledger.rows('native')}
        finally:
            ledger.close()
        model = None
        if set(config['methods']) & {'E','W+E'}:
            encoder = config['encoder_identity']
            if identity(weights,encoder['checkpoint_sha256'])!=encoder:
                raise ValueError('Encoder identity mismatch')
            model = load_encoder(weights,encoder['checkpoint_sha256'])
        for pair in MANIFEST['repeat_translations']:
            source,target = pair['source'],pair['target']
            out = directory/f'{source}-{target}.json'
            if out.exists():
                old = json.loads(out.read_text())
                if old['implementation']!=sha256(__file__) or old['translation']!=pair:
                    raise ValueError('Changed repeat protocol')
                for receipt in old['methods'].values():
                    if sha256(directory/receipt['map'])!=receipt['sha256']:
                        raise ValueError('Corrupt repeat score')
                continue
            start,cpu = time.monotonic(),time.process_time()
            fold = MARKED[source]['group']
            offset = np.array([pair['add_row_px'],pair['add_col_px']])
            data = Path(config['data_root'])
            repeat, drawing, pitch = study_field(target,data)
            if drawing is not None or MANIFEST['fields'][target]['group']!=fold:
                raise ValueError('Invalid repeat target')
            if model is not None:
                cache = directory/'tokens'
                print('Extracting frozen tokens',target,flush=True)
                extract_cache(cache,repeat,encoder,model)
                tokens,_ = open_cache(cache,repeat,encoder)
            scores = {}
            for method in config['methods']:
                job = jobs[fold,method]
                receipt = json.loads(job['receipt'])
                fitted = load_fitted(root/'objects'/(receipt['fitted_state_hash']+'.npz'),'study')
                if fitted.method!=method:
                    raise ValueError('Head mismatch')
                score = (predict_from_tokens(tokens,repeat,pitch,fitted) if 'E' in method
                         else predict(repeat,pitch,fitted,'study'))
                path = directory/f'{target}-{method}.npy'
                np.save(path,score, allow_pickle=False)
                scores[method] = dict(map=path.name,sha256=sha256(path),parent=job['key'],
                                      threshold=receipt['threshold'],
                                      selected_pixels=int((score>=receipt['threshold']).sum()))
            image,truth,original_pitch = study_field(source,data)
            if not np.isclose(pitch,original_pitch):
                raise ValueError('Repeat pitches disagree')
            ref = reference(image,truth,original_pitch)
            triples = np.array(list(routes(ref['paths'],original_pitch,shape=image.shape)))
            refs = common_sites(ref,repeat,offset)
            for method,state in scores.items():
                with np.load(root/'objects'/(jobs[fold,method]['artifact_hash']+'.npz'),allow_pickle=False) as archive:
                    first = archive[source]
                second = np.load(directory/state['map'],allow_pickle=False)
                state['routes'] = joint_routes(first,second,triples,offset)
                if state['routes']['eligible']!=pair['eligible_route_count']:
                    raise ValueError('Repeat route inventory differs from manifest')
                state['profiles'] = joint_profiles(first,second,refs)
                print(source,target,method,state['profiles'],flush=True)
            write_record(out,dict(translation=pair,methods=scores,implementation=sha256(__file__),
                                  wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu))
