"""Reproduce the signed training maps, freeze the endpoint policy and fit one scalar."""
import gzip
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from nomad_harness import encoder, fit_trial, frontier_prediction, matrix_trial
from nomad_harness.data import MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest

from . import directional_gaps as gaps, interruption_fit, paired_scoring


def save(out,trace):
    witness = trace['witness']
    path = out/(witness['field']+'-'+witness['grid']+'.json.gz')
    content = json.dumps(trace,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
    path.write_bytes(gzip.compress(content,compresslevel=5,mtime=0))
    report = {k:v for k,v in trace.items() if k not in ('witness','checks','selected')}
    return dict(report,witness_digest=witness['receipt'],product=path.name,sha256=encoder.sha256(path))


def require_projection(archive,record,witness,truth,origin):
    """Each training image, mask, cutoff, feature and truth must belong to the earlier inventory."""
    f,grid = witness['field'],witness['grid']
    path = archive/(f+'-'+grid+'.json.gz')
    if record['product']!=path.name or path.is_symlink() or encoder.sha256(path)!=record['sha256']:
        raise ValueError('Corrupted training inventory')
    prior = json.loads(gzip.decompress(path.read_bytes()))
    receipt = prior.pop('receipt')
    keys = ('field','fold','grid','pitch_nm','threshold','image_sha256','score_sha256','mask_sha256')
    if (receipt!=record['receipt'] or receipt!=digest(prior) or prior['source']!=origin
            or prior['role']!='training' or witness['role']!='training'
            or prior['drawing_sha256']!=MARKED[f]['drawing']['sha256_uint8_c_order']
            or prior['truth_sha256']!=sha256(np.ascontiguousarray(truth)).hexdigest()
            or any(prior[k]!=witness[k] for k in keys)):
        raise ValueError('The signed late training projection did not reproduce')


def prepare(data,fold,late,inventory,archive):
    directory,entry = archive['training',fold,'late']
    if (entry['calibration']!=digest(late) or entry['fields']!=inventory['coverage'][fold]['training']
            or inventory['routing']['folds'][fold]['calibration']!=digest(late)):
        raise ValueError('Training inventory no longer corresponds to the released panel')
    proof = inventory['routing']
    origin = dict(arm='late',registration=proof['registration'],outcome=proof['outcome'],
                  state=frontier_prediction.identity(data,fold,'late'),**proof['folds'][fold])
    evidence,examples = {},[]
    for f in data.folds[fold]['train']:
        fit_trial.progress('Recovering late training maps and endpoint profiles on '+f)
        maps,features,errors = frontier_prediction.both(data,fold,'late',f,True)
        image,truth,pitch = study_field(f,Path(data.config['data_root']))
        evidence[f] = {}
        for grid in GRIDS:
            score = maps[grid]
            cutoff = late['thresholds'][grid]
            witness = gaps.observe(f,grid,image,score,pitch,cutoff,fold=fold)
            require_projection(directory,entry['fields'][f][grid],witness,truth,
                               dict(origin,features=features,projection_errors=errors))
            evidence[f][grid] = witness
            examples.append(dict(group=MARKED[f]['group'],fold=fold,field=f,grid=grid,role='training',
                                 score=score,truth=truth,threshold=cutoff))
    return evidence,examples


def calibrate(examples,strength,late):
    results = {}
    for grid in GRIDS:
        rows = {x['field']:x for x in examples if x['grid']==grid}
        masks = {f:x['truth'] for f,x in rows.items()}
        groups = {f:x['group'] for f,x in rows.items()}
        results[grid] = {}
        for arm in ('late',*gaps.ARMS):
            fit_trial.progress('Calibrating '+arm+' on '+grid+' training regions')
            scores = {f:x['score'] if arm=='late' else interruption_fit.apply(x['score'],x['masks'][arm],strength)
                      for f,x in rows.items()}
            cutoff,rates,matched = paired_scoring._sweep(scores,masks,groups,late['training'][grid]['recall'])
            if arm=='late' and (cutoff!=late['thresholds'][grid] or rates!=late['training'][grid]):
                raise ValueError('The frozen calibration must first reproduce exactly')
            results[grid][arm] = dict(threshold=cutoff,training=rates,matched=matched)
            del scores
    return results


def trainer(data,previous,registration,release,approval):
    inventory = release['results']
    archive = matrix_trial.committed(registration['design']['proposal'],{'training'})
    if digest({g:entry for (_,g,_),(_,entry) in archive.items()})!=inventory['training_barrier']:
        raise ValueError('Training receipts are different from the original omission inventory')

    def fit(fold,arm,out):
        if arm!='correction' or fold not in data.folds:
            raise ValueError('Expected one training-only strength per exclusion fold')
        late = previous['calibration'][fold]['late']
        witnesses,examples = prepare(data,fold,late,inventory,archive)
        policy = gaps.derive(fold,witnesses,approval)
        proposals = {}
        for row in examples:
            f,grid = row['field'],row['grid']
            row['masks'],trace = gaps.select(row['score'],witnesses[f][grid],policy)
            proposals.setdefault(f,{})[grid] = save(out,trace)
        result = interruption_fit.fit(examples)
        calibration = calibrate(examples,result['strength'],late)
        return dict(fit=result,policy=policy,calibration=calibration,proposals=proposals)

    return fit
