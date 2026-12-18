"""Return only a sealed equal-area mask, including the exact tie selection."""
from fractions import Fraction

from nomad_harness import image_progress as images
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest, sha256

from . import axis_budget as budget, budget_study as study, directional_gaps as seals


def selections():
    return {f'{grid}-{arm}-{int(100*Fraction(level))}':(grid,arm,level)
            for grid in GRIDS for arm in budget.ARMS for level in budget.BUDGETS}


def selection(root, registration, record, identity, field, label, policy):
    d,r = registration['design'],record['results']
    choices = selections()
    if (d['operator']!=study.OPERATOR or d['branch']!=study.BRANCH or d['source_trial']!=study.SOURCE
            or d['grids']!=list(GRIDS) or d['arms']!=list(budget.ARMS)
            or d['settings']['budgets']!=list(budget.BUDGETS)
            or policy!='deployed' or label not in choices or field not in MARKED):
        raise PermissionError('Choose a registered grid, view and pixel budget')
    grid,arm,level = choices[label]
    if (d['proposal']!=root.name or digest(registration)!=identity or record['registration']!=identity
            or r['barrier']!=digest(r['predictions'])
            or any(set(bank)!=set(MARKED) or any(set(v)!=set(GRIDS) for v in bank.values())
                   for bank in (registration['inputs'],r['predictions'],r['evaluations']))):
        raise ValueError('Changed equal-area registration or incomplete publication')
    tasks = {(m['group'],f+'-'+g) for f,m in MARKED.items() for g in GRIDS}

    def job(phase):
        rows = images.score_rows(root,identity,phase)
        if len(rows)!=len(tasks) or {row[1:3] for row in rows}!=tasks:
            raise PermissionError('Missing equal-area measurements')
        receipt,_,folder = images._receipt(root,d,identity,field,field+'-'+grid,phase,rows)
        return receipt,folder

    prediction,folder = job('predict')
    evaluation,_ = job('evaluate')
    packet = r['predictions'][field][grid]
    report = r['evaluations'][field][grid]
    binding = registration['inputs'][field][grid]
    seals._verify(packet)
    seals._verify(report)
    if (prediction['result']!=packet or evaluation['result']!=dict(barrier=r['barrier'],measurement=report)
            or report['prediction']!=packet['receipt'] or packet['threshold']!=binding['threshold']
            or MARKED[field]['group']!=binding['fold']
            or any((v['field'],v['grid'],v['fold'])!=(field,grid,binding['fold']) for v in (packet,report))):
        raise ValueError('Incorrect mask, acquisition or held measurement')
    name = arm+'-'+level+'.bits'
    path = folder/name
    chosen = packet['budgets'][level]
    measured = report['budgets'][level]
    values = measured['arms'][arm]
    if (not chosen['k']==measured['k']==binding['budgets'][level]==values['whole']['predicted']
            or chosen['arms'][arm]['mask_sha256']!=values['mask_sha256']
            or path.resolve(strict=True)!=path or sha256(path)!=prediction['products'][name]):
        raise ValueError('Different equal-area selection or receipt')
    return study.pixels(folder,packet,level,arm),{field:values['whole']}
