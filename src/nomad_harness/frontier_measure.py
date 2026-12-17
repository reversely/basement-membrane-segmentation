"""Independent measurement on nine reused drawings after all arm predictions are sealed."""
from pathlib import Path
from statistics import mean

import numpy as np

from . import (comparisons, fixed_board, frontier_prediction, metrics, objective_measure,
               paired_grids)
from .data import GROUPS, MARKED, study_field
from .five_trial import GRIDS, key


def control(data,g,field,arm):
    source = data.parent
    if arm in data.inherited:
        rows,source = data.inherited[arm]
        path,receipt = rows['predict',g,arm+'-'+field]
        model = source['fits'][g][arm]
    elif arm in source['fits'][g]:
        path,receipt = data.committed['predict',g,arm+'-'+field]
        model = source['fits'][g][arm]
    else:
        (path,receipt),_,_ = objective_measure.previous(data,g,field,arm)
        model = None
    row = source['fields'][field]
    if (model and (field not in model['validation_fields'] or model['fold']!=g
            or any(receipt[k]!=v for k,v in model['calibration'].items())
            or model['fitted_state_hash']!=receipt['fitted_state_hash'])):
        raise ValueError('Wrong model or training threshold for '+arm)
    if any(receipt['thresholds'][k]!=row['thresholds'][key(arm,k)] for k in GRIDS):
        raise ValueError('Different cutoff for a reused arm')
    return (path,receipt),row


def evaluate(data,g,task,directory):
    grid,f = task.split('-')
    if grid not in GRIDS or MARKED[f]['group']!=g or f not in data.folds[g]['test']:
        raise ValueError('Unregistered validation field')
    d = data.plan
    maps,expected,prior = {},{},{}
    for arm in (d['primary'],*d['controls']):
        label = key(arm,grid)
        if arm not in d['arms']:
            maps[arm],prior[label] = control(data,g,f,arm)
            expected[label] = prior[label]['metrics'][label]['whole']
            continue
        path,pred = data.predictions[g,arm+'-'+f]
        if (pred['fitted_state_hash']!=frontier_prediction.identity(data,g,arm)
                or any(pred[k]!=v for k,v in data.calibration[g,arm][1].items())):
            raise ValueError('Unbound classifier prediction')
        maps[arm] = path,pred
    row = paired_grids.evaluate(data.config,f,directory,grid,d['primary'],d['controls'],maps,expected)
    for label,old in prior.items():
        if (row['thresholds'][label]!=old['thresholds'][label] or row['extra'][label]!=old['extra'][label]
                or any(row['scores'][label][k]!=old['metrics'][label][k] for k in ('whole','seam','interior'))):
            raise ValueError('A prior native-grid comparison failed to reproduce')
    path,pred = maps[d['primary']]
    cutoff = pred['matched'][grid]['threshold']
    score = np.load(path/(grid+'.npy'),allow_pickle=False,mmap_mode='r')
    _,truth,_ = study_field(f,Path(data.config['data_root']))
    row['matched'] = dict(threshold=cutoff,whole=metrics.binary_metrics(score>=cutoff,truth))
    return row


def delta(first,second):
    return comparisons.effect(second,first)


def field_changes(fields,a,b,grid):
    return {f:delta(fixed_board.counts(row['metrics'][key(a,grid)]['whole']),
                    fixed_board.counts(row['metrics'][key(b,grid)]['whole'])) for f,row in fields.items()}


def diagnostics(d,fields,grid):
    a,b = (key(d[k],grid) for k in ('primary','baseline'))
    omission = {f:row['extra'][a]-row['extra'][b] for f,row in fields.items()}
    regions = {g:mean(x for f,x in omission.items() if MARKED[f]['group']==g) for g in GROUPS}
    matched = {f:row['matched'][grid]['whole'] for f,row in fields.items()}
    baseline = {f:row['metrics'][b]['whole'] for f,row in fields.items()}
    signs = {f:delta(fixed_board.counts(matched[f]),fixed_board.counts(baseline[f])) for f in fields}
    compare = fixed_board.paired(fields,a,b)
    return dict(fields=field_changes(fields,d['primary'],d['baseline'],grid),
                matched=dict(estimate=comparisons.compare(baseline,matched,GROUPS),fields=signs),
                omissions=dict(fields=omission,regions=regions,mean=mean(regions.values())),
                leave_one_out={g:mean(v['delta']['dice'] for k,v in compare['regions'].items() if g!=k)
                               for g in GROUPS})


