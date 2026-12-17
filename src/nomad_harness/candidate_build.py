"""Independent numeric contract checks for submitted feature modules."""
import json
import math
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from .isolation import run_numeric
from .research import _sources, canonical, digest

# This runner produces arrays only. A candidate can alter its own process, so
# neither a worker's assertions nor its claimed success are evaluator evidence.
CONTRACT = '''import importlib.util,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
def load(name, path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
with np.load(sys.argv[2],allow_pickle=False) as archive:
    pitch=archive['pitch'].item()
    frames={k:archive[k] for k in archive.files if k!='pitch'}
candidate=load('candidate',sys.argv[1])
outputs={}
for name,frame in frames.items():
    outputs[name]=candidate.features(frame.copy(),pitch)
    outputs[name+'_repeat']=candidate.features(frame.copy(),pitch)
np.savez('features.npz',**outputs)
'''


def build_frames(image,pitch):
    """Read asymmetric, rotated, boundary and constant patches from an authorized image."""
    if image.dtype!=np.uint8 or image.ndim!=2 or not 0<pitch<np.inf:
        raise ValueError('A clean calibrated image is required')
    height,width = image.shape
    h,w = min(height//2,round(1000/pitch)),min(width//2,round(1500/pitch))
    y,x = (height-h)//2,(width-w)//2
    centre = image[y:y+h,x:x+w].copy()
    uniform = None
    size = 2
    while size<=min(h,w):
        equal = ndi.minimum_filter(image,size)==ndi.maximum_filter(image,size)
        indices = np.flatnonzero(equal[size//2:height-size//2+1,size//2:width-size//2+1])
        if not len(indices):
            break
        row,column = divmod(int(indices[0]),width-size+1)
        uniform = image[row:row+size,column:column+size].copy()
        size *= 2
    if uniform is None or np.ptp(uniform)!=0 or np.ptp(centre)==0:
        raise ValueError('Missing usable constant or asymmetric image patch')
    return dict(asymmetric=centre,rotated=np.rot90(centre).copy(),
                uniform=uniform,border=image[:h,:w].copy())


def checked_arrays(path, shapes, dimension=None):
    expected = {suffix for name in shapes for suffix in (name, name+'_repeat')}
    if Path(path).is_symlink():
        raise ValueError('Candidate outputs must be regular files')
    with zipfile.ZipFile(path) as archive:
        if len(archive.infolist()) != len(expected) or sum(x.file_size for x in archive.infolist()) > 64*1024**2:
            raise ValueError('Candidate feature archive exceeds the bounded contract')
        for member in archive.infolist():
            if member.filename not in {name+'.npy' for name in expected}:
                raise ValueError('Invalid numeric archive member')
            with archive.open(member) as stream:
                version = np.lib.format.read_magic(stream)
                if version not in ((1, 0), (2, 0)):
                    raise ValueError('Unsupported numeric archive format')
                reader = np.lib.format.read_array_header_1_0 if version == (1, 0) else np.lib.format.read_array_header_2_0
                shape, _, dtype = reader(stream)
                if dtype.hasobject or dtype.kind not in 'fiu' or len(shape) != 3:
                    raise ValueError('Invalid numeric archive dtype or rank')
                size = math.prod(shape)*dtype.itemsize
                if size > 16*1024**2 or size+stream.tell() != member.file_size:
                    raise ValueError('Numeric archive header disagrees with bounded payload')
    with np.load(path, allow_pickle=False) as archive:
        if set(archive.files) != expected:
            raise ValueError('Candidate omitted or added contract outputs')
        arrays = {name: archive[name] for name in expected}
    for name, shape in shapes.items():
        array = arrays[name]
        if array.ndim != 3 or array.shape[:2] != shape or not np.isfinite(array).all():
            raise ValueError('Invalid feature array: '+name)
        if dimension is not None and (array.shape[2] != dimension or array.dtype != np.float32):
            raise ValueError('Candidate feature dimension or dtype mismatch: '+name)
        if not np.array_equal(array, arrays[name+'_repeat']):
            raise ValueError('Candidate is nondeterministic: '+name)
    return arrays


def validate_submission(store, revision, root, *, image, pitch):
    row = store.db.execute('SELECT * FROM submissions WHERE revision=?', (revision,)).fetchone()
    if not row:
        raise ValueError('Unknown revision')
    brief_row = store.db.execute('SELECT * FROM briefs WHERE id=?', (row['brief'],)).fetchone()
    brief = json.loads(brief_row['payload'])
    tests = json.loads(row['tests'])
    sources = _sources(row['brief'],brief,row)
    if brief['write_scope'] != ['candidate.py']:
        raise ValueError('Feature build currently requires the candidate.py scope')
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    frames = build_frames(image,pitch)
    shapes = {name:x.shape for name,x in frames.items()}
    with tempfile.TemporaryDirectory(prefix='build-', dir=root) as temporary:
        directory = Path(temporary)
        source, output = directory/'source', directory/'output'
        source.mkdir()
        inputs = directory/'patches.npz'
        np.savez(inputs,pitch=pitch,**frames)
        for name,content in sources['parent'].items():
            if name=='candidate.py':
                continue
            if name!='support.py':
                raise ValueError('Unrecognized frozen support module')
            (source/name).write_text(content,encoding='utf-8',newline='\n')
        for role,files in sources.items():
            (source/(role+'.py')).write_text(files['candidate.py'],encoding='utf-8',newline='\n')
        (source/'contract.py').write_text(CONTRACT)
        (source/'contract.json').write_text(canonical(brief['contract']))
        for name, content in tests.items():
            destination = source/name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content,encoding='utf-8',newline='\n')
        arrays = {}
        contract_logs = {}
        costs = {}
        for module in sources:
            destination = directory/module
            result = run_numeric([sys.executable, source/'contract.py', source/(module+'.py'),inputs],
                                 [source,inputs], destination, timeout=60)
            if result['returncode']:
                return {'passed': False, 'revision': revision, 'stage': module+'_execution', 'log': result['log']}
            costs[module] = {k:v for k,v in result.items() if k.endswith('_seconds')}
            contract_logs[module] = result['log']
            try:
                arrays[module] = checked_arrays(destination/'features.npz',shapes,
                                                 brief['contract']['feature_dimension'] if module=='candidate' else None)
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                return {'passed': False, 'revision': revision, 'stage': 'trusted_contract', 'log': str(exc)}
        changed = any(arrays['parent'][name].shape != value.shape or
                      not np.allclose(arrays['parent'][name], value, atol=1e-7, rtol=1e-7)
                      for name, value in arrays['candidate'].items())
        if not changed:
            return {'passed': False, 'revision': revision, 'stage': 'trusted_contract',
                    'log': 'Semantically unchanged feature implementation'}
        operators = {'candidate':brief['contract'].get('operator'),
                     'parent':brief['contract'].get('parent_operator')}
        if 'control' in sources:
            operators['control'] = brief['contract']['control']['operator']
        for role,operator in operators.items():
            if operator is None:
                continue
            if operator not in ('L','W','W-no500','B-local','B-global'):
                raise ValueError('Missing trusted contract for '+operator)
            from .methods import _native
            for name, frame in frames.items():
                expected = _native(frame, pitch, operator)
                actual = arrays[role][name]
                if (actual.shape!=expected.shape or actual.dtype!=expected.dtype
                        or not np.allclose(actual, expected, atol=2e-6, rtol=2e-6)):
                    return {'passed': False, 'revision': revision, 'stage': 'operator_contract',
                            'log': role+' differs from the authorized feature recipe on '+name}
        checks = run_numeric([sys.executable, '-c',
                              'import os,sys;sys.path.insert(0,sys.argv[1]);'
                              'os.environ["NOMAD_TEST_PATCHES"]=sys.argv[2];'
                              'import pytest;raise SystemExit(pytest.main(sys.argv[3:]))',
                              str(source), str(inputs), '-q', '-p', 'no:cacheprovider',
                              '-c', os.devnull, '--rootdir', str(source), '--confcutdir', str(source), str(source/'tests')],
                             [source,inputs], output, timeout=60)
        if checks['returncode']:
            return {'passed': False, 'revision': revision, 'stage': 'candidate_tests', 'log': checks['log']}
        costs['tests'] = {k:v for k,v in checks.items() if k.endswith('_seconds')}
        # Persist only verified source and logs, never untrusted pickles.
        artifact = root/revision
        staged = directory/'validated'
        staged.mkdir()
        shutil.copytree(source, staged/'source')
        (staged/'validation.json').write_text(canonical({'contract': contract_logs, 'tests': checks['log'],
                                                        'usage':costs}),encoding='utf-8')
        staged.rename(artifact)
        result = {'passed': True, 'revision': revision, 'stage': 'verified',
                  'usage':costs,
                  'contract_digest': digest(dict(runner=CONTRACT,terms=brief['contract'])),
                  'sources':{k:digest(v) for k,v in sources.items()}, 'artifact': str(artifact)}
        return result
