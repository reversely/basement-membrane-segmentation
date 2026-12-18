"""Evaluate all admitted cells with the same native images and training-only cutoffs."""
from . import course_trial, trial_measure
from .comparisons import compare
from .data import GROUPS
from .five_trial import GRIDS, key
from .matrix_design import cell, subsets


def existing(worker,g,f,grid):
    """Verify every reused single and both common references against their clean-field receipts."""
    maps,expected = {},{}
    for factor,entry in worker.sources.items():
        source = worker.releases[factor]['fields'][f]
        for label,arm in [('archive','archive'),('linear','linear'),(factor,entry['arm'])]:
            path,pred = worker.stored[factor]['predict',g,arm+'-'+f]
            if arm!='archive':
                _,fit = worker.fitted(factor,g,arm)
                if (fit['fitted_state_hash']!=pred['fitted_state_hash'] or f not in fit['validation_fields']
                        or worker.stored[factor]['calibrate',g,arm][1]['thresholds']!=pred['thresholds']):
                    raise ValueError('Unbound field or training cutoff')
            target,recorded = key(label,grid),key(arm,grid)
            value = source['metrics'][recorded]['whole']
            cutoff = pred['thresholds'][grid]
            if (cutoff!=source['thresholds'][recorded] or
                    (target in expected and (expected[target]!=value or maps[target][2]!=cutoff))):
                raise ValueError('Different fixed reference in '+entry['trial'])
            maps[target],expected[target] = (path,grid,cutoff),value
    return maps,expected


def evaluate(worker,g,task,directory):
    grid,remaining = task.split('-',1)
    arm,f = remaining.rsplit('-',1)
    if arm not in worker.d['admitted'] or grid not in GRIDS:
        raise ValueError('Unregistered case')
    maps,expected = existing(worker,g,f,grid)
    for parts in subsets(arm.split('-')):
        if len(parts)<2:
            continue
        k = cell(parts)
        path,pred = worker.predictions[g,k+'-'+f]
        if (pred['fitted_state_hash']!=worker.fits[g,k][1]['fitted_state_hash']
                or pred['thresholds']!=worker.calibration[g,k][1]['thresholds']):
            raise ValueError('Unbound combination prediction')
        maps[key(k,grid)] = path,grid,pred['thresholds'][grid]
    return trial_measure.evaluate(worker.config,f,directory,maps,key(arm,grid),expected,course_trial.longest_missed)


def joint_terms(arm,comparisons,score,grid):
    # The local unweighted reference is the empty intervention on the same runtime.
    def value(part):
        if set(part)==set(arm.split('-')):
            return score
        k = cell(part) if part else 'linear'
        return comparisons[key(k,grid)]['estimate']['parent']['dice']
    parts = arm.split('-')
    terms = {}
    for subset in subsets(parts):
        if len(subset)>1:
            terms[cell(subset)] = sum((-1)**(len(subset)-len(k))*value(k) for k in subsets(subset))
    return terms


def summarize(worker,rows):
    fields,cases = {},{}
    for arm in worker.d['admitted']:
        measured = {}
        by_grid = {}
        for grid in GRIDS:
            primary = key(arm,grid)
            by_grid[grid] = group = {f:rows[g,primary+'-'+f][1] for g,f in worker.jobs}
            for f,row in group.items():
                field = fields.setdefault(f,dict(metrics={},thresholds={},extra={},details={}))
                report = trial_measure.field_report(row)
                for part in ('metrics','thresholds','extra'):
                    for k,v in report[part].items():
                        if k in field[part] and field[part][k]!=v:
                            raise ValueError('Shared control differs between cases')
                        field[part][k] = v
                field['details'][primary] = report['details']
            others = sorted(set(next(iter(group.values()))['scores'])-{primary})
            contrasts = trial_measure.summarize(group,'all',primary,others)
            controls = [key(k,grid) for k in worker.d['controls'][arm]]
            ref = key('archive',grid)
            effect = contrasts[ref]['estimate']
            measured[grid] = dict(candidate=primary,reference=ref,comparisons=contrasts,
                    control=controls,mask_gain=effect['delta']['dice']>0,
                    prediction_met=all(contrasts[k]['estimate']['delta']['dice']>0 for k in controls),
                    terms=joint_terms(arm,contrasts,effect['candidate']['dice'],grid))
        def masks(grid,name):
            return {f:v['scores'][key(name,grid)]['whole'] for f,v in by_grid[grid].items()}
        grid_effects = {k:compare(masks('original',k),masks('overlap',k),GROUPS)
                        for k in [arm,*worker.d['controls'][arm]]}
        interaction = {k:grid_effects[arm]['delta']['dice']-v['delta']['dice']
                       for k,v in grid_effects.items() if k!=arm}
        case = dict(measured['overlap'],original=measured['original'],grid_effects=grid_effects,
                    interactions=interaction)
        cases[case['candidate']] = case
    main = cases[key(worker.d['primary'],'overlap')]
    return dict(cases=cases,fields=fields,candidate=main['candidate'],reference=main['reference'],
                control=main['control'],comparisons=main['comparisons'],mask_gain=main['mask_gain'],
                prediction_met=main['prediction_met'],supported=[k for k,v in cases.items() if v['prediction_met']])


def measure(worker,trial):
    jobs = [(g,key(arm,grid)+'-'+f) for g,f in worker.jobs for arm in worker.d['admitted'] for grid in GRIDS]
    rows = trial.stage('evaluate',jobs,lambda *args:evaluate(worker,*args))
    result = summarize(worker,rows)
    result['fits'] = {g:{a:dict(worker.fits[g,a][1],calibration=worker.calibration[g,a][1])
                         for a in worker.models} for g in worker.folds}
    print('Five-region combinations supported',result['supported'],flush=True)
    return result
