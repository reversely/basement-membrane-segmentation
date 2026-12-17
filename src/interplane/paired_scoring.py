"""Calibrate one schedule pair on training regions, then seal all ten native views."""
from collections import Counter
from contextlib import contextmanager
from math import ceil, isfinite
from pathlib import Path
import time

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import (encoder, fit_trial, matched_rate, metrics, objective_design,
                           trial_measure)
from nomad_harness.data import MANIFEST, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest

from . import paired_heads


SINGLES = ('ma','fa','mb','fb')
BLENDS = {'u':('ma','mb'), 'v':('fa','fb'), 'cross-ab':('ma','fb'), 'cross-ba':('mb','fa'),
          'shared-a':('ma','fa'), 'shared-b':('mb','fb')}
ARMS = (*SINGLES,*BLENDS)
PILOT_BLENDS = {'late':('m','f')}


def _scheme(plan, source):
    depths = {'m':plan['baseline'],'f':plan['alternate']}
    return dict(source=source,anchor='u',
                heads={k:dict(arm=depths[k[0]],schedule=k[1]) for k in SINGLES},
                blends={k:list(v) for k,v in BLENDS.items()})


def scheme(registration):
    """Bind four training requests and all six arithmetic pairs before generating scores."""
    plan = registration['design']
    if (plan['operator'] != 'joint-readouts' or plan['branch'] != 'representation'
            or 'late' not in plan['arms'] or registration != objective_design.released(plan['proposal'])[0]):
        raise ValueError('Expected the released two-depth representation comparison')
    parent, _ = objective_design.released(plan['source_trial'])
    if (digest(parent) != registration['parent'] or parent['inputs'] != registration['inputs']
            or plan['baseline'] != parent['design']['primary']
            or plan['alternate'] != '-'.join(t for t in plan['baseline'].split('-') if t != 'depth')
            or plan['alternate'] == plan['baseline']):
        raise ValueError('Expected matched middle and final depth parents')
    return _scheme(plan,digest(registration))


@contextmanager
def _time(timing, key):
    if timing is None:
        yield
        return
    cpu, wall = time.process_time(), time.perf_counter()
    yield
    row = timing.setdefault(key, dict(cpu_seconds=0.,wall_seconds=0.))
    row['cpu_seconds'] += time.process_time()-cpu
    row['wall_seconds'] += time.perf_counter()-wall


def _binding(data, fold, heads):
    """Require the registered A/B order at both depths. The controller verifies the job key."""
    if set(heads) != set(SINGLES) or fold not in data.folds:
        raise ValueError('Expected four scheduled heads for one exclusion fold')
    seeds = dict(a=heads['ma'].seed,b=heads['mb'].seed)
    registration = data.active.registration
    pairing = _scheme(data.plan,heads['ma'].receipt['registration'])
    if pairing != registration['pairing']:
        raise ValueError('Changed registered pairing or score source')
    schedules = registration['schedules']
    pairs = [p for p,v in schedules.items() if v == seeds]
    if len(pairs) != 1 or seeds['a'] == seeds['b']:
        raise ValueError('Missing or ambiguous registered schedule pair')
    shared = ('registration','train_fields','validation_fields','inputs','native','coordinate_digest',
              'weights','source','revision','iterations','rows')
    for k,h in heads.items():
        arm = pairing['heads'][k]['arm']
        parent = data.parent['fits'][fold][arm]
        r = h.receipt
        if (h.fold != fold or h.arm != arm or h.seed != seeds[pairing['heads'][k]['schedule']]
                or h.seed == parent['seed']
                or r['fold'] != fold or r['arm'] != arm or r['seed'] != h.seed
                or h.identity != digest(r) or r['prior'] != parent['fitted_state_hash']
                or r['training_hashes'] != parent['training_hashes']
                or any(r[key] != heads['ma'].receipt[key] for key in shared)
                or r['scaler'] != heads[k[0]+'a'].receipt['scaler']
                or any(r[key] != heads['m'+k[1]].receipt[key] for key in ('initialization','permutations'))):
            raise ValueError('Unpaired head or changed training contract')
    if (any(heads['ma'].receipt[k] == heads['mb'].receipt[k] for k in ('initialization','permutations'))
            or len({digest(h.receipt['parameters']) for h in heads.values()}) != len(heads)
            or len({h.receipt['fitted_state_hash'] for h in heads.values()}) != len(heads)):
        raise ValueError('Duplicate schedule or trained state')
    return dict(fold=fold,pair=pairs[0],seeds=seeds,heads={k:h.identity for k,h in heads.items()})


