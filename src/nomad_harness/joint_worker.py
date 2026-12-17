"""Separate training and clean-image inference entry points for built-in joint heads."""
import json
import sys
import time
from pathlib import Path

import numpy as np

from . import joint
from .data import MANIFEST, MARKED, _read_array, study_field
from .encoder import open_cache, sha256
from .ledger import canonical
from .methods import fit, sample_indices
from .metrics import calibrate
from .provenance import verify_runtime


def train(request, work):
    data = Path(request['data_root'])
    method = request['method']
    training = request['fields']
    if len(set(training))!=len(training):
        raise ValueError('Repeated training field')
    samples,coordinates,cache = [],{},{}
    for field in training:
        print('Sampling',method,field,flush=True)
        image,mask,pitch = study_field(field,data)
        indices = sample_indices(mask,'study',int(field[1:])+request['seed_offset'])
        if len(indices)!=8192:
            raise ValueError('Incomplete stratified sample')
        tokens,metadata = open_cache(request['encoder_cache'],image,request['encoder_identity'])
        cache[field] = metadata['sha256']
        samples.append((joint.sample(method,tokens,image,pitch,indices),mask.ravel()[indices].astype(int)))
        coordinates[field] = indices.tolist()
    model = fit(samples,method)
    iterations = int(model.head.n_iter_[0])
    if iterations>=model.head.max_iter:
        raise ValueError('Joint head did not converge')
    joint.LinearHead.from_model(model).save(work/'state.npz')
    head = joint.LinearHead.load(work/'state.npz')
    scores,truth = {},{}
    for field,(sample,_) in zip(training,samples):
        print('Calibrating',method,field,flush=True)
        image,truth[field],pitch = study_field(field,data)
        tokens,metadata = open_cache(request['encoder_cache'],image,request['encoder_identity'])
        if metadata['sha256']!=cache[field]:
            raise ValueError('Training inputs changed during calibration')
        scores[field] = joint.predict(head,tokens,image,pitch)
        direct = model.head.decision_function(model.scaler.transform(sample))
        # Float32 projection and interpolation are linear but reorder arithmetic.
        np.testing.assert_allclose(scores[field].ravel()[coordinates[field]],direct,atol=2e-5,rtol=2e-5)
    threshold = calibrate(scores,truth,{f:MARKED[f]['group'] for f in training})
    return dict(train_fields=training,training_coordinates=coordinates,feature_cache_hashes=cache,
                threshold=threshold,iterations=iterations,fitted_state_hash=sha256(work/'state.npz'))


def infer(request,work):
    head = joint.LinearHead.load(work/'state.npz')
    if request['fitted_state_hash']!=sha256(work/'state.npz') or head.method!=request['method']:
        raise ValueError('Unexpected trained head')
    scores,cache = {},{}
    for field in request['fields']:
        print('Predicting',head.method,field,flush=True)
        spec = MARKED[field]['image']
        image = _read_array(Path(request['data_root']),spec,tuple(MANIFEST['shape_yx']))
        tokens,metadata = open_cache(request['encoder_cache'],image,request['encoder_identity'])
        cache[field] = metadata['sha256']
        scores[field] = joint.predict(head,tokens,image,spec['axis_i_step_nm'])
    np.savez_compressed(work/'scores.npz',**scores)
    return dict(validation_fields=request['fields'],feature_cache_hashes=cache)


def main(role, path):
    started = time.monotonic()
    work = path.parent
    request = json.loads(path.read_text())
    verify_runtime(request['runtime'])
    if request['operator']!=sha256(joint.__file__) or request['worker']!=sha256(__file__):
        raise ValueError('Joint operator revision changed')
    record = {'train':train,'infer':infer}[role](request,work)
    record.update(wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time())
    (work/(role+'.receipt.json')).write_text(canonical(record))


if __name__=='__main__':
    main(sys.argv[1],Path(sys.argv[2]))
