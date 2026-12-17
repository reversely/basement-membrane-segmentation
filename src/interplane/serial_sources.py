"""Read a released SBF-SEM acquisition without importing the microscopy desk.

The published join batch selects one content-addressed collection. The clean
path only reads its metadata, the earlier detector's receipt and event 1 of
the original unmarked NeXus acquisitions. Only the post-lock evaluator calls
truth() and baseline().
"""
from contextlib import closing
import hashlib
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import sqlite3

import h5py
import numpy as np


RELEASE = Path(__file__).resolve().parents[2]/'docs'/'progress'/'microscopy-join.json'


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _digest(value):
    # Same canonical representation as microscopy.store.packed.
    return _sha(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def _identity(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('Expected a published SHA-256 identity')
    return value


def _blob(root, relative, expected):
    path = root/relative
    if path.resolve(strict=True) != path:
        raise ValueError('Acquisition or product redirects outside its registered location')
    data = path.read_bytes()
    if _sha(data) != expected:
        raise ValueError('Changed serial evidence: '+relative)
    return data


def _published(batch):
    if not isinstance(batch, str) or not batch:
        raise ValueError('A published microscopy batch is required')
    with RELEASE.open(encoding='utf-8') as stream:
        rows = [r for r in json.load(stream).values() if isinstance(r, dict) and r.get('batch') == batch]
    if len(rows) != 1 or not rows[0].get('masks'):
        raise ValueError('Unknown or ambiguous microscopy release')
    return rows[0]


def _collection(root, release):
    # Only the published workspace is admissible. Avoid mutable UI revisions,
    # current selections, and any inferred correspondence to TEM material.
    uri = (root/'workspace.sqlite').as_uri()+'?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        row = db.execute("""
            SELECT c.manifest, a.plan, json_extract(a.result, '$.frozen'),
                   json_extract(a.result, '$.predictions')
            FROM collections c JOIN analysis a ON a.workspace=c.id
            WHERE c.id=? AND a.id=? AND a.state='completed'
        """, (release['workspace'], release['batch'])).fetchone()
    if row is None:
        raise ValueError('Missing completed acquisition batch')
    manifest, plan, pool, predictions = row
    workspace = release['workspace']
    if _sha(manifest.encode())[:24] != workspace:
        raise ValueError('Acquisition manifest does not match the published collection')
    plan, predictions = json.loads(plan), json.loads(predictions)
    if (plan['workspace'] != workspace or plan['operator'] != release['operator']
            or _digest(plan['files']) != release['operator'] or pool != release['pool']
            or len(predictions) != release['predictions']):
        raise ValueError('Microscopy batch differs from its publication')
    return json.loads(manifest), plan, predictions


def _acquisition(row, batch, *, marked=False):
    name = row['name']
    if not re.fullmatch('[0-9]+', name) or row['bits'] != 8 or row['calibration'] != 'NeXus axes':
        raise ValueError('Expected an original calibrated serial acquisition')
    shape = [row['height'], row['width']]
    pitch = row['pitch']
    if (any(type(n) is not int or n <= 0 for n in shape) or len(pitch) != 2
            or any(type(v) not in (float, int) or not np.isfinite(v) or v <= 0 for v in pitch)):
        raise ValueError('Invalid serial dimensions or lateral calibration')
    array = row['drawing' if marked else 'array']
    identity = _identity(array.split('-')[0])
    if array != f"{identity}-{row['width']}x{row['height']}-1":
        raise ValueError('Native image dimensions disagree with the stored array identity')
    prefix = 'drawing_' if marked else ''
    filename = PurePosixPath(row[prefix+'source']).name
    if not filename.endswith('.nxs') or '\\' in filename:
        raise ValueError('Invalid NeXus source name')
    return dict(name=name, index=int(name), batch=batch, path='source/'+filename,
                sha256=_identity(row[prefix+'file_sha256']), array_sha256=identity,
                pitch_nm=pitch, shape=shape)


def _metadata(root, batch):
    release = _published(batch)
    manifest, plan, predictions = _collection(root, release)
    serial = [r for r in manifest['records'] if r['kind'] == 'SBF-SEM']
    planes = sorted((_acquisition(r, batch) for r in serial), key=lambda p:p['index'])
    if (not planes or [p['index'] for p in planes] != list(range(planes[0]['index'], planes[-1]['index']+1))
            or any(p['shape'] != planes[0]['shape'] or p['pitch_nm'] != planes[0]['pitch_nm'] for p in planes)
            or any(len({p[k] for p in planes}) != len(planes) for k in ('path', 'sha256', 'array_sha256'))):
        raise ValueError('Expected distinct consecutive faces of one calibrated stack')
    marked = [r for r in serial if r.get('drawing')]
    if len(marked) != 1:
        raise ValueError('Expected a single held drawing in the serial collection')
    row = marked[0]
    held = _acquisition(row, batch, marked=True)
    if any(held[k] == p[k] for k in ('path', 'sha256', 'array_sha256') for p in planes):
        raise ValueError('The held drawing aliases a clean image')
    name = row['name']
    if {r['name'] for r in serial} & release['masks'].keys() != {name}:
        raise ValueError('Release does not identify the same marked acquisition')
    published, receipt = release['masks'][name], predictions[name]
    if (published['drawing'] != row['drawing'] or published['prediction'] != receipt['product']
            or receipt['input'] != row['array'] or receipt['calibration'] != row['pitch']
            or receipt['model'] != plan['model'] or name in plan.get('released', {})):
        raise ValueError('The detector receipt is for a different product or acquisition')
    # This is the content key used by microscopy.acquire.segment. Verify the
    # receipt only. The mask in products/ stays unopened until evaluation.
    key = _digest([row['array'], row['pitch'], row['kind'], receipt['model'], receipt['operator']])
    receipt_path = 'predictions/'+key+'.json'
    receipt_sha = _digest(receipt)
    _blob(root, receipt_path, receipt_sha)
    product = _identity(receipt['product'])
    prior = dict(name=name, path='products/'+product+'.npz', sha256=product,
                 receipt_path=receipt_path, receipt_sha256=receipt_sha,
                 model=_identity(receipt['model']), operator=_identity(receipt['operator']),
                 pixels=receipt['pixels'])
    return dict(workspace=release['workspace'], batch=batch, operator=release['operator'],
                planes=planes, held=held, baseline=prior, step_nm=manifest.get('step_nm'))


def _native(root, record, *, marked=False):
    data = _blob(root, record['path'], record['sha256'])
    event = 'event2' if marked else 'event1'
    with h5py.File(BytesIO(data), 'r') as source:
        image = source['entry1/measurement/'+event+'/image1/image_2d']
        a = image['real'][()]
        if a.dtype != np.uint8 or list(a.shape) != record['shape']:
            raise ValueError('Invalid native plane')
        if marked:
            # The collection hashes 0/255 masks, independently of paint intensity.
            a = (a > 0).astype(np.uint8)*255
        else:
            for axis, n, step in zip(('axis_i', 'axis_j'), a.shape[::-1], record['pitch_nm'], strict=True):
                coordinates = image[axis]
                unit = coordinates.attrs['units']
                if isinstance(unit, bytes):
                    unit = unit.decode()
                factor = {'nm':1, 'um':1000, 'µm':1000}.get(unit)
                if (factor is None or coordinates.shape != (n,)
                        or not np.allclose(np.diff(coordinates[:])*factor, step, rtol=1e-5)):
                    raise ValueError('Different NeXus lateral calibration')
    if _sha(np.ascontiguousarray(a)) != record['array_sha256']:
        raise ValueError('Native array differs from the registered acquisition')
    return a


def inventory(root: Path, batch: str) -> dict:
    """Verify every clean plane. Return only portable source and release identities."""
    root = Path(root).resolve(strict=True)
    records = _metadata(root, batch)
    for record in records['planes']:
        _native(root, record)
    return records


def plane(root: Path, record: dict) -> np.ndarray:
    """Only an exact clean member may supply inference pixels, even on a standalone call."""
    root = Path(root).resolve(strict=True)
    registered = _metadata(root, record['batch'])['planes']
    if record not in registered:
        raise ValueError('Only a registered clean acquisition is eligible for inference')
    return _native(root, record)


def _locked(root, inventory):
    root = Path(root).resolve(strict=True)
    records = _metadata(root, inventory['batch'])
    if _digest(records) != _digest(inventory):
        raise ValueError('Evaluation sources changed after registration')
    return root, records


def truth(root: Path, inventory: dict) -> np.ndarray:
    """Post-lock only. Return the native bool drawing from its own marked NeXus acquisition."""
    root, records = _locked(root, inventory)
    return _native(root, records['held'], marked=True) > 0


def baseline(root: Path, inventory: dict) -> np.ndarray:
    """Post-lock only. Recover the published detector mask without refitting or thresholding."""
    root, records = _locked(root, inventory)
    prior = records['baseline']
    data = _blob(root, prior['path'], prior['sha256'])
    with np.load(BytesIO(data), allow_pickle=False) as archive:
        mask = archive['mask']
    if (mask.dtype != np.bool_ or list(mask.shape) != records['held']['shape']
            or int(mask.sum()) != prior['pixels']):
        raise ValueError('Baseline mask disagrees with the published detector receipt')
    return mask
