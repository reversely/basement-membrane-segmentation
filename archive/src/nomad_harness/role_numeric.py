"""Trusted side of numeric feature fitting. Candidate modules are never imported here."""
from contextlib import contextmanager
from pathlib import Path
import shutil
import sys
import tempfile
import time
import zipfile

import numpy as np
from sklearn.preprocessing import StandardScaler

from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .encoder import sha256
from .isolation import run_numeric
from .ledger import digest_bytes
from .methods import features_dim, predict, sample_indices, _native
from .metrics import calibrate
from .model_state import load_fitted
from .research import digest


HERE = Path(__file__).parent
POLICY = ('methods.py','metrics.py','model_state.py')
SHAPE = tuple(MANIFEST['shape_yx'])


def check_header(stream,size,shape,dtype):
    version = np.lib.format.read_magic(stream)
    if version!=(1,0):
        raise ValueError('Unexpected numeric container version')
    actual,fortran,kind = np.lib.format.read_array_header_1_0(stream)
    if (actual!=shape or fortran or kind!=np.dtype(dtype) or kind.hasobject
            or stream.tell()+int(np.prod(shape))*kind.itemsize!=size):
        raise ValueError('Unexpected numeric schema or payload length')


def array(path,shape,dtype):
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink!=1:
        raise ValueError('Missing or linked worker output')
    with path.open('rb') as stream:
        check_header(stream,path.stat().st_size,shape,dtype)
        stream.seek(0)
        value = np.load(stream,allow_pickle=False)
    if not np.isfinite(value).all():
        raise ValueError('Nonfinite numeric output')
    return value


def checked_model(path,operator):
    d = features_dim(operator,'study')
    schema = dict(method=((),np.asarray(operator).dtype),mean=((d,),np.float64),
                  scale=((d,),np.float64),coefficients=((1,d),np.float64),
                  intercept=((1,),np.float64),iterations=((1,),np.int32))
    if path.is_symlink() or not path.is_file() or path.stat().st_size>1024**2:
        raise ValueError('Invalid fitted model file')
    with zipfile.ZipFile(path) as files:
        if sorted(files.namelist())!=sorted(name+'.npy' for name in schema):
            raise ValueError('Unexpected model members')
        for name,(shape,dtype) in schema.items():
            member = files.getinfo(name+'.npy')
            if member.file_size>1024**2:
                raise ValueError('Unbounded fitted state')
            with files.open(member) as stream:
                check_header(stream,member.file_size,shape,dtype)
    model = load_fitted(path,'study')
    if model.method!=operator or not 0<int(model.head.n_iter_[0])<1000:
        raise ValueError('Incorrect model identity or convergence')
    return model


def recipe():
    names = (*POLICY,'role_numeric.py','feature_worker.py','isolation.py')
    if sys.platform=='win32':
        names += ('windows_numeric.py',)
    return {n:sha256(HERE/n) for n in names}


@contextmanager
def materialize(storage,files):
    """Return only the two authorized input mounts and a fresh output directory."""
    if set(files)!={'candidate.py','support.py'}:
        raise ValueError('Invalid feature-worker source set')
    storage.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=storage,prefix='job-') as temp:
        directory = Path(temp)
        bundle,data,out = [directory/name for name in ('source','data','out')]
        policy = bundle/'policy'
        policy.mkdir(parents=True)
        data.mkdir()
        for name in POLICY:
            shutil.copyfile(HERE/name,policy/name)
        shutil.copyfile(HERE/'feature_worker.py',bundle/'worker.py')
        for name,content in files.items():
            (bundle/name).write_text(content,encoding='utf-8',newline='\n')
        yield bundle,data,out


def invoke(bundle,data,out,role,operator,timeout,allowed):
    if role not in ('fit','infer'):
        raise ValueError('Unknown numeric role')
    args = [sys.executable,bundle/'worker.py',role,data]
    if role=='fit':
        args.append(operator)
    event = run_numeric(args,[bundle,data],out,timeout=timeout)
    if event['returncode']:
        raise RuntimeError(f"Isolated {role} failed ({event['returncode']}) "+event['log'][-1500:])
    if {p.name for p in out.iterdir()}!=set(allowed)|{'worker.log'}:
        raise ValueError('Missing or additional worker outputs')
    return dict(role=role,**{k:v for k,v in event.items() if k.endswith('_seconds')},
                input_bytes=sum(p.stat().st_size for p in data.iterdir()),
                output_bytes=sum(p.stat().st_size for p in out.iterdir()))


def publish(objects,source):
    objects.mkdir(exist_ok=True,parents=True)
    key = sha256(source)
    path = objects/(key+source.suffix)
    if not path.exists():
        source.replace(path)
    if sha256(path)!=key:
        raise ValueError('Object collision')
    return key


def training_fields(sealed,validation):
    if validation not in GROUPS or sealed==validation or (sealed is not None and sealed not in GROUPS):
        raise ValueError('Invalid fit partition')
    return [field for field,spec in MARKED.items() if spec['group'] not in (sealed,validation)]


