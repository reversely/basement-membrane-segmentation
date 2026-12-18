"""Measure complementary recognition at native pixels after sealing all held predictions."""
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np

from nomad_harness import (comparisons, course_trial, fixed_board, frontier_measure, metrics,
                           paired_grids, trial_measure)
from nomad_harness.data import GROUPS, MANIFEST, MARKED, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, sha256
from .orientation_design import ARMS, CONTROLS, PRIMARY


def _agreement(masks,truth,absolute):
    """Count membership and changes separately on marks and on all other pixels."""
    a,t = (masks[k] for k in CONTROLS)
    paired = masks[PRIMARY]
    patterns = dict(both=a&t,acquired_only=a&~t,transpose_only=t&~a,neither=~a&~t)
    report = {}
    for name,selected in patterns.items():
        hits = selected & truth
        report[name] = dict(pixels=int(selected.sum()),marked=int(hits.sum()),
                            mean_selected=int((selected&paired).sum()),mean_hits=int((hits&paired).sum()))
    changes = {}
    for arm,selected in masks.items():
        if arm==PRIMARY:
            continue
        gained,lost = paired&~selected,selected&~paired
        changes[arm] = dict(added=int(gained.sum()),removed=int(lost.sum()),
                            recovered=int((truth&gained).sum()),lost=int((truth&lost).sum()))
    error = {}
    for arm,selected in masks.items():
        error[arm] = {}
        for name,region in (('missed',truth&~selected),('covered',truth&selected)):
            mass = int(region.sum())
            error[arm][name] = dict(pixels=mass,
                absolute=float(absolute[region].mean(dtype=np.float64)) if mass else None)
    return dict(patterns=report,changes=changes,disagreement=error,
                mean_absolute=float(absolute.mean(dtype=np.float64)))


def evaluate(data,previous,field,grid,out,directory,calibration):
    """The common policy always uses the archived acquired threshold."""
    fold = MARKED[field]['group']
    old = previous['fields'][field]
    acquired,late,archive = (key(k,grid) for k in ('acquired','late','archive'))
    (source,record),_ = frontier_measure.control(data,fold,field,'archive')
    maps = {archive:(source,grid,record['thresholds'][grid])}
    scores,products = {},{}
    for arm in ARMS:
        label = key(arm,grid)
        file,pool = directory/(label+'.npy'),directory/(label+'.proposals.json')
        score = np.load(file,mmap_mode='r',allow_pickle=False)
        if (file.is_symlink() or pool.is_symlink() or score.dtype!=np.float32
                or score.shape!=tuple(MANIFEST['shape_yx']) or not np.isfinite(score).all()):
            raise ValueError('Invalid orientation score map')
        products[arm] = dict(map=sha256(file),proposals=sha256(pool))
        maps[label] = directory,label,calibration[arm]['threshold']
        scores[arm] = score
    disagreement = directory/(grid+'-disagreement.npy')
    absolute = np.load(disagreement,mmap_mode='r',allow_pickle=False)
    a,t = (scores[arm] for arm in CONTROLS)
    if (disagreement.is_symlink() or absolute.dtype!=np.float32
            or not np.array_equal(absolute,np.abs(a-t)) or not np.array_equal(scores[PRIMARY],(a+t)/2)):
        raise ValueError('The orientation mean or disagreement changed')
    expected = {k:old['metrics'][old_key]['whole'] for k,old_key in ((acquired,late),(archive,archive))}
    row = trial_measure.evaluate(data.config,field,out,maps,key(PRIMARY,grid),expected,course_trial.longest_missed)
    for new,old_key in ((acquired,late),(archive,archive)):
        if (row['extra'][new]!=old['extra'][old_key] or row['thresholds'][new]!=old['thresholds'][old_key]
                or any(row['scores'][new][k]!=v for k,v in old['metrics'][old_key].items())):
            raise ValueError('Original grid evaluation no longer reproduces')
    _,truth,pitch = study_field(field,Path(data.config['data_root']))
    shared,base,common = {},{},{}
    for arm,value in scores.items():
        c = calibration[arm]
        if c['common']!=old['thresholds'][late]:
            raise ValueError('Unregistered common cutoff')
        base[arm],common[arm] = value>=c['threshold'],value>=c['common']
        omission = (row['extra'][key(arm,grid)] if np.array_equal(common[arm],base[arm])
                    else course_trial.longest_missed(common[arm],truth,pitch))
        shared[arm] = dict(threshold=c['common'],whole=metrics.binary_metrics(common[arm],truth),
                           omission_nm=omission)
    body = dict(row,field=field,fold=fold,grid=grid,policies=calibration,shared=shared,
                products=dict(arms=products,disagreement=sha256(disagreement)),
                membership={k:_agreement(masks,truth,absolute)
                            for k,masks in (('deployed',base),('shared',common))})
    return dict(body,receipt=digest(body))


