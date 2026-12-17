"""Download and verify the exact public NeXus inputs in the frozen manifest."""

import argparse
import concurrent.futures
import hashlib
import json
import shutil
from nomad_harness.download import download
import urllib.parse
from pathlib import Path

import h5py
import numpy as np

from nomad_harness.data import MANIFEST, study_field
from nomad_harness import challenge
from interplane.paths import locations

BASE = challenge.SOURCE['raw']
parser = argparse.ArgumentParser()
parser.add_argument('--data-root', type=Path, default=locations()['data'])
args = parser.parse_args()
args.data_root.mkdir(parents=True, exist_ok=True)
if shutil.disk_usage(args.data_root).free < 256 * 1024**2:
    raise SystemExit('Need at least 256 MiB free before fetching the audited inputs')
specs = [entry[role] for entry in MANIFEST['fields'].values() for role in ('image', 'drawing') if role in entry]


def fetch(spec):
    target = args.data_root / spec['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix('.nxs.download')
    if not target.exists():
        url = BASE + urllib.parse.quote(spec['path'])
        download(url, temporary)
        path = temporary
    else:
        path = target
    with h5py.File(path, 'r') as file:
        array = np.asarray(file[spec['dataset']])
        digest = hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()
        if array.shape != tuple(MANIFEST['shape_yx']) or array.dtype != np.uint8 or digest != spec['sha256_uint8_c_order']:
            raise ValueError(f'Array mismatch: {path}')
        if 'painted_pixels' in spec and np.count_nonzero(array) != spec['painted_pixels']:
            raise ValueError(f'Painted pixel mismatch: {path}')
    if path == temporary:
        temporary.rename(target)
    print('Verified', spec['path'], flush=True)
    return {'path': spec['path'], 'bytes': target.stat().st_size, 'array_sha256': digest}


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    records = list(pool.map(fetch, specs))
for field in MANIFEST['fields']:
    study_field(field, args.data_root)
report = {'source': BASE, 'files': records, 'fields_verified': len(MANIFEST['fields']),
          'drawing_fields': len(MANIFEST['annotated_targets']), 'array_and_calibration_checks': 'passed'}
(args.data_root / 'verified-inventory.json').write_text(json.dumps(report, indent=2))
print(f'All {len(records)} files verified; inventory: {args.data_root / "verified-inventory.json"}')

# The reference material is displayed verbatim, outside the model inputs.
challenge.fetch(locations()['state'])
