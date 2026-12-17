"""Bind the fixed context ranking pool to the original W selection and native acquisitions."""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
from zipfile import ZipFile

import numpy as np

from nomad_harness import encoder
from nomad_harness.data import MANIFEST, MARKED
from nomad_harness.trial_control import PUBLIC, read

from .paths import locations


ROOT = PUBLIC.parents[2]
MICROSCOPY = ROOT/'microscopy'
RELEASE = PUBLIC.parent/'microscopy-interplane.json'
REPLAY = PUBLIC.parent/'microscopy-interplane-reference.json'


def identity(payload):
    return sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def code():
    """The follow-up reproduced the original selections using its later source version."""
    original = read(RELEASE)
    replay = read(REPLAY)
    plan = original['plan']
    if (not original['locked_before_reveal'] or not original['held_groups_excluded']
            or not original['inverted_target_rows'] or replay['plan']['parent']!=original['study']
            or not replay['same_sites_and_2D_controls'] or identity(read(MICROSCOPY/'native_w.json'))!=plan['W']
            or any(replay['plan'][k]!=plan[k] for k in ('W','extent','group','input_arrays','sampling','grid'))):
        raise ValueError('The original acquisition set and W selector did not carry over')
    files = {}
    for k in ('interplane_inputs','acquire','conditional','sectioning','interplane_eval','patches'):
        h = files[k] = encoder.sha256(MICROSCOPY/(k+'.py'))
        if h!=replay['plan']['code'][k]:
            raise ValueError('Changed microscopy operator '+k)
    return dict(archive=original['archive']['sha256'],study=original['study'],lock=original['lock'],
                original=plan['code']['interplane_inputs'],replay=replay['study'],operators=files,
                weights=plan['W'])


def published():
    """Verify the original lock in the acquisition archive without reading an annotation."""
    original = read(RELEASE)
    binding = code()
    root = locations()['microscopy']
    archive = root/('evidence-'+binding['study']+'.zip')
    if (archive.name!=original['archive']['name'] or archive.resolve(strict=True)!=archive
            or archive.stat().st_size!=original['archive']['bytes'] or encoder.sha256(archive)!=binding['archive']):
        raise ValueError('Different interval archive')
    with ZipFile(archive) as bundle:
        export = json.loads(bundle.read('manifest.json'))
    fields = {r['name']:r for r in export['manifest']['records'] if r['kind']=='TEM'}
    ledger = export['ledger']
    lock, = [row for row in ledger if row['phase']=='locked']
    rows = [row for row in ledger if row['phase']=='prediction']
    plan, = [row['data'] for row in ledger if row['phase']=='plan']
    if (plan!=original['plan'] or export['study']!=binding['study'] or lock['hash']!=binding['lock']
            or identity(lock['data'])!=lock['hash'] or any(r['phase']=='reveal' and r['seq']<=lock['seq'] for r in ledger)
            or not set(fields)==set(lock['data'])==set(MANIFEST['fields'])==set(original['packets'])
            or len(rows)!=len(fields) or {r['name'] for r in rows}!=set(fields)):
        raise ValueError('The original prediction barrier is incomplete')
    result = {}
    for row in rows:
        f = row['name']
        data = row['data']
        source = fields[f]
        spec = MANIFEST['fields'][f]
        image = spec['image']
        packet = original['packets'][f]
        expected = image['sha256_uint8_c_order']+'-'+str(source['width'])+'x'+str(source['height'])+'-1'
        if (not row['seq']<lock['seq'] or identity(data)!=row['hash'] or row['hash']!=lock['data'][f]
                or packet['locked']!=row['hash'] or data['packet']!=packet['packet'] or data['field']!=f
                or not source['array']==plan['input_arrays'][f]==expected or source['bits']!=8
                or [source['height'],source['width']]!=MANIFEST['shape_yx']
                or not source['pitch']==data['pitch']==[image['axis_i_step_nm'],image['axis_j_step_nm']]
                or not data['group']==plan['group'][f]==spec['group']
                or data['footprint']['method']!=packet['site_selection']
                or len(data['sites'])!=data['footprint']['selected'] or bool(source.get('drawing'))!=(f in MARKED)):
            raise ValueError('Different W selection or acquisition '+f)
        request = dict(field=f,array=source['array'],fold=data['group'],pitch=data['pitch'],
                       extent=plan['extent'],stations=plan['grid']['stations'],W=binding['weights'],
                       shape=MANIFEST['shape_yx'])
        result[f] = dict(request=request,sites=data['sites'],footprint=data['footprint'],locked=row['hash'])
    return result


def candidates(record,charge=None):
    """Run the unmodified W selector using the locked microscopy dependencies."""
    request = record['request']
    process = subprocess.run(['uv','run','--locked','--project',str(MICROSCOPY),'python','-m',
                              'microscopy.context_candidates',str(locations()['microscopy'])],
                             cwd=ROOT,input=json.dumps(request).encode(),stdout=subprocess.PIPE,check=True,
                             env={k:v for k,v in os.environ.items() if k!='VIRTUAL_ENV'})
    with np.load(BytesIO(process.stdout),allow_pickle=False) as result:
        seconds = float(result['cpu_seconds'])
        if not np.isfinite(seconds) or seconds<0:
            raise ValueError('Invalid microscopy CPU charge')
        if charge is not None:
            charge(seconds)
        raster = result['image']
        w = result['scores']
        response = json.loads(str(result['record']))
    sites = response['sites']
    footprint = response['footprint']
    selected = record['footprint']['selected']
    if (raster.dtype!=np.uint8 or list(raster.shape)!=request['shape']
            or w.dtype!=np.float32 or w.shape!=raster.shape or not np.isfinite(w).all()
            or sha256(raster).hexdigest()!=record['footprint']['censored']
            or dict(footprint,selected=selected)!=record['footprint']
            or len(sites)!=footprint['eligible'] or sites[:selected]!=record['sites']):
        raise ValueError('Earlier context selection did not reproduce for '+request['field'])
    raster.flags.writeable = False
    w.flags.writeable = False
    return raster,sites,w