def _verify(row,f,grid,old,policies):
    if (row['receipt']!=digest({k:v for k,v in row.items() if k!='receipt'})
            or (row['field'],row['fold'],row['grid'])!=(f,MARKED[f]['group'],grid)
            or row['policies']!=policies):
        raise ValueError('Unbound orientation evaluation')
    for label,base in (('acquired','late'),('archive','archive')):
        a,b = key(label,grid),key(base,grid)
        if (row['thresholds'][a]!=old['thresholds'][b] or row['extra'][a]!=old['extra'][b]
                or any(row['scores'][a][k]!=v for k,v in old['metrics'][b].items())):
            raise ValueError('Different acquired or archive result')
    for arm,p in policies.items():
        a = key(arm,grid)
        shared = row['shared'][arm]
        if (p['threshold']!=row['thresholds'][a] or p['common']!=shared['threshold']
                or p['common']!=old['thresholds'][key('late',grid)]
                or not all(isfinite(v) and v>=0 for v in (row['extra'][a],shared['omission_nm']))):
            raise ValueError('The operating point or omission is invalid')
        if p['common']==p['threshold'] and (row['extra'][a]!=shared['omission_nm']
                or any(row['scores'][a]['whole'][k]!=v for k,v in shared['whole'].items())):
            raise ValueError('Identical thresholds must give identical masks')
    for mode,stats in row['membership'].items():
        scores = {a:(row['scores'][key(a,grid)] if mode=='deployed' else row['shared'][a])['whole']
                  for a in ARMS}
        for v in scores.values():
            fixed_board.counts(v)
        parts,s = stats['patterns'],scores[PRIMARY]
        if (set(parts)!={'both','neither','acquired_only','transpose_only'}
                or sum(r['pixels'] for r in parts.values())!=int(np.prod(MANIFEST['shape_yx']))
                or any(sum(r[k] for r in parts.values())!=s[label] for k,label in
                       (('marked','painted'),('mean_selected','predicted'),('mean_hits','intersection')))):
            raise ValueError('Membership does not cover the native field')
        for arm in CONTROLS:
            prior,delta = scores[arm],stats['changes'][arm]
            if (parts['both']['pixels']+parts[arm+'_only']['pixels']!=prior['predicted']
                    or parts['both']['marked']+parts[arm+'_only']['marked']!=prior['intersection']
                    or s['intersection']-prior['intersection']!=delta['recovered']-delta['lost']
                    or s['predicted']-prior['predicted']!=delta['added']-delta['removed']):
                raise ValueError('Membership transitions disagree with native counts')
        if mode=='shared' and (parts['both']['mean_selected']!=parts['both']['pixels']
                               or parts['neither']['mean_selected']):
            raise ValueError('The shared-cutoff mean cannot contradict unanimous views')


def _length(deltas):
    regions = {g:mean(v for f,v in deltas.items() if MARKED[f]['group']==g) for g in GROUPS}
    return dict(fields=deltas,regions=regions,mean=mean(regions.values()))


def _sensitivity(effects):
    return {g:mean(v['delta']['dice'] for k,v in effects['regions'].items() if k!=g) for g in GROUPS}


