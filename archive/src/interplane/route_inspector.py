"""Inspect a released route contest on the original native TEM lattice."""
from base64 import b64encode
import gzip
import json
from math import ceil
from pathlib import Path
from threading import Lock

import numpy as np

from nomad_harness import data, image_progress as images
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest, read, sha256, slug, source
from . import (curved_routes as routes, directional_gaps as gaps, internal_gaps,
               interruption_assessment, route_design, route_trial)


_READER = Lock()


def _record(root,design,identity,field,grid,phase,packet):
    receipt,_,folder = images._receipt(root,design,identity,field,field+'-'+grid,phase,
                                      images.score_rows(root,identity,phase))
    path = folder/'record.json.gz'
    if (receipt['result']!=packet or receipt['products']!={path.name:packet['sha256']}
            or path.resolve(strict=True)!=path or sha256(path)!=packet['sha256']):
        raise ValueError('Route artifact differs from its committed job')
    row = json.loads(gzip.decompress(path.read_bytes()))
    gaps._verify(row)
    return row


def _native(project,design,entry):
    """Resolve only the signed late arm and the measured evaluation inventory."""
    field,grid,fold = (entry[k] for k in ('field','grid','fold'))
    root,reg,release,identity = images._release(project,design['source_trial'])
    src = release['results']['predictions'][field]
    if (identity!=design['panel'] or release['result_digest']!=design['outcome']
            or reg['design']['study']!=design['study'] or digest(src)!=entry['prediction']
            or src['products'][grid]['late']['map']!=entry['map']):
        raise ValueError('The source prediction changed')
    score,threshold = images._gap_prediction(root,reg,release,identity,field,grid+'-late')
    archive,_,published,key = images._release(project,design['inventory'])
    images.score_rows(archive,key,'evaluate')
    if key!=design['registration'] or published['result_digest']!=design['result']:
        raise ValueError('Different omission inventory')
    inputs,late = route_trial.bindings(design)
    if inputs[field][grid]!=entry or threshold!=entry['threshold']:
        raise ValueError('Unverified field assignment or calibration')
    inventory,result = interruption_assessment._inventory(late,field,grid)
    mask = score>=threshold
    if (result!=design['result'] or inventory['receipt']!=entry['inventory']
            or inventory['source']['state']!=late['calibration'][fold]['late']['fitted_state_hash']
            or inventory['source']['prediction']!=src['prior']
            or inventory['score_sha256']!=gaps._hash(score) or inventory['mask_sha256']!=gaps._hash(mask)):
        raise ValueError('Frozen late prediction differs from the registered inventory')
    config = read(project/'.nomad'/slug(design['study'])/'config.json')
    base = Path(config['data_root'])
    ref = internal_gaps.reference(field,base)
    image = data._read_array(base,data.MARKED[field]['image'],ref.truth.shape)
    return image,mask,ref,inventory


def _choices(pool,internal):
    options,accepted = [],[]
    for pair in pool['pairs']:
        for row in pair['trials']:
            if row['reason']:
                continue
            a,b = (set(points)&internal for points in row['added'])
            options.append(dict(id=len(options),ends=pair['ends'],sag_pixels=row['sag_pixels'],
                                chord_nm=pair['chord_nm'],length_nm=row['length_nm'],area_nm2=row['area_nm2'],
                                added_pixels=row['counts'][0],shared=row['shared'],hits=[len(a),len(b)],
                                different=len(a^b)))
            accepted.append(row)
    return options,accepted


