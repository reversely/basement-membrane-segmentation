"""Import only authenticated, clean, single-image encoder tokens needed by a comparison."""
import json
import shutil

from . import encoder, grid_features, study_runtime
from .data import MANIFEST
from .ledger import canonical, digest_bytes
from .study_recipe import Procedure
from .study_roles import Split


def _targets(auth):
    for spec in auth['jobs']:
        split = Split(**spec['split'])
        for g in Procedure(**spec['procedure']).grids:
            for f in (*split.training,*split.targets):
                yield f,g
    request = auth['authorization']
    for task in request.get('batch',{}).values():
        if task['kind']=='profile':
            for g in Procedure(**request['plan']['procedures'][task['arm']]).grids:
                yield task['field'],g


def collect(queue, auth):
    required = {(f,g) for f,g in _targets(auth) if g!=(0,encoder.CORE)}
    if not required:
        return {}
    home = queue.root.parent
    caches = sorted({d for pattern in ('*/grid/features','*/overlap/features','*/grid-cache')
                     for d in home.glob(pattern) if d.is_dir() and d.resolve().is_relative_to(home.resolve())})
    target = queue.root/'grid-cache'
    target.mkdir(exist_ok=True)
    imported = {}
    for field,(offset,stride) in sorted(required):
        raw = MANIFEST['fields'][field]['image']['sha256_uint8_c_order']
        inputs = dict(image_sha256=raw,shape=MANIFEST['shape_yx'],encoder=queue.config['encoder_identity'],
                      translation=[offset,offset],stride=stride,implementation=encoder.sha256(grid_features.__file__))
        key = digest_bytes(canonical(inputs).encode())
        if (target/(key+'.json')).exists():
            continue
        for cache in caches:
            source = cache/(key+'.json')
            if cache==target or not source.is_file():
                continue
            meta = json.loads(source.read_text(encoding='utf-8'))
            array = source.with_suffix('.npy')
            if (meta['inputs']!=inputs or array.is_symlink() or source.is_symlink()
                    or encoder.sha256(array)!=meta['sha256']):
                raise ValueError('Unverified clean encoder cache '+key)
            dest = target/(key+'.partial.npy')
            shutil.copyfile(array,dest)
            if encoder.sha256(dest)!=meta['sha256']:
                raise ValueError('Encoder tokens changed during transfer')
            dest.replace(target/array.name)
            record = dict(inputs=inputs,sha256=meta['sha256'],tiles=meta['tiles'])
            study_runtime.atomic(target/source.name,record)
            imported[key] = dict(field=field,offset=offset,stride=stride,identity=meta['sha256'])
            break
    return imported