def validate_model(model,operator,threshold,train,locations,out,root):
    """Verify feature statistics, training-map semantics and the full threshold sweep."""
    sampled,masks,scores = [],{},{}
    for i,field in enumerate(train):
        image,mask,pitch = study_field(field,root)
        inputs = _native(image,pitch,operator)
        sampled.append(inputs.reshape(-1,inputs.shape[-1])[locations[field]])
        del inputs
        received = array(out/f'plane-{i}.npy',SHAPE,np.float32)
        baseline = predict(image,pitch,model,'study')
        if not np.array_equal(received,baseline):
            raise ValueError('Training scores differ from the bound feature recipe')
        scores[field] = received
        masks[field] = mask
    expected = StandardScaler().fit(np.concatenate(sampled))
    if (not np.array_equal(expected.mean_,model.scaler.mean_) or
            not np.array_equal(expected.scale_,model.scaler.scale_)):
        raise ValueError('Training scaler changed')
    if calibrate(scores,masks,{f:MARKED[f]['group'] for f in train})!=threshold:
        raise ValueError('Changed training threshold')
    return {f:digest_bytes(v.tobytes()) for f,v in scores.items()}


def fit(config,storage,files,operator,sealed,validation,offset=0):
    start,cpu = time.monotonic(),time.process_time()
    train = training_fields(sealed,validation)
    regions = sorted({MARKED[f]['group'] for f in train})
    with materialize(storage,files) as (bundle,data,out):
        locations = {}
        root = Path(config['data_root'])
        for i,field in enumerate(train):
            image,mask,pitch = study_field(field,root)
            indices = sample_indices(mask,'study',int(field[1:])+offset)
            if indices.size!=8192:
                raise ValueError('Missing balanced training samples')
            locations[field] = indices
            np.savez(data/f'plane-{i}.npz',image=image,pitch=pitch,mask=mask,
                     group=regions.index(MARKED[field]['group']),coordinates=indices)
        allowed = ['state.npz','threshold.npy',*[f'plane-{i}.npy' for i in range(len(train))]]
        usage = invoke(bundle,data,out,'fit',operator,config['worker_timeout_seconds'],allowed)
        model = checked_model(out/'state.npz',operator)
        threshold = array(out/'threshold.npy',(),np.float64).item()
        checksums = validate_model(model,operator,threshold,train,locations,out,root)
        fitted = publish(storage/'objects',out/'state.npz')
        coordinate_digest = digest({f:v.tolist() for f,v in locations.items()})
        return dict(operator=operator,source=digest(files),recipe=recipe(),fit=fitted,seed_offset=offset,
                    threshold=threshold,iterations=int(model.head.n_iter_[0]),training=train,
                    sealed=sealed,validation=validation,coordinates=coordinate_digest,training_maps=checksums,
                    usage=usage,cpu_seconds=time.process_time()-cpu+usage['cpu_seconds'],
                    seconds=time.monotonic()-start)


def infer(config,storage,files,fit_record,field):
    start,cpu = time.monotonic(),time.process_time()
    spec = MARKED[field]
    if (spec['group']!=fit_record['validation'] or spec['group']==fit_record['sealed']
            or field in fit_record['training'] or digest(files)!=fit_record['source']
            or fit_record['recipe']!=recipe()):
        raise ValueError('Mismatched inference grant')
    state = storage/'objects'/(fit_record['fit']+'.npz')
    if sha256(state)!=fit_record['fit']:
        raise ValueError('Changed isolated model')
    operator = fit_record['operator']
    model = checked_model(state,operator)
    with materialize(storage,files) as (bundle,data,out):
        image = _read_array(Path(config['data_root']),spec['image'],SHAPE)
        pitch = spec['image']['axis_i_step_nm']
        np.savez(data/'input.npz',image=image,pitch=pitch)
        shutil.copyfile(state,data/'state.npz')
        np.save(data/'threshold.npy',np.asarray(fit_record['threshold'],dtype=np.float64),allow_pickle=False)
        usage = invoke(bundle,data,out,'infer',operator,config['worker_timeout_seconds'],['score.npy','mask.npy'])
        score = array(out/'score.npy',SHAPE,np.float32)
        mask = array(out/'mask.npy',SHAPE,np.bool_)
        if (not np.array_equal(mask,score>=fit_record['threshold'])
                or not np.array_equal(score,predict(image,pitch,model,'study'))):
            raise ValueError('Isolated inference failed independent prediction check')
        artifact = publish(storage/'objects',out/'score.npy')
        binary = publish(storage/'objects',out/'mask.npy')
        return dict(field=field,model=fit_record['fit'],score=artifact,mask=binary,
                    usage=usage,cpu_seconds=time.process_time()-cpu+usage['cpu_seconds'],
                    seconds=time.monotonic()-start)