def decision(d,fields,stats,details,grid):
    changes = {k:v['estimate']['delta']['dice'] for k,v in stats.items()}
    base = key(d['baseline'],grid)
    primary = key(d['primary'],grid)
    effect = stats[base]['estimate']
    guard = d['guard']
    required = {k:v for k,v in changes.items() if k not in {key(a,grid) for a in d['diagnostics']}}
    missing = [k for k,v in required.items() if v<=0]
    result = dict(supported=not missing,failed=missing,delta=effect['delta'],relative=effect['relative'],
                  wins=effect['wins'],leave_one_out_min=min(details['leave_one_out'].values()),
                  morphology=stats[base]['metrics'],omission_nm=details['omissions']['mean'])
    if d['branch']=='representation':
        swapped = fixed_board.paired(fields,key('reversed',grid),base)
        checks = {f:dict(recall=details['fields'][f]['recall']>0,
                         matched=details['matched']['fields'][f]['recall']>0,
                         region=effect['regions'][MARKED[f]['group']]['delta']['dice']>=0)
                  for f in guard['targets']}
        checks[guard['rescue']]['dice'] = details['fields'][guard['rescue']]['dice']>0
        result.update(checks=checks,swapped=swapped['delta'],stable=swapped['delta']['dice']>0,
                      recovery=all(all(c.values()) for c in checks.values()))
    elif d['branch']=='sampling':
        signs = {g:effect['regions'][g]['delta']['recall']>0 for g in guard['regions']}
        protected = effect['regions'][guard['protect']]['delta']
        tradeoffs = dict(dice=protected['dice']<0,recall=protected['recall']<0,
                         route=result['morphology']['P'] is None or result['morphology']['P']<0,
                         omission=result['omission_nm']>0)
        recovered = (sum(signs.values())>=guard['required'] and effect['delta']['recall']>0
                     and stats[key('ordered',grid)]['estimate']['delta']['recall']>0)
        result.update(recovery=recovered,checks=signs,tradeoffs=tradeoffs)
    else:
        singles = {k:fixed_board.paired(fields,key(p['arm'],grid),base) for k,p in d['prior'].items()}
        def interaction(x,components):
            return {k:(x[k]-sum(v[k] for v in components) if all(v[k] is not None for v in [x,*components])
                       else None) for k in comparisons.METRICS}
        result.update(interaction=interaction(effect['delta'],[v['delta'] for v in singles.values()]),
                      by_region={g:interaction(effect['regions'][g]['delta'],
                         [v['regions'][g]['delta'] for v in singles.values()]) for g in GROUPS})
    return result


def summarize(data,rows):
    d = data.plan
    fields,grid_results = {},{}
    for grid in GRIDS:
        records = {f:rows[g,grid+'-'+f][1] for g,f in data.model.jobs}
        contrasts = paired_grids.summarize(records,grid,d['primary'],d['controls'],fields)
        for f,row in records.items():
            fields[f].setdefault('matched',{})[grid] = row['matched']
        details = diagnostics(d,fields,grid)
        verdict = decision(d,fields,contrasts,details,grid)
        grid_results[grid] = dict(comparisons=contrasts,details=details,decision=verdict)
    main = grid_results['overlap']
    archive = key('archive','overlap')
    return dict(candidate=key(d['primary'],'overlap'),control=key(d['baseline'],'overlap'),
                reference=archive,fields=fields,original=grid_results['original'],
                prediction_met=main['decision']['supported'],
                mask_gain=main['comparisons'][archive]['estimate']['delta']['dice']>0,**main)


def validate(d,r):
    if (r.get('unresolved') or set(r['fields'])!=set(MARKED) or r['candidate']!=key(d['primary'],'overlap')
            or r['control']!=key(d['baseline'],'overlap') or r['reference']!=key('archive','overlap')
            or r['prediction_met']!=r['decision']['supported']
            or r['mask_gain']!=(r['comparisons'][r['reference']]['estimate']['delta']['dice']>0)):
        raise ValueError('Invalid five-region decision')
    for grid in GRIDS:
        v = r if grid=='overlap' else r[grid]
        a = key(d['primary'],grid)
        if set(v['comparisons'])!={key(x,grid) for x in d['controls']}:
            raise ValueError('Not all controls were measured')
        for c,stats in v['comparisons'].items():
            if fixed_board.paired(r['fields'],a,c)!=stats['estimate']:
                raise ValueError('Contrast changed since native measurement')
        for f,row in r['fields'].items():
            g = MARKED[f]['group']
            locked = r['fits'][g][d['primary']]['calibration']
            if (row['matched'][grid]['threshold']!=locked['matched'][grid]['threshold']
                    or locked['matched'][grid]['target']!=r['incumbent'][g]['training'][grid]['recall']
                    or row['matched'][grid]['whole']['painted']!=row['metrics'][a]['whole']['painted']
                    or any(row['thresholds'][key(arm,grid)]!=r['calibration'][g][arm]['thresholds'][grid]
                           for arm in d['arms'])):
                raise ValueError('Different field, fitted cutoff or matched recall target')
        diag = diagnostics(d,r['fields'],grid)
        if diag!=v['details'] or decision(d,r['fields'],v['comparisons'],diag,grid)!=v['decision']:
            raise ValueError('Field measurements disagree with the reported decision')


def packet(d,r):
    """Bring both wins and failures back to the investigator without exposing private study data."""
    if r.get('unresolved'):
        return dict(unresolved=r['unresolved'],assignments=r['allocation_summary'])
    info = dict(arm=d['primary'],baseline=d['baseline'],guard=d['guard'],branch=d['branch'],
                assignments=r['allocation_summary'])
    for grid in GRIDS:
        v = r if grid=='overlap' else r[grid]
        info[grid] = dict(decision=v['decision'],details=v['details'],
            effects={k:dict(delta=c['estimate']['delta'],relative=c['estimate']['relative'],
                            regions={g:x['delta']['dice'] for g,x in c['estimate']['regions'].items()})
                     for k,c in v['comparisons'].items()},
            active=v['comparisons'][key(d['baseline'],grid)]['estimate'],
            archive=v['comparisons'][key('archive',grid)]['estimate']['parent'],
            calibration={g:dict(parent=r['incumbent'][g]['training'][grid],
                                primary=r['calibration'][g][d['primary']]['training'][grid],
                                matched=r['calibration'][g][d['primary']]['matched'][grid]) for g in GROUPS})
    return info
