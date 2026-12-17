"""Score each grid against its own controls. A score map may only anchor its own assessment."""
from . import course_trial, trial_measure
from .five_trial import key


def evaluate(config,field,directory,grid,candidate,controls,predictions,baseline):
    maps = {}
    for arm in [candidate,*controls]:
        path,pred = predictions[arm]
        maps[key(arm,grid)] = path,grid,pred['thresholds'][grid]
    anchor = key(candidate,grid)
    row = trial_measure.evaluate(config,field,directory,maps,anchor,baseline,course_trial.longest_missed)
    expected = set(maps)-{anchor}
    assessment = row['assessment']
    if (set(assessment['comparisons'])!=expected
            or set(assessment['losses'])!={anchor+' vs '+c for c in expected}):
        raise ValueError('Missing grid-specific field evidence')
    return row


def summarize(rows,grid,candidate,controls,fields):
    a = key(candidate,grid)
    names = [key(c,grid) for c in controls]
    for f,row in rows.items():
        report = trial_measure.field_report(row)
        if set(report['metrics'])!={a,*names}:
            raise ValueError('Unexpected grid or arm')
        field = fields.setdefault(f,dict(metrics={},thresholds={},extra={},details={}))
        for part in ('metrics','thresholds','extra'):
            for k,v in report[part].items():
                if k in field[part] and field[part][k]!=v:
                    raise ValueError('Shared control changed in '+f)
                field[part][k] = v
        field['details'][a] = report['details']
    return trial_measure.summarize(rows,'all',a,names)