def _sweep(scores, masks, groups, target):
    """Share the stable tied-score sweep in metrics.calibrate and matched_rate.choose.

    The pilot verifies every endpoint against both independent implementations.
    Merging preserves the original field order inside a tie. The same cumulative
    Dice array resolves recall ties, retaining the higher cutoff for equal Dice.
    """
    if not scores or scores.keys() != masks.keys() or scores.keys() != groups.keys():
        raise ValueError('Different training fields')
    counts = Counter(groups.values())
    parts = [list(matched_rate.increments(s,masks[f],'recall',1/(len(counts)*counts[groups[f]])))
             for f,s in scores.items()]
    # Release each field array as soon as its column has been consumed.
    levels = np.concatenate([p.pop(0) for p in parts])
    order = np.argsort(-levels,kind='stable')
    ordered = levels[order]
    del levels
    equal = ordered[1:] == ordered[:-1]
    if np.any(ordered[1:] > ordered[:-1]) or np.any(equal & (order[1:] <= order[:-1])):
        raise ValueError('Descending order or tie stability changed')
    starts = np.r_[0,np.flatnonzero(~equal)+1]
    cutoffs = ordered[starts]
    del ordered, equal

    def totals():
        deltas = np.concatenate([p.pop(0) for p in parts])
        return np.cumsum(np.add.reduceat(deltas[order],starts))

    rates = totals()
    dice = totals()
    del order, starts
    best = dice.max()
    if best <= 1e-12:
        raise ValueError('No finite training Dice optimum')
    idx = np.flatnonzero(dice >= best-1e-12)[0]
    threshold = float(cutoffs[idx])
    training = matched_rate.at_cutoff(scores,masks,groups,threshold)
    if target is None:
        target = training['recall']
    if not 0 <= target <= 1:
        raise ValueError('Invalid training recall target')
    error = np.abs(rates-target)
    tied = np.flatnonzero(error <= error.min()+1e-12)
    chosen = tied[np.flatnonzero(dice[tied] >= dice[tied].max()-1e-12)[0]]
    matched = float(cutoffs[chosen])
    actual = matched_rate.at_cutoff(scores,masks,groups,matched)
    for i,row in ((idx,training),(chosen,actual)):
        if abs(row['dice']-dice[i]) > 1e-10 or abs(row['recall']-rates[i]) > 1e-10:
            raise ValueError('Training sweep disagrees with thresholded counts')
    match = dict(threshold=matched,actual=actual,target=target,residual=actual['recall']-target,
                 thresholds=len(cutoffs),equidistant=len(tied))
    return threshold,training,match


def _mean(a,b):
    # Identical operation order to frontier_prediction.both(..., 'late', ...).
    return (a+b)/2


def _view(planes, arm, blends):
    if arm not in blends:
        return planes[arm]
    a,b = blends[arm]
    return _mean(planes[a],planes[b])


def _training(data, fold, heads, blends, anchor, timing=None):
    """Retain only the constituent projections. Materialize one blend/grid at a time."""
    planes = {k:{} for k in GRIDS}
    masks, features, errors = {}, {}, {}
    with _time(timing,'projection'):
        for f in data.folds[fold]['train']:
            if MARKED[f]['group'] == fold:
                raise ValueError('Held region cannot supply calibration')
            fit_trial.progress('Projecting training heads on '+f)
            features[f], errors[f] = {}, {}
            for grid in GRIDS:
                planes[grid][f] = {}
            for k,h in heads.items():
                maps, features[f][k], errors[f][k] = paired_heads.project(data,h,f,True)
                for grid in GRIDS:
                    planes[grid][f][k] = maps[grid]
            _, masks[f], _ = study_field(f, Path(data.config['data_root']))
    groups = {f:MARKED[f]['group'] for f in masks}
    arms = {}
    for arm in (*heads,*blends):
        members = blends.get(arm,(arm,))
        states = {k:heads[k].receipt['fitted_state_hash'] for k in members}
        # The original late release keys its two hashes by the full parent names.
        if timing is not None:
            states = {heads[k].arm:v for k,v in states.items()}
        state = digest(states) if arm in blends else heads[arm].receipt['fitted_state_hash']
        arms[arm] = dict(states=states,fitted_state_hash=state,thresholds={},training={},matched={})
    for grid in GRIDS:
        target = None
        for arm in (anchor, *(k for k in arms if k != anchor)):
            fit_trial.progress('Training Dice and recall match for '+grid+' '+arm)
            with _time(timing,'calibration'):
                scores = {f:_view(v,arm,blends) for f,v in planes[grid].items()}
                threshold,training,matched = _sweep(scores,masks,groups,target)
                if arm == anchor:
                    target = training['recall']
            if timing is not None:
                with _time(timing,'reference'):
                    cutoff = metrics.calibrate(scores,masks,groups)
                    rates = matched_rate.at_cutoff(scores,masks,groups,cutoff)
                    match = matched_rate.choose(scores,masks,groups,'recall',target)
                    if (threshold,training,matched) != (cutoff,rates,match):
                        raise ValueError('Shared sweep differs from registered Dice or recall sweep')
            del scores
            arms[arm]['thresholds'][grid] = threshold
            arms[arm]['training'][grid] = training
            arms[arm]['matched'][grid] = matched
    record = dict(arms=arms,anchor=anchor,training_features=features,projection_errors=errors)
    return record, planes


