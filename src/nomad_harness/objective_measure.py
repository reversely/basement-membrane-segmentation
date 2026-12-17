"""Keep the objective contrast distinct from its interaction with the other interventions."""
from statistics import mean

from . import fixed_board, paired_grids
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key


def previous(data,g,f,arm):
    if f not in data.folds[g]['test'] or MARKED[f]['group']!=g:
        raise ValueError('Incorrect validation group')
    if arm==data.d['sites']:
        old = 'penalty' if arm=='centerline' else arm
        pred = data.objective_maps['predict',g,old+'-'+f]
        release = data.objective
    elif arm in ('archive','linear','head'):
        old = 'tanh' if arm=='head' else arm
        pred = data.model.stored['head']['predict',g,old+'-'+f]
        release = data.joint
    else:
        pred = data.stored['predict',g,arm+'-'+f]
        release = data.joint
    label = 'penalty' if arm=='centerline' else arm
    row = release['fields'][f]
    if any(row['thresholds'][key(label,k)]!=pred[1]['thresholds'][k] for k in GRIDS):
        raise ValueError('Changed comparator cutoff')
    return pred,row,label


def evaluate(data,g,task,directory):
    d = data.active.design
    grid,remaining = task.split('-',1)
    arm,f = remaining.rsplit('-',1)
    if arm not in d['admitted'] or f not in data.folds[g]['test'] or grid not in GRIDS:
        raise ValueError('Unregistered comparison')
    controls = d['controls'][arm]
    maps,prior,expected = {},{},{}
    for k in [arm,*controls]:
        if k in d['parents']:
            path,pred = data.predictions[g,k+'-'+f]
            model = data.model
            parent = d['parents'][k]
            fit = model.fits[g,parent][1]
            if (fit['arm']!=k or fit['fold']!=g or f not in fit['validation_fields']
                    or pred['fitted_state_hash']!=fit['fitted_state_hash']
                    or pred['thresholds']!=model.calibration[g,parent][1]['thresholds']):
                raise ValueError('Unbound factorial prediction')
            maps[k] = path,pred
        else:
            maps[k],source,label = previous(data,g,f,k)
            a,b = key(k,grid),key(label,grid)
            prior[a] = source,b
            expected[a] = source['metrics'][b]['whole']
    v = paired_grids.evaluate(data.config,f,directory,grid,arm,controls,maps,expected)
    for a,(row,b) in prior.items():
        if (v['extra'][a]!=row['extra'][b] or v['thresholds'][a]!=row['thresholds'][b]
                or any(v['scores'][a][p]!=row['metrics'][b][p] for p in ('whole','seam','interior'))):
            raise ValueError('Reused comparator differs from its original measurement')
    return v


def contrasts(fields,d,arm,grid):
    a = key(arm,grid)
    b = key(d['parents'][arm],grid)
    head = key('head',grid)
    alone = key(d['sites'],grid)
    controls = [key(c,grid) for c in d['controls'][arm]]
    effects = {k:fixed_board.paired(fields,a,k) for k in controls}
    plain = fixed_board.paired(fields,alone,head)
    def change(extra,original):
        return {k:extra['delta'][k]-original['delta'][k]
                if None not in (extra['delta'][k],original['delta'][k]) else None
                for k in ('dice','precision','recall')}
    interaction = dict(delta=change(effects[b],plain),regions={
        g:change(effects[b]['regions'][g],plain['regions'][g]) for g in GROUPS})
    nm = {}
    for k in controls:
        lengths = {f:r['extra'][a]-r['extra'][k] for f,r in fields.items()}
        regions = {g:mean(x for f,x in lengths.items() if MARKED[f]['group']==g) for g in GROUPS}
        nm[k] = dict(fields=lengths,regions=regions,mean=mean(regions.values()))
    return effects,dict(candidate=a,control=controls,reference=key('archive',grid),untreated=b,
                        interaction=interaction,objective_alone=plain,omissions=nm,
                        mask_gain=effects[key('archive',grid)]['delta']['dice']>0,
                        prediction_met=all(v['delta']['dice']>0 for v in effects.values()))


def summarize(data,records):
    d = data.active.design
    fields,cases = {},{}
    for arm in d['admitted']:
        measured = {}
        for grid in GRIDS:
            rows = {f:records[g,key(arm,grid)+'-'+f][1] for g,f in data.model.jobs}
            comparisons = paired_grids.summarize(rows,grid,arm,d['controls'][arm],fields)
            effects,report = contrasts(fields,d,arm,grid)
            if any(comparisons[k]['estimate']!=v for k,v in effects.items()):
                raise ValueError('Paired effect differs from original native counts')
            measured[grid] = dict(report,comparisons=comparisons)
        v = measured['overlap']
        cases[v['candidate']] = dict(v,original=measured['original'])
    primary = cases[key(d['primary'],'overlap')]
    if set(fields)!=set(MARKED) or len(cases)!=len(d['admitted']):
        raise ValueError('Incomplete factorial measurement')
    return dict(cases=cases,fields=fields,supported=[k for k,r in cases.items() if r['prediction_met']],
                **{k:primary[k] for k in ('candidate','control','reference','comparisons','mask_gain','prediction_met')})
