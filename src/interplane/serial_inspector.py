"""Post-publication, read-only raw SBF-SEM and source vote inspection."""
from base64 import b64encode
import json
from math import ceil
from threading import BoundedSemaphore

import numpy as np

from nomad_harness.image_progress import _release, score_rows
from nomad_harness.trial_control import digest, read, sha256

from . import serial_evaluation as scoring, serial_sources, serial_trial
from .paths import locations


# Serialize native reads so changing a selector cannot page in a stack at once.
_READER = BoundedSemaphore(1)


def _receipts(root,identity,design,phase):
    jobs = {}
    for key,face,method,attempt,checksum,payload in score_rows(root,identity,phase):
        if (face in jobs or method!=serial_trial.KIND or type(attempt)!=int or attempt<1
                or not face.isascii() or not face.isdigit()
                or key.split('/')!=[phase,design['search'],face,method,str(design['seed_offset'])]):
            raise ValueError('Invalid serial job')
        directory = root/'work'/key/str(attempt)
        path = directory/'receipt.json'
        receipt = json.loads(payload)
        if (path.resolve(strict=True)!=path or sha256(path)!=checksum or receipt!=read(path)
                or receipt['key']!=key or receipt['attempt']!=attempt or receipt['registration']!=identity):
            raise ValueError('The published serial job has changed')
        jobs[face] = directory/'artifacts',receipt,checksum
    return jobs


def _published(project,trial,face,arm):
    root,reg,release,identity = _release(project,trial)
    design,inventory,result = reg['design'],reg['inputs'],release['results']
    if (design['operator']!=serial_trial.KIND or design['proposal']!=trial or design['search']!='serial'
            or arm not in design['arms'] or design['held']!=inventory['held']['name']
            or result['candidate']!=design['primary'] or result['held']!=design['held']):
        raise PermissionError('Expected a published serial arm')
    records = {row['name']:row for row in inventory['planes']}
    if face not in records or len(records)!=len(inventory['planes']):
        raise PermissionError('Choose one registered serial face')
    jobs = _receipts(root,identity,design,'predict')
    seals = result['receipts']
    if (not set(jobs)==set(records)==set(seals)==set(result['predictions'])
            or result['seal']!=digest(seals)):
        raise ValueError('Incomplete serial prediction barrier')
    for name,record in records.items():
        _,receipt,checksum = jobs[name]
        prediction = receipt['result']
        if (prediction!=result['predictions'][name] or prediction['input']!=record['array_sha256']
                or prediction['name']!=name or set(prediction['coverage'])!=set(design['arms'])
                or seals[name]!=dict(receipt=checksum,products=digest(receipt['products']),
                                      input=record['array_sha256'])):
            raise ValueError('The source face and prediction receipt disagree')
    evaluation = _receipts(root,identity,design,'evaluate')
    if (set(evaluation)!={design['held']} or evaluation[design['held']][1]['result']
            !={k:v for k,v in result.items() if k not in ('predictions','receipts')}):
        raise ValueError('The serial scores lack a matching evaluation')
    directory,receipt,_ = jobs[face]
    return reg,result,records[face],directory,receipt['products']


def _load(directory,products,arm,layer,shape,dtype):
    path = scoring.product(directory,arm,layer)
    if path.resolve(strict=True)!=path or sha256(path)!=products[path.name]:
        raise ValueError('Changed native serial product')
    return scoring._load(directory,arm,layer,shape,dtype)


def _window(shape,centre):
    height,width = shape
    if centre is None:
        stride = ceil(max(shape)/960)
        return 0,0,width,height,stride
    x,y = centre
    if type(x)!=int or type(y)!=int or not (0<=x<width and 0<=y<height):
        raise ValueError('The requested pixel lies outside the acquired plane')
    w,h = min(width,512),min(height,512)
    return max(0,min(x-w//2,width-w)),max(0,min(y-h//2,height-h)),w,h,1


def inspect_face(project,trial,face,arm,centre=None):
    with _READER:
        reg,result,record,directory,products = _published(project,trial,face,arm)
        root = locations()['microscopy']
        image = serial_sources.plane(root,record)
        folds = sorted(reg['models']['folds'])
        shape = image.shape
        votes = _load(directory,products,arm,'decisions',(len(folds),*shape),bool).sum(axis=0,dtype=np.uint8)
        mask = _load(directory,products,arm,'mask',shape,bool)
        coverage = result['predictions'][face]['coverage'][arm]
        if (not np.array_equal(votes*2>len(folds),mask)
                or coverage['pixels']!=mask.size or coverage['selected']!=int(mask.sum())
                or np.bincount(votes.ravel(),minlength=len(folds)+1).tolist()!=coverage['votes']):
            raise ValueError('Native votes do not reproduce the published mask')
        left,top,width,height,stride = _window(shape,centre)
        rows = np.s_[top:top+height:stride,left:left+width:stride]

        def encode(a):
            return b64encode(np.ascontiguousarray(a[rows],dtype=np.uint8)).decode('ascii')

        layers = dict(image=encode(image),votes=encode(votes))
        metrics = None
        examples = {}
        focus = None
        if centre is None and coverage['selected']:
            ids = np.flatnonzero(mask)
            y,x = divmod(int(ids[len(ids)//2]),shape[1])
            focus = dict(x=x,y=y)
        if face==result['held']:
            actual = serial_sources.truth(root,reg['inputs'])
            prior = serial_sources.baseline(root,reg['inputs'])
            metrics = {arm:scoring.scores(actual,mask),'prior':scoring.scores(actual,prior)}
            if any(result['scores'][k]!=v for k,v in metrics.items()):
                raise ValueError('Marked plane comparison disagrees with the published scores')
            layers.update(drawing=encode(actual),prior=encode(prior))
            if centre is None:
                contrast = result['comparisons'][arm+'-vs-prior']
                for category,region in (('recovered',actual & mask & ~prior),
                                        ('lost',actual & prior & ~mask),
                                        ('missed',actual & ~mask & ~prior)):
                    ids = np.flatnonzero(region)
                    if category in contrast and len(ids)!=contrast[category]:
                        raise ValueError('Paired marked sites differ from the publication')
                    if len(ids):
                        y,x = divmod(int(ids[len(ids)//2]),shape[1])
                        examples[category] = dict(x=x,y=y,pixels=len(ids))
        return dict(face=face,arm=arm,shape=list(shape),pitch_nm=record['pitch_nm'],folds=folds,
                    origin=[left,top],stride=stride,view=list(image[rows].shape),layers=layers,metrics=metrics,
                    examples=examples,focus=focus,coverage=coverage,seal=result['seal'],source=record['array_sha256'],
                    mask=products[scoring.product(directory,arm,'mask').name])
