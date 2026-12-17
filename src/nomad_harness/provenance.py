"""Identify scientific source and numerical runtime without machine-specific paths."""

import hashlib
import importlib.metadata
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCIENTIFIC = ('data.py', 'engine.py', 'ledger.py', 'methods.py', 'metrics.py',
              'worker.py', 'native_benchmark.py', 'geometry.py', 'model_state.py', 'provenance.py', 'encoder.py')


def runtime_identity():
    paths = [ROOT / 'src/nomad_harness' / name for name in SCIENTIFIC]
    paths += [ROOT / 'uv.lock', ROOT / 'docs/reference/nomad_inputs.json']
    paths += sorted((ROOT/'third_party/dinov2').rglob('*.py'))
    paths += [ROOT/'third_party/dinov2/SOURCE.json', ROOT/'config/encoder.json']
    return {'files': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in paths},
            'python': platform.python_version(), 'system': platform.system(),
            'architecture': platform.machine(),
            'packages': {name: importlib.metadata.version(name)
                         for name in ('numpy', 'scipy', 'scikit-learn', 'h5py')}}


def verify_runtime(expected):
    actual = runtime_identity()
    if actual != expected:
        raise ValueError('Scientific source or numerical runtime changed; restore the locked revision/environment or use a new study ID')
