"""Independent numeric contract checks for submitted feature modules."""
import json
import math
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np

from .isolation import run_numeric
from .research import canonical, digest

# This runner produces arrays only. A candidate can alter its own process, so
# neither a worker's assertions nor its claimed success are evaluator evidence.
CONTRACT = '''import importlib.util,sys
import numpy as np
def load(name, path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
candidate=load('candidate',sys.argv[1])
y,x=np.indices((48,64));image=((17*x+9*y+(x*y)%53)%256).astype(np.uint8)
outputs={}
for name,frame,pitch in [('asymmetric',image,5.51),('rotated',np.rot90(image).copy(),5.51),
                         ('uniform',np.full((48,64),127,dtype=np.uint8),3.377),
                         ('border',np.pad(image[8:32,9:41],8,mode='reflect'),15.61)]:
    outputs[name]=candidate.features(frame.copy(),pitch)
    outputs[name+'_repeat']=candidate.features(frame.copy(),pitch)
np.savez('features.npz',**outputs)
'''


def checked_arrays(path, dimension=None):
    shapes = {'asymmetric': (48, 64), 'rotated': (64, 48), 'uniform': (48, 64), 'border': (40, 48)}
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
            raise ValueError('Candidate omitted or added fixture outputs')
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


def validate_submission(store, revision, root):
    row = store.db.execute('SELECT * FROM submissions WHERE revision=?', (revision,)).fetchone()
    if not row:
        raise ValueError('Unknown revision')
    brief_row = store.db.execute('SELECT * FROM briefs WHERE id=?', (row['brief'],)).fetchone()
    brief = json.loads(brief_row['payload'])
    patch, tests = json.loads(row['patch']), json.loads(row['tests'])
    if digest({'brief': row['brief'], 'parent': brief['parent_hash'], 'patch': patch, 'tests': tests}) != revision:
        raise ValueError('Submitted source digest mismatch')
    if brief['write_scope'] != ['candidate.py']:
        raise ValueError('Feature build currently requires the candidate.py scope')
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='build-', dir=root) as temporary:
        directory = Path(temporary)
        source, output = directory/'source', directory/'output'
        source.mkdir()
        (source/'parent.py').write_text(brief['parent_files']['candidate.py'])
        (source/'candidate.py').write_text(patch['candidate.py'])
        (source/'contract.py').write_text(CONTRACT)
        (source/'contract.json').write_text(canonical(brief['contract']))
        for name, content in tests.items():
            destination = source/name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content)
        arrays = {}
        contract_logs = {}
        for module in ('parent', 'candidate'):
            destination = directory/module
            result = run_numeric([sys.executable, source/'contract.py', source/(module+'.py')],
                                 [source], destination, timeout=60)
            if result['returncode']:
                return {'passed': False, 'revision': revision, 'stage': module+'_execution', 'log': result['log']}
            contract_logs[module] = result['log']
            try:
                arrays[module] = checked_arrays(destination/'features.npz',
                                                 brief['contract']['feature_dimension'] if module=='candidate' else None)
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                return {'passed': False, 'revision': revision, 'stage': 'trusted_contract', 'log': str(exc)}
        changed = any(arrays['parent'][name].shape != value.shape or
                      not np.allclose(arrays['parent'][name], value, atol=1e-7, rtol=1e-7)
                      for name, value in arrays['candidate'].items())
        if not changed:
            return {'passed': False, 'revision': revision, 'stage': 'trusted_contract',
                    'log': 'Semantically unchanged feature implementation'}
        if brief['contract'].get('operator') == 'W-no500':
            from .methods import _native
            y, x = np.indices((48, 64))
            image = ((17*x+9*y+(x*y)%53)%256).astype(np.uint8)
            frames = {'asymmetric': (image, 5.51), 'rotated': (np.rot90(image).copy(), 5.51),
                      'uniform': (np.full((48, 64), 127, dtype=np.uint8), 3.377),
                      'border': (np.pad(image[8:32, 9:41], 8, mode='reflect'), 15.61)}
            for name, (frame, pitch) in frames.items():
                expected = _native(frame, pitch, 'W-no500')
                if not np.allclose(arrays['candidate'][name], expected, atol=2e-6, rtol=2e-6):
                    return {'passed': False, 'revision': revision, 'stage': 'operator_contract',
                            'log': 'No-500 features differ from the fixed feature recipe: '+name}
        checks = run_numeric([sys.executable, '-c',
                              'import sys;sys.path.insert(0,sys.argv[1]);import pytest;raise SystemExit(pytest.main(sys.argv[2:]))',
                              str(source), '-q', '-p', 'no:cacheprovider',
                              '-c', '/dev/null', '--rootdir', str(source), '--confcutdir', str(source), str(source/'tests')],
                             [source], output, timeout=60)
        if checks['returncode']:
            return {'passed': False, 'revision': revision, 'stage': 'candidate_tests', 'log': checks['log']}
        # Persist only verified source and logs, never untrusted pickles.
        artifact = root/revision
        artifact.mkdir(exist_ok=False)
        shutil.copytree(source, artifact/'source')
        (artifact/'validation.json').write_text(canonical({'contract': contract_logs, 'tests': checks['log']}))
        result = {'passed': True, 'revision': revision, 'stage': 'verified',
                  'contract_digest': digest(CONTRACT), 'artifact': str(artifact)}
        return result
