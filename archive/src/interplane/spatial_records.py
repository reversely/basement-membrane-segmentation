"""Show the admission, rehearsal costs and all held comparisons as related hypotheses."""
from nomad_harness.five_trial import key
from nomad_harness.trial_control import digest
from nomad_harness.trial_records import points

from . import evidence_design, spatial_assessment, spatial_design as design, spatial_trial


def statement(q):
    depth = q['depth']
    reason = [f"{grid.capitalize()} · Mean vs block 6 · Dice {points(row['delta']['dice'])} · "
              f"Longest omissions {row['omission_nm']:+.2f} nm."
              for grid,row in depth['against_middle'].items()]
    reason.extend(['Recall fell on both grids in '+', '.join(depth['losses'])+'.',
                   'The straight correction shortened no regional mean omission on either grid.'])
    if q['branch']==design.PILOT:
        reason.append(f"Measure {q['fold']} with {q['sizes'][q['fold']]} training fields and no held scoring.")
        return ('Training cost for two five-parameter readouts',
                'Both fits and all twelve training calibrations will fit the separate allocation.',
                'Both original late cutoffs must reproduce exactly. Include the published cost of held assessment.',
                reason)
    reason.append('The largest training fold reproduced the original cutoffs. The full forecast includes '
                  f"{q['forecast']['margin']:.2f} times measured costs.")
    return ('Spatial readout on frozen native logits',
            'Neighbor responses should improve overlap Dice and shorten omitted stretches.',
            'Compare the frozen average, pointwise head, fixed stencil and both Gaussian scales.',
            reason)


def _observations(t,columns,rows,note):
    name = t['id']
    t['observations'] = dict(run=name,source='experiments/'+name+'/results.json',rows=rows,
                             columns=columns,note=note)


def cost(t,reg,r):
    from nomad_harness.cycle_records import PROGRAMS
    root = PROGRAMS/reg['design']['cycle']
    plan,_ = design.specification(root)
    q = design.trigger(root)
    m = r['measurement']
    row = r['training'][q['fold']]
    _,previous = evidence_design.parent(q['source_trial'])
    spatial_trial.validate_fold(row,q['fold'],previous['calibration'][q['fold']]['late'],
                                reg['inputs'][q['fold']],row['parents'])
    projection = design.forecast(plan,q,m)
    if (digest(row)!=m['training'] or projection!=r['forecast'] or projection['eligible']!=r['prediction_met']
            or set(r['training'])!={q['fold']}):
        raise ValueError('Different spatial feasibility decision')
    t.update(status='Measured' if r['prediction_met'] else 'Closed',
             decision=('The forecast fits the reservation. The remaining eight fits require a new decision.'
                        if r['prediction_met'] else 'Exceeded the reservation for '+', '.join(projection['failed'])+'.'),
             next='Reuse these two states only with identical training inputs and source hashes.')
    measurements = [
        ('CPU time (s)','cpu_seconds',m['cpu_seconds'],1),('Job time (s)','wall_seconds',m['wall_seconds'],1),
        ('Storage (GB)','bytes',m['bytes'],10**9),
        ('Peak memory (GB)','peak_bytes',m['controller_peak_bytes']+m['worker_peak_bytes'],10**9)]
    rows = [[label,*(f'{v/scale:,.3f}' for v in (value,projection['request'][k],projection['caps'][k]))]
            for label,k,value,scale in measurements]
    note = ('Memory sums the controller and largest worker peaks. The forecast includes the timed fold, '
            'nine held predictions and both grids. There is no held efficacy estimate at this stage.')
    _observations(t,['Resource','Measured fold','Request with margin','Limit'],rows,note)
    return [t['decision'],note,*[' · '.join(row) for row in rows]]


def scored(t,reg,r):
    d = reg['design']
    _,previous = evidence_design.parent(d['source_trial'])
    _,pilot = evidence_design.parent(d['pilot']['trial'])
    if r['training'][d['fold']]!=pilot['training'][d['fold']]:
        raise ValueError('The costed training states changed')
    for g,row in r['training'].items():
        spatial_trial.validate_fold(row,g,previous['calibration'][g]['late'],reg['inputs'][g],row['parents'])
    if r!=spatial_trial.release(previous,r['training'],r['predictions'],r['barrier'],r['evaluations']):
        raise ValueError('The spatial outcome cannot be reconstructed from the released evidence')
    rows,lines = [],[]
    for grid in d['grids']:
        report = r['grids'][grid]
        for arm in reversed(spatial_assessment.REFERENCES):
            stats = report['comparisons'][key(arm,grid)]
            x = stats['estimate']
            t['effects'].append(dict(name='Spatial vs '+arm,scope='Five regions · '+grid.capitalize(),
                trial=t['id'],run=t['id'],evidence='results.json',diagnostic=stats['metrics'],**x))
            lines.append(f"{grid.capitalize()} vs {arm} · Dice {x['candidate']['dice']:.4%} · "
                         f"{points(x['delta']['dice'])} ({x['relative']:+.3%} relative) · "
                         f"Longest miss {report['omissions'][arm]['mean']:+.2f} nm.")
            for region,v in x['regions'].items():
                match = report['matched'].get(arm)
                rows.append([grid,arm,region,*(points(v['delta'][k]) for k in ('dice','precision','recall')),
                             f"{report['omissions'][arm]['regions'][region]:+.2f}",
                             points(match['estimate']['regions'][region]['delta']['dice']) if match else '—',
                             points(report['without'][arm][region])])
    verdict = 'Failed · '+', '.join(r['failed'])+'.' if r['failed'] else 'All registered conditions passed.'
    t.update(status='Supported' if r['prediction_met'] else 'Discard',decision=lines[-1]+' '+verdict,
             next='Review competing filters and held losses before any replication.')
    _observations(t,['Grid','Control','Region','Dice Δ','Precision Δ','Recall Δ','Miss Δ (nm)',
                     'Matched Dice Δ','Dice Δ without'],rows,
                  'All changes compare spatial against the named control. Matched cutoffs target the frozen '
                  'training recall. The final column excludes the named region.')
    return [*lines,verdict,'The first two fits came from the timed fold. No encoder update was made.']
