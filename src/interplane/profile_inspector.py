"""Read a single released interval, its prediction and the acquired transverse profile."""
import json
from pathlib import Path

import numpy as np

from nomad_harness import image_progress
from nomad_harness.trial_control import digest, source

from . import boundary
from .paths import locations


def profile(project,name,field,site):
    root,registration,record,identity = image_progress._release(Path(project),name)
    d = registration['design']
    if d['operator']!='native-boundary' or d['proposal']!=name or d['branch']!='boundaries':
        raise PermissionError('This comparison has no public native profiles')
    if source(boundary.__file__)!=registration['sources'][Path(boundary.__file__).name]:
        raise ValueError('Changed native intensity operator')
    inventory,result = registration['inputs'],record['results']
    if field not in inventory['fields'] or site not in inventory['fields'][field]['sites']:
        raise ValueError('Unknown acquisition or profile')
    spec = inventory['fields'][field]
    window = spec['sites'][site]
    predictions,outcomes = result['predictions'],result['outcomes']
    seal = digest(predictions)
    if (result['seal']!=seal or set(predictions)!=set(inventory['fields'])
            or set(predictions)!=set(outcomes) or outcomes[field]['prediction']!=predictions[field]['receipt']):
        raise ValueError('Incomplete native prediction lock')
    for phase,expected in [('predict',predictions[field]),('evaluate',dict(seal=seal,measurement=outcomes[field]))]:
        rows = image_progress.score_rows(root,identity,phase)
        matches = [row for row in rows if row[1:3]==(field,d['primary'])]
        if (len(matches)!=1 or len(rows)!=len(inventory['fields'])
                or {r[1] for r in rows}!=set(inventory['fields'])):
            raise PermissionError('Incomplete profile comparison')
        key,_,_,attempt,sha,payload = matches[0]
        path = root/'work'/key/str(attempt)/'receipt.json'
        if (key!='/'.join((phase,d['search'],field,d['primary'],str(d['seed_offset'])))
                or path.is_symlink() or image_progress.sha256(path)!=sha):
            raise ValueError('Unverified profile receipt')
        signed = json.loads(payload)
        if (signed!=image_progress.read(path) or signed['key']!=key or signed['attempt']!=attempt
                or signed['registration']!=identity or signed['result']!=expected):
            raise ValueError('Different published profile or assessment')
    repo = locations()['microscopy']
    # Reproduce the numerical evidence from the complete authenticated field,
    # then read the corresponding rows under the original physical calibration.
    if boundary.evaluate(repo,inventory,field,predictions[field])!=outcomes[field]:
        raise ValueError('Profile no longer matches the acquired field')
    raw = np.load(boundary._path(repo,spec),allow_pickle=False)
    if boundary._sha(raw)!=spec['sha256']:
        raise ValueError('Changed source field')
    x,y = window['origin']
    radius = window['radius']
    lo,hi = x-radius,x+radius+1
    top,bottom = max(0,y-radius),min(raw.shape[0],y+radius+1)
    center = raw[y,lo:hi]
    observed = outcomes[field]['sites'][site]
    if boundary._sha(center)!=observed['sha256']:
        raise ValueError('Different centre row')
    physical = boundary._x(window,spec['pitch_nm'][0])
    predicted = predictions[field]['sites'][site]
    curves = {}
    for arm,model in predicted['arms'].items():
        if not model['available']:
            continue
        samples = model['a']+model['b']*physical
        if model['edges_nm'] is not None:
            a,b = model['first_at_or_after_px']
            samples[radius+a:radius+b] -= model['d']
        if float(np.mean(abs(samples[abs(physical)<=200]-center[abs(physical)<=200])))!=observed['arms'][arm]['mae']:
            raise ValueError('Displayed profile does not reproduce the released error')
        curves[arm] = samples.tolist()
    return dict(trial=name,registration=identity,result=record['result_digest'],seal=seal,field=field,
                group=spec['group'],site=site,pitch_nm=spec['pitch_nm'],origin=[x,y],crop_origin=[lo,top],
                pixels=raw[top:bottom,lo:hi].tolist(),x_nm=physical.tolist(),levels=center.tolist(),
                curves=curves,prediction=predicted,observation=observed,
                flanks=[dict(row=f['row'],levels=raw[f['row'],lo:hi].tolist()) for f in window['flanks']])