def calibrate(data, fold, heads):
    binding = _binding(data,fold,heads)
    with threadpool_limits(limits=2,user_api='blas'):
        record,_ = _training(data,fold,heads,BLENDS,'u')
    body = dict(**binding,**record)
    return dict(body,receipt=digest(body))


def _seal(data, field, planes, arms, blends, out):
    image,pitch = trial_measure.clean(data.config,field)
    sealed = {}
    for arm,record in arms.items():
        maps, proposals = {}, {}
        for grid in GRIDS:
            name = grid+'-'+arm
            trial_measure.seal(out,name,image,pitch,_view(planes[grid],arm,blends))
            maps[grid] = encoder.sha256(out/(name+'.npy'))
            proposals[grid] = encoder.sha256(out/(name+'.proposals.json'))
        sealed[arm] = dict(record,maps=maps,proposals=proposals)
    return sealed


def _check(record):
    if record['receipt'] != digest({k:v for k,v in record.items() if k != 'receipt'}):
        raise ValueError('Changed paired scoring receipt')
    arms = record['arms']
    if set(arms) != set(ARMS) or set(record['heads']) != set(SINGLES):
        raise ValueError('Incomplete paired comparison')
    hashes = {k:arms[k]['fitted_state_hash'] for k in SINGLES}
    if len(set(hashes.values())) != len(SINGLES):
        raise ValueError('Duplicate classifier state')
    for arm,row in arms.items():
        states = {k:hashes[k] for k in BLENDS.get(arm,(arm,))}
        if row['states'] != states or (arm in BLENDS and row['fitted_state_hash'] != digest(states)):
            raise ValueError('Different constituents in paired view')
        for grid in GRIDS:
            match = row['matched'][grid]
            if (not isfinite(row['thresholds'][grid]) or not isfinite(match['threshold'])
                    or match['target'] != arms['u']['training'][grid]['recall']
                    or match['residual'] != match['actual']['recall']-match['target']):
                raise ValueError('Invalid cutoff or training recall match')


def predict(data, fold, heads, calibration, field, out):
    binding = _binding(data,fold,heads)
    _check(calibration)
    if (field not in data.folds[fold]['test'] or MARKED[field]['group'] != fold
            or calibration['anchor'] != 'u' or any(calibration[k] != v for k,v in binding.items())
            or any(calibration['arms'][k]['fitted_state_hash'] != heads[k].receipt['fitted_state_hash']
                   for k in SINGLES)):
        raise ValueError('Prediction requires the same calibrated fold, schedule and heads')
    planes, features = {k:{} for k in GRIDS}, {}
    with threadpool_limits(limits=2,user_api='blas'):
        for k,h in heads.items():
            maps, features[k], _ = paired_heads.project(data,h,field,False)
            for grid in GRIDS:
                planes[grid][k] = maps[grid]
        arms = _seal(data,field,planes,calibration['arms'],BLENDS,out)
    body = dict(**binding,role='evaluation',field=field,features=features,
                calibration=digest(calibration),arms=arms)
    return dict(body,receipt=digest(body))


def read_maps(prediction, grid, path):
    """Verify a sealed grid, its proposals and all six blend identities before evaluation."""
    _check(prediction)
    if (grid not in GRIDS or prediction['role'] != 'evaluation'
            or MARKED[prediction['field']]['group'] != prediction['fold']):
        raise ValueError('Expected an evaluation grid in its registered fold')
    return _open_maps(prediction,grid,path,SINGLES,BLENDS)


def _open_maps(prediction, grid, path, singles, blends):
    maps = {}
    for arm in (*singles,*blends):
        row = prediction['arms'][arm]
        base = grid+'-'+arm
        file, pool = path/(base+'.npy'), path/(base+'.proposals.json')
        if (file.is_symlink() or pool.is_symlink() or encoder.sha256(file) != row['maps'][grid]
                or encoder.sha256(pool) != row['proposals'][grid]):
            raise ValueError('Changed score plane or proposal pool')
        score = np.load(file,allow_pickle=False,mmap_mode='r')
        if (score.dtype != np.float32 or score.shape != tuple(MANIFEST['shape_yx'])
                or not np.isfinite(score).all() or np.ptp(score) == 0):
            raise ValueError('Invalid native score map')
        if arm in blends and not np.array_equal(score.view('u4'),_view(maps,arm,blends).view('u4')):
            raise ValueError('Blended map differs from its two logits')
        maps[arm] = score
    return maps