def summarize(evaluations,trained,previous,design):
    """Recompute all paired claims from counts, including the counterfactual shared cutoff."""
    if set(evaluations)!=set(MARKED) or any(set(r)!=set(GRIDS) for r in evaluations.values()):
        raise ValueError('All fields on both grids must pass before release')
    grids,fields = {},{}
    middle = design['heads']['6']
    for grid in GRIDS:
        rows = {f:evaluations[f][grid] for f in sorted(MARKED)}
        for f,row in rows.items():
            _verify(row,f,grid,previous['fields'][f],trained[MARKED[f]['group']]['policies'][grid])
        stats = paired_grids.summarize(rows,grid,PRIMARY,(*CONTROLS,'archive'),fields)
        primary = key(PRIMARY,grid)
        calibrated,common,omissions = {},{},{}
        for arm in (*CONTROLS,'archive'):
            label = key(arm,grid)
            estimate = stats[label]['estimate']
            if estimate!=fixed_board.paired(fields,primary,label):
                raise ValueError('Unreproduced paired score')
            omissions[arm] = _length({f:x['extra'][primary]-x['extra'][label] for f,x in rows.items()})
            calibrated[arm] = dict(without=_sensitivity(estimate),precision_loss=estimate['delta']['precision']<0,
                fields={f:comparisons.effect(fixed_board.counts(row['scores'][label]['whole']),
                                             fixed_board.counts(row['scores'][primary]['whole']))
                        for f,row in rows.items()})
            if arm in CONTROLS:
                rates = [{f:fixed_board.counts(row['shared'][a]['whole']) for f,row in rows.items()}
                         for a in (arm,PRIMARY)]
                shared = comparisons.compare(*rates,GROUPS)
                shared_nm = _length({f:x['shared'][PRIMARY]['omission_nm']-x['shared'][arm]['omission_nm']
                                     for f,x in rows.items()})
                common[arm] = dict(estimate=shared,without=_sensitivity(shared),omission=shared_nm)
        reference = key(middle,grid)
        parent = {f:fixed_board.counts(row['metrics'][reference]['whole']) for f,row in previous['fields'].items()}
        current = {f:fixed_board.counts(row['scores'][primary]['whole']) for f,row in rows.items()}
        against_middle = comparisons.compare(parent,current,GROUPS)
        for f,row in rows.items():
            fields[f].setdefault('shared',{})[grid] = row['shared']
            fields[f].setdefault('membership',{})[grid] = row['membership']
        grids[grid] = dict(comparisons=stats,calibrated=calibrated,shared=common,omissions=omissions,
                           against_middle=against_middle)
    primary = grids['overlap']
    a = primary['comparisons']['overlap-acquired']['estimate']
    t = primary['comparisons']['overlap-transpose']['estimate']
    checks = dict(better_acquired=a['delta']['dice']>0,better_transpose=t['delta']['dice']>0,
                  majority=a['wins']>len(GROUPS)//2,
                  every_exclusion=min(primary['calibrated']['acquired']['without'].values())>0,
                  original=grids['original']['comparisons']['original-acquired']['estimate']['delta']['dice']>0,
                  common_cutoff=primary['shared']['acquired']['estimate']['delta']['dice']>0,
                  recall=a['delta']['recall']>=0,omission=primary['omissions']['acquired']['mean']<=0)
    failed = [name for name,ok in checks.items() if not ok]
    return dict(candidate='overlap-mean',control='overlap-acquired',reference='overlap-archive',
                fields=fields,grids=grids,checks=checks,failed=failed,prediction_met=not failed)


def evidence(summary):
    """A small decision packet for the investigator. No raw arrays or private paths."""
    grids = {}
    for grid,v in summary['grids'].items():
        controls = {}
        for arm in CONTROLS:
            effect = v['comparisons'][key(arm,grid)]['estimate']
            controls[arm] = dict(delta=effect['delta'],relative_dice=effect['relative'],
                regions={g:row['delta'] for g,row in effect['regions'].items()},
                omission_nm=v['omissions'][arm]['mean'],by_region_nm=v['omissions'][arm]['regions'],
                without=v['calibrated'][arm]['without'],shared=v['shared'][arm]['estimate']['delta'],
                changes={k:sum(x['membership'][grid]['deployed']['changes'][arm][k]
                                  for x in summary['fields'].values()) for k in ('added','removed','recovered','lost')})
        grids[grid] = dict(controls=controls,mean=v['comparisons'][key('acquired',grid)]['estimate']['candidate'],
            recall_against_middle={g:row['delta']['recall'] for g,row in v['against_middle']['regions'].items()},
            archive=v['comparisons'][key('archive',grid)]['estimate']['delta'])
    return dict(grids=grids,checks=summary['checks'],failed=summary['failed'],prediction_met=summary['prediction_met'])
