"""Calibrate each complete orientation on identical training folds and freeze the shared cutoff."""
from math import isfinite
from pathlib import Path

import numpy as np

from nomad_harness import frontier_prediction, matched_rate, metrics, trial_measure
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, sha256

from . import orientation_projection as projection
from .orientation_design import ARMS


def calibrate(data,previous,frozen,extracted,fold):
    train = data.folds[fold]['train']
    original = previous['calibration'][fold]['late']
    groups = {f:MARKED[f]['group'] for f in train}
    state = frontier_prediction.identity(data,fold,'late')
    if (set(groups.values())!=set(GROUPS)-{fold} or state!=original['fitted_state_hash']
            or train!=sorted(f for f,v in MARKED.items() if v['group']!=fold)):
        raise ValueError('Expected every training field with the same frozen pair of heads')
    maps = {g:{a:{} for a in ARMS} for g in GRIDS}
    masks,features,errors = {},{},{}
    for field in train:
        print(f'  Projecting both orientations for {field} excluding {fold}',flush=True)
        scores,observed,errors[field] = projection.maps(data,frozen,extracted[field],fold,field,True)
        features[field] = dict(acquired=observed,transpose=digest(extracted[field][1]))
        for grid in GRIDS:
            for arm in ARMS:
                maps[grid][arm][field] = scores[grid][arm]
        _,masks[field],_ = study_field(field,Path(data.config['data_root']))
    if errors!=original['projection_errors']:
        raise ValueError('The acquired training projections no longer reproduce')
    policies = {}
    for grid,arms in maps.items():
        policies[grid] = {}
        common = original['thresholds'][grid]
        for arm,values in arms.items():
            print(f'  Calibrating {grid} {arm} excluding {fold}',flush=True)
            threshold = metrics.calibrate(values,masks,groups)
            rates = matched_rate.at_cutoff(values,masks,groups,threshold)
            if not isfinite(threshold) or (arm=='acquired' and
                    (threshold!=common or rates!=original['training'][grid])):
                raise ValueError('Failed to reproduce the calibration of the acquired view')
            policies[grid][arm] = dict(threshold=threshold,training=rates,common=common,
                shared_training=matched_rate.at_cutoff(values,masks,groups,common))
    return dict(fold=fold,fields=groups,features=features,state=state,projection_errors=errors,
                original=digest(original),policies=policies)


def validate(trained,previous,features):
    if set(trained)!=set(GROUPS) or set(features)!=set(MARKED):
        raise ValueError('A frozen bank or a training split is missing')
    for fold,row in trained.items():
        baseline = previous['calibration'][fold]['late']
        fields = {f:v['group'] for f,v in MARKED.items() if v['group']!=fold}
        if (row['fold']!=fold or row['fields']!=fields or row['original']!=digest(baseline)
                or row['state']!=baseline['fitted_state_hash'] or row['projection_errors']!=baseline['projection_errors']
                or {f:v['transpose'] for f,v in row['features'].items()}!={f:digest(features[f]) for f in fields}
                or set(row['policies'])!=set(GRIDS)):
            raise ValueError('Acquired replay or exclusion assignment changed')
        for grid,arms in row['policies'].items():
            shared = baseline['thresholds'][grid]
            if (set(arms)!=set(ARMS) or arms['acquired']['threshold']!=shared
                    or arms['acquired']['training']!=baseline['training'][grid]
                    or any(t['common']!=shared or not isfinite(t['threshold']) for t in arms.values())):
                raise ValueError('Invalid or unpaired training policy')


def predict(data,frozen,bank,archive,previous,trained,fold,field,out):
    if field not in data.folds[fold]['test'] or field in trained['fields'] or trained['fold']!=fold:
        raise ValueError('Held acquisition conflicts with training calibration')
    maps,features,_ = projection.maps(data,frozen,bank,fold,field,False)
    directory,payload = archive['predict',fold,'late-'+field]
    if payload!=dict(previous['calibration'][fold]['late'],features=features):
        raise ValueError('Wrong acquired features or cutoffs')
    image,pitch = trial_measure.clean(data.config,field)
    products = {}
    for grid,scores in maps.items():
        original = directory/(grid+'.npy')
        prior = np.load(original,allow_pickle=False,mmap_mode='r')
        if (original.is_symlink() or prior.dtype!=np.float32 or prior.shape!=image.shape
                or prior.tobytes()!=scores['acquired'].tobytes()):
            raise ValueError('The acquired orientation differs from the archived late average')
        grid_files = {}
        for arm,score in scores.items():
            label = key(arm,grid)
            trial_measure.seal(out,label,image,pitch,score)
            grid_files[arm] = dict(map=sha256(out/(label+'.npy')),
                                   proposals=sha256(out/(label+'.proposals.json')))
        if grid_files['acquired']['map']!=sha256(original):
            raise ValueError('Re-encoding changed the acquired map')
        diff = out/(grid+'-disagreement.npy')
        np.save(diff,np.abs(scores['acquired']-scores['transpose']),allow_pickle=False)
        products[grid] = dict(arms=grid_files,disagreement=sha256(diff))
    return dict(field=field,fold=fold,acquired=features,transpose=digest(bank[1]),training=digest(trained),
                products=products)