def _verify_parents(data, fold, record, release):
    errors = record['projection_errors']
    for k,arm in (('m',data.primary),('f',data.other)):
        parent = data.parent['fits'][fold][arm]['calibration']
        row = record['arms'][k]
        direct = dict(thresholds=row['thresholds'], fitted_state_hash=row['fitted_state_hash'],
                      projection_errors={f:v[k] for f,v in errors.items()})
        if direct != parent:
            raise ValueError('Released single head calibration or projection errors changed')
    late = record['arms']['late']
    replay = dict(thresholds=late['thresholds'], fitted_state_hash=late['fitted_state_hash'],
                  projection_errors={f:dict(depth=v['m'],original=v['f']) for f,v in errors.items()},
                  training=late['training'], matched={}, reference=digest(release['incumbent'][fold]))
    if replay != release['calibration'][fold]['late']:
        raise ValueError('Late parent calibration did not reproduce')


def pilot(data, fold, out):
    """Measure original M, F and late on training only. No new seeds or model fits.

    The original middle head supplies the training recall target here. The
    independent two-middle-head reference exists only in the fresh comparison.
    Proposal bytes vary with the score and image. Forecast only prediction
    artifacts from the first registered training field, before ledger overhead.
    """
    timing = {}
    with _time(timing,'total'), threadpool_limits(limits=2,user_api='blas'):
        with _time(timing,'restore'):
            reg, release = objective_design.released(data.plan['proposal'])
            heads = dict(m=paired_heads.parent(data,fold,data.primary),
                         f=paired_heads.parent(data,fold,data.other))
        record, planes = _training(data,fold,heads,PILOT_BLENDS,'m',timing)
        _verify_parents(data,fold,record,release)
        fields = data.folds[fold]['train']
        field = fields[0]
        sample = {grid:planes[grid][field] for grid in GRIDS}
        del planes
        with _time(timing,'sealing'):
            arms = _seal(data,field,sample,record['arms'],PILOT_BLENDS,out)
        stems = [grid+'-'+arm for arm in arms for grid in GRIDS]
        npy = sum((out/(k+'.npy')).stat().st_size for k in stems)
        pools = sum((out/(k+'.proposals.json')).stat().st_size for k in stems)
        per_field = ceil((npy+pools)*len(ARMS)*len(GRIDS)/len(stems))
        storage = dict(npy_bytes=npy,proposal_bytes=pools,plane_count=len(stems),
                       plane_payload_bytes=sample[GRIDS[0]]['m'].nbytes,
                       projected_bytes_per_field=per_field,projected_bytes_per_pair=len(MARKED)*per_field)
        timing['units'] = dict(training_fields=len(fields),single_head_fields=len(fields)*len(heads),
                               projected_planes=len(fields)*len(heads)*len(GRIDS),
                               calibrated_arm_grids=len(stems),matched_arm_grids=len(stems),
                               reference_arm_grids=len(stems),sealed_planes=len(stems))
    body = dict(record,role='training',fold=fold,field=field,seed=heads['m'].seed,
                heads={k:h.identity for k,h in heads.items()},registration=digest(reg),
                calibration=digest(record),arms=arms,timing=timing,storage=storage)
    return dict(body,receipt=digest(body))


def read_pilot(measurement, grid, path):
    """Open only the sealed training witness for the cost measurement."""
    m = measurement
    fields = sorted(f for f,v in MARKED.items() if v['group'] != m['fold'])
    if (m['receipt'] != digest({k:v for k,v in m.items() if k != 'receipt'})
            or grid not in GRIDS or m['role'] != 'training' or m['anchor'] != 'm'
            or m['field'] != fields[0] or set(m['training_features']) != set(fields)
            or set(m['arms']) != {'m','f','late'} or set(m['heads']) != {'m','f'}):
        raise ValueError('Expected original training-only pilot measurement')
    arms = {k:{a:v for a,v in row.items() if a not in ('maps','proposals')} for k,row in m['arms'].items()}
    record = dict(arms=arms,anchor=m['anchor'],training_features=m['training_features'],
                  projection_errors=m['projection_errors'])
    if (m['calibration'] != digest(record)
            or any(row['matched'][grid]['target'] != arms['m']['training'][grid]['recall']
                   for row in arms.values())
            or arms['late']['states'] != {**arms['m']['states'],**arms['f']['states']}
            or digest(arms['late']['states']) != arms['late']['fitted_state_hash']):
        raise ValueError('Different archived pilot calibration')
    return _open_maps(m,grid,path,('m','f'),PILOT_BLENDS)
