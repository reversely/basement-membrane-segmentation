"""Common native-grid scoring for exploratory comparisons after every prediction is sealed."""
from pathlib import Path

import numpy as np

from . import grid_evaluation, map_evidence, proposals
from .comparisons import compare
from .data import MANIFEST, MARKED, _read_array, study_field
from .evidence import reference
from .trial_control import read, write


def clean(config, field):
    spec = MARKED[field]['image']
    return _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx'])),spec['axis_i_step_nm']


def seal(directory, key, image, pitch, score):
    if score.dtype!=np.float32 or score.shape!=image.shape or not np.isfinite(score).all() or np.ptp(score)==0:
        raise ValueError('Require an intact native logit map')
    np.save(directory/(key+'.npy'),score,allow_pickle=False)
    write(directory/(key+'.proposals.json'),proposals.propose(image,score,pitch))


def evaluate(config,field,directory,maps,primary,baseline,extra=None):
    """Compare identical pixels, placement sets, and seam routes on a single field."""
    scores,thresholds,pools = {},{},{}
    for name,(folder,key,threshold) in maps.items():
        scores[name] = np.load(folder/(key+'.npy'),allow_pickle=False)
        pools[name] = read(folder/(key+'.proposals.json'))
        thresholds[name] = threshold
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    zones = grid_evaluation.partition(ref,image.shape)
    measurements = {k:grid_evaluation.evaluate_map(score,thresholds[k],truth,ref,zones)
                    for k,score in scores.items()}
    checks = map_evidence.inspect_maps(image,truth,ref,scores,thresholds,pools,primary,
                                      [k for k in scores if k!=primary],directory/'details.json.gz')
    for k,v in baseline.items():
        reference_stats = measurements[k]['whole']
        if any(reference_stats[m]!=v[m] for m in ('painted','predicted','intersection')):
            raise ValueError('Parent evaluation differs from the original receipt for '+field)
    details = {k:extra(v>=thresholds[k],truth,pitch) for k,v in scores.items()} if extra else {}
    return dict(scores=measurements,assessment=checks,thresholds=thresholds,extra=details)


def summarize(fields,search,primary,controls):
    by_region = {g:{f:r for f,r in fields.items() if MARKED[f]['group']==g}
                 for g in sorted({MARKED[f]['group'] for f in fields})}
    result = {}
    for other in controls:
        def scores(key):
            return {f:v['scores'][key]['whole'] for f,v in fields.items()}
        zones = {g:grid_evaluation.pairing(rows,primary,other) for g,rows in by_region.items()}
        paired = map_evidence.summarize(by_region,search,primary,[other],parent=other)[other]
        contrast = compare(scores(other),scores(primary),by_region)
        if any(abs(paired['mean'][k]-contrast['delta'][k])>1e-12
               for k in ('dice','precision','recall') if contrast['delta'][k] is not None):
            raise ValueError('Paired and whole-field summary disagree')
        result[other] = dict(estimate=contrast,metrics=paired['mean'],regions=paired['regions'],
                             zones={n:map_evidence.aggregate(z[n] for z in zones.values())
                                    for n in ('seam','interior')},signs=paired['signs'])
    return result


def field_report(row):
    return dict(thresholds=row['thresholds'],metrics={k:{m:r[m] for m in ('whole','seam','interior')}
                for k,r in row['scores'].items()},extra=row['extra'],details=row['assessment']['details'])