def _crop(pool,selected,row,image,mask,ref,internal):
    tips = np.asarray(pool['tips'],dtype=np.int64)[selected['ends']]
    paths = routes._mirror(*tips,selected['sag_pixels'])
    added = [p[~mask[tuple(p.T)]] for p in paths]
    if ([np.ravel_multi_index(p.T,mask.shape).tolist() for p in added]!=row['added']
            or not mask[tuple(tips.T)].all()):
        raise ValueError('Native paths do not reproduce the recorded additions')
    selected.update(tips=tips[:,::-1].tolist(),paths=[p[:,::-1].tolist() for p in paths],
                    added=[p[:,::-1].tolist() for p in added])
    coords = np.vstack(paths)
    margin = ceil(gaps.FLANK_NM/ref.pitch_nm)
    top,left = (coords.min(axis=0)-margin).tolist()
    bottom,right = (coords.max(axis=0)+margin+1).tolist()
    if top<0 or left<0 or bottom>image.shape[0] or right>image.shape[1]:
        raise ValueError('Recorded paths lack the required native flank')
    crop = dict(left=left,top=top,width=right-left,height=bottom-top)
    missing = np.zeros_like(mask)
    missing.ravel()[list(internal)] = True
    def encode(values):
        return b64encode(np.ascontiguousarray(values[top:bottom,left:right],dtype=np.uint8)).decode('ascii')
    return crop,dict(image=encode(image),mask=encode(mask),internal=encode(missing),drawing=encode(ref.truth))


def inspect_routes(project,trial,field,grid,choice=None):
    """Absolute x,y coordinates. Masks are 0/1 bytes in native row-major crop order."""
    project = Path(project)
    with _READER:
        root,reg,release,identity = images._release(project,trial)
        d,r = reg['design'],release['results']
        if (project.resolve()!=data.ROOT.resolve() or d['operator']!=route_design.OPERATOR
                or d['proposal']!=trial or d['branch']!=route_design.BRANCH
                or d['source_trial']!=route_design.SEED or d['inventory']!='late-gap-inventory'
                or field not in data.MARKED or grid not in GRIDS):
            raise PermissionError('Outside the published route census')
        route_trial.validate(r)
        entry = reg['inputs'][field][grid]
        packet,summary = r['predictions'][field][grid],r['evaluations'][field][grid]
        if (packet['input']!=digest(entry) or reg['manifest']!=digest(data.MANIFEST)
                or summary['result']!=d['result'] or entry['fold']!=data.MARKED[field]['group']
                or entry['field']!=field or entry['grid']!=grid):
            raise ValueError('Different native field or grid')
        for module in (routes,internal_gaps,gaps,route_trial):
            path = Path(module.__file__)
            if reg['sources'][path.name]!=source(path):
                raise ValueError('Registered route operator changed')
        pool = _record(root,d,identity,field,grid,'predict',packet)
        row = _record(root,d,identity,field,grid,'evaluate',summary)
        if (pool['receipt']!=packet['geometry'] or row['receipt']!=summary['measurement']
                or any(summary[k]!=v for k,v in row.items() if k not in ('receipt','contacts'))):
            raise ValueError('Released counts differ from the measured contest')
        image,mask,ref,inventory = _native(project,d,entry)
        if routes.coverage(pool,ref,inventory)!=row:
            raise ValueError('Different marked-chain contacts')
        internal = set().union(*routes._hits(ref,inventory).values())
        options,accepted = _choices(pool,internal)
        selected = crop = layers = None
        if choice is None and options:
            choice = next((v['id'] for v in options if v['different']),0)
        if choice is not None:
            if type(choice)!=int or not 0<=choice<len(options):
                raise ValueError('Select a recorded route contest')
            selected = options[choice].copy()
            crop,layers = _crop(pool,selected,accepted[choice],image,mask,ref,internal)
        proof = dict(registration=identity,result=release['result_digest'],barrier=r['barrier'],
                     map=entry['map'],geometry=packet['sha256'],evaluation=summary['sha256'],
                     inventory=inventory['receipt'],image=pool['image_sha256'],mask=pool['mask_sha256'])
        return dict(trial=trial,field=field,grid=grid,fold=entry['fold'],pitch_nm=ref.pitch_nm,
                    threshold=entry['threshold'],summary=summary,choices=options,selected=selected,
                    crop=crop,layers=layers,proof=proof)
