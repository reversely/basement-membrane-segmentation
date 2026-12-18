"""Verify public evidence and attach each experiment to its hypothesis and original trigger."""
from nomad_harness.cycle_records import PROGRAMS, checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, source
from nomad_harness.trial_records import points

from . import boundary, evidence_design as design, evidence_cycle


def statement(q):
    if q['branch']=='allocation':
        return ('Compare equal areas on the same two views',
                'At all three areas the mean should improve recall and shorten omissions in four regions or more.',
                'Use the acquired view and inverse-mapped transpose separately on both grids.',
                [f"{b.capitalize()} · Separate cutoffs give {points(v['delta']['dice'])} Dice. "
                 f"Sharing the cutoff gives {points(v['shared']['dice'])}."
                 for b,v in q['facts'].items()]+['Select 80%, 100% and 120% of each acquired mask area. '
                 'Keep every tie in coordinate order and repeat all regional exclusions.'])
    if q['branch']=='dependence':
        return ('Check dependence among unequal route comparisons',
                'Every region should retain unequal contests on both grids after removing each field’s largest group.',
                'Connect contests by shared tips, added pixels or bounded missed spans.',
                [f"{g} · {v['original']['unequal']} original and {v['overlap']['unequal']} overlap contests."
                 for g,v in q['groups'].items()]+['Report connected sets and concentration. Keep each winner sealed.'])
    if q['branch']=='denominators':
        lines = [f"{grid.capitalize()} · {v['differential_sites']:,} sites distinguish paths in "
                 f"{v['differential_spans']} of {v['spans']} spans. There are {v['competing']:,} accepted bends."
                 for grid,v in q['grids'].items()]
        return ('Check the denominator before training a path scorer',
                'Each region on both grids should contain at least one pair reaching unequal counts of missed marks.',
                'Keep the original paths. Separate zero contact, equal positive counts and invalid contests.',lines+[
                'Different sites can still give a tie in coverage. Keep the identity of the better path sealed.',
                'No direction, weight, preference score or mask change enters this check.'])
    if q['branch']=='centering':
        lines = []
        if proof:=q.get('verified_bank'):
            lines.append(f"Reopened after the missing evidence was checked. Verified {proof['pairs']} training "
                         f"field and fold pairs and {proof['native_maps']} map hashes before review.")
        for category,label in (('high','excess'),('low','shortfall')):
            group = [f"{f} {v['overlap']['ratio']:.2f}×" for f,v in q['fields'].items() if v[category]]
            lines.append(f"Repeated {label} on both grids. Area ratios on overlap · "+', '.join(group)+'.')
        lines += [f"{pair['high']} and {pair['low']} differ in direction at {pair['pitch_nm']:.3f} nm per pixel."
                  for pair in q['opposing_pitch']]
        lines.append('Compare every transformation on the same stored native score. Keep each group out of calibration.')
        return ('Transfer a training cutoff between acquisitions',
                'Subtracting the field median should improve Dice without losing recall, precision or course coverage.',
                'Compare the original response, adding the median and a tied midrank on the whole field.',lines)
    if q['branch']=='alignment':
        final,late = (q['prior'][k] for k in ('final','late'))
        shifts = q['offsets'].values()
        return ('Test positional agreement between visible profiles',
                'Pairing corresponding columns should reach more marked windows than displacing one side.',
                'Use the same final projection, all nonzero shifts within each field and four reviews.',
                [f"Final reached {final['hits']} of {final['slots']} against {late['hits']} for late averaging. "
                 f"The pool permits {q['ceiling']}.",
                 f"Compare original positions with {min(shifts)} to {max(shifts)} displacements per field.",
                 'Require higher pooled and equal-region yield. Preserve the separate original final order.',
                 'All target counts were published in the preceding test. This is an exploratory comparison.'])
    if q['branch'] in ('cost','neighborhood'):
        from . import spatial_records
        return spatial_records.statement(q)
    if q['branch']=='opportunity':
        return ('Count competing routes through missed marks',
                'At least one equal-area pair should cover different marked internal pixels on each grid.',
                'Keep predictions, endpoints, length and added area fixed. Count reach before ranking.',
                [f"Straight correction failed {len(q['failed'])} conditions.",
                 'No regional mean longest omission improved against intensity alone on either grid.',
                 'Generate both routes without the image or drawing and seal every field before measuring.',
                 'A mark reached by only one route establishes an opportunity to choose. No mask changes.'])
    if q['branch']=='orientation':
        delta = q['grid_change']
        lines = [f"Overlap changed Dice by {points(delta['dice'])} and recall by {points(delta['recall'])}.",
                 'Both rose in '+', '.join(q['joint_gains'])+'.',
                 'Against block 6 the average lost recall on both grids in '+', '.join(q['losses'])+'.']
        for grid,v in q['against_middle'].items():
            lines.append(grid.capitalize()+' vs block 6 · Dice '+points(v['delta']['dice'])+
                         f" · Longest omission {v['omission_nm']:+.2f} nm.")
        return ('Test a second orientation on the same pixels',
                'Averaging both orientations should improve recognition without losing marked coverage.',
                'Compare the mean with each orientation alone, then freeze the acquired cutoff.',lines)
    if q['branch']=='selection':
        w = q['baseline']
        return ('Rank censored TEM windows using opposing flanks',
                'Late averaging should reach more drawn courses under the same four-slot budget.',
                'Keep each W winner fixed. Compare late averaging with W, middle and final rankings.',
                [f"W reached {w['hits']} of {w['slots']} slots ({w['pooled']:.2%} pooled, {w['region_mean']:.2%} with equal region weights).",
                 'No marked windows in '+', '.join(g for g,v in w['regions'].items() if not v)+'.',
                 f"Late averaging scored {q['prior']['late']['dice']:.2%} Dice on whole images. The hidden-window result is separate.",
                 'Censor all target bands together. Seal every ordering before reading any new outcome.'])
    if q['branch']=='interruptions':
        prior = q['proposed']
        counts = q['counts'][q['target']]['evaluation']
        lines = ['All five exclusion folds have bounded marked omissions in training and evaluation on both grids.',
                 q['target']+' · '+', '.join(str(n)+' on '+grid for grid,n in counts.items())+'.',
                 'The signed routing audit recovered both unchanged heads. No examples changed weights.',
                 'Each training fold sets one physical rule and fits one shared strength.']
        return 'Opposing endpoints and native contrast',prior['prediction'],prior['control'],lines
    if q['branch']=='boundaries':
        effects = [f"{name} · at matched recall, direction versus shuffle changed Dice by "
                   f"{points(v['dice'])} and contrast error by {v['error']:+.3f} grey levels."
                   for name,v in q['draws'].items()]
        for k,v in q['losses'].items():
            a,b = v['image'],v['gradient']
            effects.append(f"{k} · mismatched pixels fell from {a['error']:.2%} to {b['error']:.2%}, "
                           f"while overlap with the marked course fell from {a['intersection']} to "
                           f"{b['intersection']} of {a['marked']} pixels.")
        return ('Flank-only native profile prediction',
                'A sloping background should improve hidden-row intensity error and support for both edges.',
                'Hold the sites fixed. Compare the original gradients, flat band and line without a band.',
                effects)
    return ('Local examples from training drawings',
            'Improve Dice against all controls and recover recall and route preference in the same regions.',
            'Match source rows, projections and aggregation. Compare the nearest bank with pooled, displaced, '
            'rank-only, two-classifier and late-average controls.',
            [f"Hard-example weighting changed mean Dice by {points(q['example_gain']['dice'])} and recall by "
             f"{points(q['example_gain']['recall'])}.",
             'Regions losing recall and route preference despite higher precision · '+', '.join(q['targets'])+'.',
             f"The separate score-average control reached {q['alternative']['dice']:.2%} Dice."])


def number(x,percent=False):
    if x is None:
        return 'Unavailable'
    return f'{x:.2%}' if percent else f'{x:.3f}'


def measured_boundary(t,reg,result):
    summary = boundary.summarize(reg['inputs'],result['predictions'],result['outcomes'])
    if (result['seal']!=digest(result['predictions']) or any(result[k]!=v for k,v in summary.items())):
        raise ValueError('Reported profile outcome does not reproduce from the locked sites')
    rows = []
    labels = dict(gradient='Original gradient',flat='Flat band',sloping='Sloping band',no_band='Line only')
    for arm in reg['design']['arms']:
        v,c = summary['metrics'][arm],summary['coverage'][arm]
        rows.append([labels[arm],number(v['mae']),number(v['joint'],True),number(v['width_nm']),
                     str(c['available']),str(c['abstained']),str(c['supported']) if c['supported'] is not None else '—'])
    ok = summary['prediction_met']
    reason = (summary['unresolved_reason'] or ' '.join(summary['failures']) or
              'The sloping band passed the intensity and paired-transition criteria.')
    t.update(status='Unresolved' if ok is None else 'Supported' if ok else 'Discard',
             decision=f"{summary['common']} of {summary['total']} sites support every comparison. "+reason,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',
                    columns=['Method','MAE','Both signs','Width (nm)','Available','Abstentions','Supported'],rows=rows,
                    note='Error, edge signs and apparent width use common sites with equal region weights. '
                         'Counts include every site. The original segmentation is unchanged.'))
    lines = [t['decision'],t['observations']['note']]
    for arm,v in summary['comparisons'].items():
        change = v['delta']['mae']
        if change is not None:
            lines.append(f"Sloping versus {labels[arm]} · error {change:+.3f} grey levels "
                         f"({number(v['relative']['mae'],True)} relative).")
    return lines


def measured_reference(t,reg,r):
    from .reference_study import decide,key
    d = reg['design']
    verdict = decide(d,r['fields'],r['comparisons'])
    if (r['candidate']!=key(d['primary']) or r['control']!=key(d['baseline']) or r['reference']!=key('archive')
            or r['decision']!=verdict or r['prediction_met']!=verdict['supported']):
        raise ValueError('Altered reference score decision')
    from .reference_maps import exclusion
    for f,row in r['queries'].items():
        g = row['fold']
        sources = {k:digest(r['references'][g][k]) for k in exclusion(reg['inputs'],g,f,False)}
        if (row['field']!=f or row['training'] or row['sources']!=sources
                or any(row['thresholds'][key(a)]!=r['fields'][f]['thresholds'][key(a)]
                       or r['fields'][f]['thresholds'][key(a)]!=r['calibration'][g][a]['threshold']
                       for a in d['arms'])):
            raise ValueError('Altered reference library or training threshold')
    if set(r['queries'])!=set(r['fields']):
        raise ValueError('Missing field-level attribution')
    lines = []
    for control,row in sorted(r['comparisons'].items(),key=lambda v:v[0]==r['control']):
        x = row['estimate']
        t['effects'].append(dict(name=r['candidate']+' vs '+control,scope='Five regions · Overlap',
                                 trial=t['id'],run=t['id'],evidence='results.json',diagnostic=row['metrics'],**x))
        lines.append(f"Compared with {control} · {x['parent']['dice']:.2%} → {x['candidate']['dice']:.2%} "
                     f"Dice ({points(x['delta']['dice'])}, {x['relative']:+.2%} relative).")
    recovery = 'Recovered recall and route preference in '+(', '.join(verdict['recovered']) or 'no target region')+'.'
    failed = ' Failed Dice comparisons · '+', '.join(verdict['failed'])+'.' if verdict['failed'] else ''
    rows = [[k,points(x['dice']),points(x['precision']),points(x['recall']),points(x['route']),number(x['omission_nm'])]
            for k,x in verdict['regions'].items()]
    t.update(status='Supported' if r['prediction_met'] else 'Mixed' if not failed else 'Discard',
             decision=lines[-1]+' '+recovery+failed,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                    columns=['Region','Dice Δ','Precision Δ','Recall Δ','Route Δ','Omission Δ (nm)'],
                    note='Changes are against the frozen classifier on the same fields. Shorter omissions are better.'))
    return [recovery+failed,*lines]


def measured_allocation(t,reg,r):
    from .budget_study import validate
    _,parent = design.parent(reg['design']['source_trial'])
    summary = validate(r,parent)
    lines,rows = [],[]
    for grid,observed in summary['grids'].items():
        for budget,block in observed.items():
            names = block['joint_regions']
            label = ' and '.join(names) if names else 'no regions'
            lines.append(f"{grid.capitalize()} · {budget}× area · Both contrasts improved recall and shortened "
                         f"omissions in {label}.")
            for arm,comparison in block['controls'].items():
                delta = comparison['delta']
                omitted = comparison['without'].values()
                rows.append([grid.capitalize(),budget+'×',arm,points(delta['recall']),
                             f"{delta['omission_nm']:+.2f}",points(min(x['recall'] for x in omitted)),
                             f"{max(x['omission_nm'] for x in omitted):+.2f}",', '.join(names) or 'None'])
                change = comparison['changes']
                lines.append(f"Against {arm} · recall {points(delta['recall'])}, omission "
                             f"{delta['omission_nm']:+.2f} nm, {change['gained']:,} marks gained and "
                             f"{change['lost']:,} lost at equal area.")
    passed = sum(summary['checks'].values())
    verdict = f"{passed} of {len(summary['checks'])} grid and area combinations passed all criteria."
    t.update(status='Supported' if r['prediction_met'] else 'Discard',decision=verdict,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                columns=['Grid','Area','Against','Recall Δ','Omission Δ (nm)','Min recall Δ','Max omission Δ (nm)',
                         'Joint winners'],
                note='The last two changes are the worst results when excluding each region in turn. '
                     'A joint winner gains recall and shortens omissions against both single views.'))
    return [verdict,*lines]


def measured_dependence(t,reg,r):
    from .dependence_study import validate
    value = validate(r)
    if reg['design']['counts']!=value['counts']:
        raise ValueError('Different signed denominator')
    lines,rows = [],[]
    for g,grids in value['groups'].items():
        for grid,v in grids.items():
            rows.append([g,grid.capitalize(),str(v['unequal']),str(v['components']),f"{v['largest_share']:.2%}",
                         f"{v['effective']:.2f}",str(v['residual']),str(v['residual_fields'])])
            lines.append(f"{g} · {grid} · {v['components']} components cover {v['unequal']} contests. "
                         f"{v['residual']} remain after removing the largest component in each field.")
    missing = ', '.join(v['fold']+' '+v['grid'] for v in value['missing'])
    verdict = ('No remaining contest in '+missing+'.' if missing else
               'Every region retained at least one contest on each grid. A scoring decision is still required.')
    t.update(status='Supported' if r['prediction_met'] else 'Unresolved',decision=verdict,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                columns=['Region','Grid','Unequal','Components','Largest share','Effective count','Remaining',
                         'Fields left'],note='The effective count measures concentration. '
                         'No preferences or path scores were revealed.'))
    return [verdict,*lines]


def measured_interruptions(t,reg,r):
    from . import interruption_assessment, interruption_trial
    order = [f for fold in reg['inputs'].values() for f in fold['test']]
    summary = interruption_assessment.summarize(r['evaluations'],order)
    trained = {g:dict(fit=row,policy=r['policies'][g],proposals=r['training_proposals'][g],
                      calibration={k:v['calibration'][g] for k,v in summary['grids'].items()})
               for g,row in r['fits'].items()}
    if (summary!=r['summary'] or r['prediction_met']!=summary['prediction_met']
            or interruption_trial.require_seal(trained,r['predictions'])!=r['barrier']
            or r['proposals']!={f:v['proposals'] for f,v in r['predictions'].items()}):
        raise ValueError('The exclusion scores or paired-area barrier did not reproduce')
    for f,rows in r['evaluations'].items():
        for grid,row in rows.items():
            if row['products']!=r['predictions'][f]['products'][grid]:
                raise ValueError('The public score used a different prediction product')
    packet = interruption_assessment.evidence(summary)
    lines,rows = [],[]
    for grid in ('original','overlap'):
        for rival in ('intensity','late'):
            control = grid+'-'+rival
            stats = summary['grids'][grid]['comparisons'][control]
            note = packet['grids'][grid]['controls'][rival]
            t['effects'].append(dict(name='Direction vs '+rival,scope='Five regions · '+grid.capitalize(),
                                     trial=t['id'],run=t['id'],evidence='results.json',
                                     diagnostic=stats['metrics'],**stats['estimate']))
            lines.append(grid.capitalize()+' vs '+rival+' · '+note['display']+
                         f" ({note['relative_dice']:+.4%} relative Dice).")
            for g,omission in note['regions_nm'].items():
                rows.append([grid,rival,g,points(note['regional_dice'][g]),f'{omission:+.3f}',
                             f"{note['without_nm'][g]:+.3f}"])
    n = len(summary['failed'])
    decision = f'{n} conditions failed. ' if n else 'All registered conditions passed. '
    lines.append(decision+'Marked omissions do not establish anatomical continuity.')
    if n:
        lines.append('Failed conditions · '+', '.join(summary['failed']))
    t.update(status='Supported' if r['prediction_met'] else 'Discard',decision=decision+lines[3],
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                    columns=['Grid','Control','Region','Dice Δ','Omission Δ (nm)','Mean without region (nm)'],
                    note='Each omission difference must be negative. Ties fail. Keep the unchanged and equal-area controls separate.'))
    return lines


def measured_selection(t,reg,result):
    from . import selector_assessment as assessment
    s = assessment.summarize(result['predictions'],result['samples'])
    if (result['seal']!=digest(result['predictions']) or s!=result['summary']
            or set(reg['inputs'])!=set(result['predictions']) or s['prediction_met']!=result['prediction_met']):
        raise ValueError('The hidden-window decision disagrees with the sealed review slots')
    w,c = (s['scores'][a] for a in ('w','late'))
    actual = s['effects']['late']['actual']
    status = dict(support='Supported',unresolved='Unresolved',reject='Discard')[s['decision']]
    relative = f"{actual['relative']:+.2%} relative" if actual['relative'] is not None else 'relative change unavailable'
    lines = [f"Late reached {c['hits']} of {c['slots']} slots against {w['hits']} for W. "
             f"Equal-region hit rate {w['region_mean']:.2%} → {c['region_mean']:.2%} "
             f"({points(actual['region_mean'])}, {relative}).",
             f"Pool ceiling {s['ceiling']} of {w['slots']} slots. {s['available']} of {s['opportunities']} scored windows contain marks. "
             f"The other {s['unscored']} windows have no drawing.",
             f"Strict regional gains in {actual['wins']} groups. Decision under cutoff ties · {s['decision']}."]
    for a in reg['design']['arms']:
        x = s['scores'][a]
        lines.append(f"{a} · {x['hits']}/{x['slots']} · {x['pooled']:.2%} pooled · {x['region_mean']:.2%} equal regions · "
                     f"{x['marked']:,} marked of {x['pixels']:,} pixels.")
    rows = []
    for f,r in sorted(s['fields'].items()):
        v = r['arms']['late']
        rows.append([r['group'],f,*[str(r['arms'][a]['hits']) for a in reg['design']['arms']],
                     str(len(v['gained'])),str(len(v['lost'])),str(r['ceiling'])])
    t.update(status=status,decision=lines[0]+' '+lines[2],
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',
                               columns=['Region','Field','W','Middle','Final','Late','Gains','Losses','Ceiling'],
                               rows=rows,note='Hits per four review slots. Gains and losses compare late with W. '
                                              'The ceiling counts the most hits possible in the available pool.'))
    return lines


def measured_denominators(t,reg,r):
    from . import denominator_study
    c = denominator_study.validate(r)
    if c['assessment']!=reg['design']['authority'] or c['barrier']!=reg['design']['barrier']:
        raise ValueError('Denominators belong to a different path library')
    rows,lines = [],[]
    for grid in reg['design']['grids']:
        total = sum(g[grid]['competing'] for g in c['groups'].values())
        unequal = sum(g[grid]['unequal'] for g in c['groups'].values())
        lines.append(f"{grid.capitalize()} · {unequal:,} of {total:,} pairs ({unequal/total:.2%}) reached unequal counts.")
        for group,v in sorted(c['groups'].items()):
            x = v[grid]
            rows.append([grid,group,f"{x['represented_fields']}/{x['fields']}",
                         *[str(x[k]) for k in ('endpoint_pairs','competing','zero_zero','tied_positive','invalid','unequal')]])
    missing = ', '.join(v['fold']+' on '+v['grid'] for v in c['missing'])
    lines.append(('Unresolved · '+missing+'.') if missing else
                 'All ten region and grid combinations have a nonempty denominator. No ranking was tested.')
    t.update(status='Supported' if c['eligible'] else 'Unresolved',decision=' '.join(lines),
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',
                columns=['Grid','Region','Fields','Tip pairs','Bends','No hits','Tied','Invalid','Unequal'],rows=rows,
                note='Fields with unequal contact counts over marked fields. Several bends can share the same two tips.'))
    return lines


def measured_centering(t,reg,r):
    from nomad_harness.five_trial import key
    from . import field_design, field_trial, field_assessment
    d = reg['design']
    _,previous = design.parent(d['source_trial'])
    cache,bank = field_design.bank(d)
    if (cache!=d['cache'] or r!=field_trial.release(bank,previous,r['training'],r['predictions'],
                                                  r['barrier'],r['evaluations'])):
        raise ValueError('The centering evidence must reproduce from the published projection bank')
    lines,rows = [],[]
    for grid in d['grids']:
        report = r['grids'][grid]
        for arm in reversed(field_assessment.REFERENCES):
            stats = report['comparisons'][key(arm,grid)]
            x = stats['estimate']
            t['effects'].append(dict(name='Centered vs '+arm,scope='Five regions · '+grid.capitalize(),
                trial=t['id'],run=t['id'],evidence='results.json',diagnostic=stats['metrics'],**x))
            lines.append(f"{grid.capitalize()} vs {arm} · Dice {x['candidate']['dice']:.4%} · "
                         f"{points(x['delta']['dice'])} ({x['relative']:+.3%} relative) · "
                         f"Longest miss {report['omissions'][arm]['mean']:+.2f} nm.")
        for f,v in sorted(r['fields'].items()):
            ratio = v['ratios'][grid]
            changed = v['transitions'][grid]['vs_late'][d['primary']]
            delta = report['effects']['late']['fields'][f]['points']
            rows.append([grid,f,f"{ratio['late']:.3f}",f"{ratio[d['primary']]:.3f}",
                         '—' if delta['dice'] is None else f"{delta['dice']:+.3f}",
                         str(changed['recovered']),str(changed['lost']),str(changed['new_unmarked']),
                         str(v['audit'][grid][d['primary']]['rounding']['changed'])])
    verdict = 'Failed · '+', '.join(r['failed'])+'.' if r['failed'] else 'All registered conditions passed.'
    t.update(status='Supported' if r['prediction_met'] else 'Discard',decision=lines[-1]+' '+verdict,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',
                columns=['Grid','Field','Raw area','Centered area','Dice Δ (pp)','Recovered','Lost','New unmarked','Rounded'],
                rows=rows,note='Area is selected divided by painted pixels. Changes compare centering against '
                               'unchanged scores. Rounded counts binary decisions affected by float32 conversion.'))
    for f,v in r['grids']['overlap']['sentinels'].items():
        lines.append(f"{f} · {v['metric']} changed by {points(v['delta'])} on overlap.")
    return [*lines,verdict]


def measured_alignment(t,reg,r):
    from . import alignment_design, alignment_trial
    s = alignment_trial.validate(reg,r,*alignment_design.released())
    pooled,regions = s['pooled'],s['region_mean']
    lines = [f"Aligned reached {pooled['aligned_hits']} of {pooled['slots']} slots. Across displacements "
             f"the field-weighted expectation was {pooled['shifted_hits']['value']:.3f} hits "
             f"({points(pooled['delta']['value'])} pooled).",
             f"Equal-region yield {regions['shifted']['value']:.2%} shifted → {regions['aligned']['value']:.2%} aligned "
             f"({points(regions['delta']['value'])}).",
             f"Original final ranking reached {pooled['final_hits']} slots. Aligned minus final "
             f"{points(regions['vs_final']['value'])} across regions. {s['unscored']} windows lack drawings."]
    base = regions['shifted']['value']
    if base:
        lines[1] += f" Relative change {regions['delta']['value']/base:+.2%}."
    for g,v in s['regions'].items():
        lines.append(f"{g} · {v['aligned_hits']}/{v['slots']} aligned vs {v['shifted_hits']['value']:.3f} shifted. "
                     f"Excluding {g}, the regional change was {points(s['leave_out'][g]['value'])}.")
    rows = [[v['fold'],f,str(v['aligned_hits']),f"{v['shifted_hits']['value']:.3f}",str(v['final_hits']),
             points(v['delta']['value']),str(v['offsets']),str(v['identical']),str(v['tied'])]
            for f,v in sorted(s['fields'].items())]
    t.update(status='Supported' if s['prediction_met'] else 'Discard',
             decision=' '.join(lines[:3]),
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',
                               columns=['Region','Field','Aligned','Mean shifted','Final','Change','Shifts','Same four','Ties'],
                               rows=rows,note='Hits in four slots. Each displacement has equal weight within a field. '
                                              'Same four counts identical selections. Ties cross the fourth slot.'))
    return lines


def measured_opportunity(t,reg,r):
    from . import route_trial
    s = route_trial.validate(r)
    rows,lines = [],[]
    for grid,result in s['grids'].items():
        lines.append(f"{grid.capitalize()} · {result['competing']:,} competing pairs reached "
                     f"{result['reached_spans']:,} of {result['spans']:,} bounded spans. "
                     f"{result['differential_sites']:,} marked pixels could distinguish the two routes "
                     f"across {len(result['regions'])} regions.")
        for f,values in sorted(r['evaluations'].items()):
            v = values[grid]
            p = r['predictions'][f][grid]
            source = reg['inputs'][f][grid]
            if p['input']!=digest(source) or v['inventory']!=source['inventory'] or v['result']!=reg['design']['result']:
                raise ValueError('Different frozen route opportunity source')
            rows.append([grid,v['fold'],f,*[str(v[k]) for k in ('nearby','competing','spans','reached_spans',
                                                                 'reached_sites','differential_sites')]])
    verdict = ('Both grids permit a ranking comparison.' if s['eligible'] else s['reason'])
    lines.append(verdict+' These are possible contacts. No segmentation has changed.')
    t.update(status='Supported' if s['eligible'] else 'Discard',decision=' '.join(lines),
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                  columns=['Grid','Region','Field','Tip pairs','Choices','Spans','Reached','Pixels','Different'],
                  note='Different counts marked internal pixels reached by exactly one route in a pair. '
                       'Alternative paths can overlap. Their union is an upper bound on reach.'))
    return lines


def measured_orientation(t,reg,r):
    from . import orientation_trial
    d = reg['design']
    _,previous = design.parent(d['source_trial'])
    checked = orientation_trial.release(d,previous,r['features'],r['training'],r['predictions'],
                                        r['barrier'],r['evaluations'],reg['models']['encoder_digest'])
    if checked!=r:
        raise ValueError('Different orientation evidence or decision after replay')
    packet = evidence_cycle.measurement(d['branch'],r)
    lines,rows = [],[]
    for grid in d['grids']:
        for arm in reversed(d['controls']):
            info = packet['grids'][grid]
            x = info['controls'][arm]
            stats = r['grids'][grid]['comparisons'][grid+'-'+arm]
            t['effects'].append(dict(name='Mean vs '+arm,scope='Five regions · '+grid.capitalize(),
                trial=t['id'],run=t['id'],evidence='results.json',diagnostic=stats['metrics'],**stats['estimate']))
            loss = ' Precision fell.' if x['delta']['precision']<0 else ''
            lines.append(f"{grid.capitalize()} vs {arm} · {info['mean']['dice']:.4%} Dice "
                         f"({points(x['delta']['dice'])}, {x['relative_dice']:+.3%} relative) · "
                         f"Shared cutoff {points(x['shared']['dice'])} · Longest miss {x['omission_nm']:+.2f} nm."+loss)
            for g,v in x['regions'].items():
                rows.append([grid,arm,g,points(v['dice']),points(v['precision']),points(v['recall']),
                             f"{x['by_region_nm'][g]:+.2f}",points(x['without'][g])])
    verdict = 'Failed · '+', '.join(r['failed'])+'.' if r['failed'] else 'All registered conditions passed.'
    t.update(status='Supported' if r['prediction_met'] else 'Discard',decision=lines[-1]+' '+verdict,
             observations=dict(run=t['id'],source='experiments/'+t['id']+'/results.json',rows=rows,
                columns=['Grid','Control','Region','Dice Δ','Precision Δ','Recall Δ','Omission Δ (nm)','Dice Δ without'],
                note='All changes compare the mean to one orientation. The last column omits the named region.'))
    lines.append(verdict)
    for grid,v in packet['grids'].items():
        lines.append(grid.capitalize()+' · Recall against block 6 · '+
                     ' · '.join(g+' '+points(v['recall_against_middle'][g]) for g in d['losses'])+'.')
    lines.append('This measures sensitivity to one axis exchange on the existing drawings.')
    return lines


def attach(root,program,topics,by_area,append):
    if program['plan']['policy'].get('kind')=='spatial-readout':
        from . import spatial_design, spatial_records
        plan,specs = spatial_design.specification(root)
        for branch,measure in ((spatial_design.PILOT,spatial_records.cost),
                               (spatial_design.MAIN,spatial_records.scored)):
            if (root/branch/'screening.json').is_file():
                _attach(root,program,topics,by_area,append,branch,specs[branch],
                        spatial_design.question(root,branch),lambda:spatial_design.authorized(root,branch),measure)
        return True
    if program['plan']['policy'].get('kind')!=design.KIND:
        return False
    branch, = program['plan']['policy']['experiments']
    folder = root/branch
    if not (folder/'screening.json').is_file():
        return True
    controller = evidence_cycle.definition(program['plan'])
    plan,branch,spec = controller.specification(root)
    measure = dict(boundaries=measured_boundary,references=measured_reference,orientation=measured_orientation,
                   opportunity=measured_opportunity,alignment=measured_alignment,centering=measured_centering,
                   denominators=measured_denominators,dependence=measured_dependence,allocation=measured_allocation,
                   interruptions=measured_interruptions,selection=measured_selection)[branch]
    return _attach(root,program,topics,by_area,append,branch,spec,controller.question(root),
                   lambda:controller.authorized(root),measure)


def _attach(root,program,topics,by_area,append,branch,spec,q,authorize,measure):
    folder = root/branch
    plan = program['plan']
    screen = read(folder/'screening.json')
    name = spec['trial']
    if screen['question']!=q or name in topics:
        raise ValueError('Different trigger or duplicate study')
    records = dict(screening=screen)
    program.setdefault('evidence',{})[branch] = records
    method,prediction,controls,lines = statement(q)
    related = list(plan['seeds'])
    if 'prior_review' in q:
        related.append(q['prior_review']['trial'])
    if branch=='neighborhood':
        related.append(q['pilot']['trial'])
    if branch=='denominators':
        from .route_review import KIND
        related.append(KIND)
    tags = [name,*related]
    t = topics[name] = dict(id=name,area=spec['area'],title=spec['title'],method=method,
                prior=q['source_trial'],related=related,effects=[],proposals=[],
                status='Review' if q['eligible'] else 'Closed',prediction=prediction,control=controls,
                decision=' '.join(lines),next='Assess the controlled comparison and the evidence against it.',
                evidence_map=spec['evidence'],criterion=lines,cycle=plan['id'],
                screening=(folder/'screening.json').relative_to(PUBLIC.parent).as_posix())
    by_area[t['area']]['threads'].append(t)
    if branch=='boundaries':
        t['focus'] = next(iter(q['losses']),None)
    for other in t['related']:
        topics[other]['related'].append(name)
    append(screen['completed'],'Evidence review',t['title'],tags,t['related'],lines,name+'-screening',folder/'screening.json')
    if not (folder/'assignment.json').is_file():
        return True
    item = records['assignment'] = read(folder/'assignment.json')
    v = item['review']
    design.validate(v)
    if item['screening']!=digest(screen) or item['response_digest']!=digest(v):
        raise ValueError('Unbound investigator decision')
    t.update(status='Approved' if v['action']=='compare' else 'Deferred',decision=v['reason'],
             prediction=v['prediction'],caution=v['counterexample'],falsifier=v['falsifier'],next=v['falsifier'])
    append(item['completed'],'Investigator','Assess '+t['title'],tags,t['related'],
           [v[k] for k in ('reason','prediction','counterexample','falsifier','limitation')],
           name+'-assignment',folder/'assignment.json')
    if not (folder/'registration.json').exists():
        return True
    receipt = records['registration'] = read(folder/'registration.json')
    path = PUBLIC/name
    reg = read(path/'registration.json')
    d = authorize()
    if (receipt['registration']!=digest(reg) or receipt['assignment']!=digest(item)
            or receipt['name']!=name or d!=reg['design'] or d!=read(path/'design.json')
            or reg['protocol']!=source(path/'protocol.md')):
        raise ValueError('Unbound measurement registration')
    t.update(status='Registered',trial=name,registration=dict(identity=digest(reg),design=d),
             next='Verify all measurements after the prediction lock.')
    append(receipt['completed'],'Registration',method,tags,[name],[t['prediction'],t['control'],t['falsifier']],
           name+'-registration',folder/'registration.json')
    from . import pre_reveal
    pre_reveal.require_repair(plan,reg)
    if predecessor:=plan['policy'].get('replaces'):
        t['related'].append(predecessor)
    if stop:=pre_reveal.replacement(folder):
        incident = stop['incident']
        if (PROGRAMS/stop['cycle']/branch/'screening.json').is_file():
            t['related'].append(stop['trial'])
        t.update(status='Superseded',superseded_by=stop['trial'],next=stop['reason'],
                 decision='Stopped before any prediction committed. '+incident['reason'])
        append(incident['failed'],'Implementation stop',method,tags,[name],
               [stop['reason'],incident['reason'],f"{incident['cpu_seconds']:.4f} CPU seconds. "
                "No predictions committed. No evaluation drawing opened."],
               name+'-stop',folder/'pre-reveal-stop.json')
        return True
    release = checked_result(name,digest(reg))
    if not release:
        return True
    t['outcome'] = release
    lines = measure(t,reg,release['results'])
    cost = release['cost']
    fits = d['limits']['max_fits']
    training = f'{fits} training-only strengths.' if fits else 'No new fits.'
    if branch in ('cost','neighborhood'):
        training = f'{fits} new residual fits.'
    lines.append(f"{cost['elapsed_seconds']/60:.1f} minutes across {cost['attempts']} attempts. "+training)
    append(release['completed'],'Measured result',t['title'],tags,[name],lines,name+'-result',path/'results.json')
    if not (folder/'interpretation.json').is_file():
        return True
    item = records['interpretation'] = read(folder/'interpretation.json')
    v = item['hypotheses']
    if (digest(v)!=item['response_digest'] or item['outcome']!=release['result_digest']
            or item['packet']!=digest(evidence_cycle.measurement(branch,release['results']))):
        raise ValueError('Different experiment interpretation')
    t['next'] = v['question']
    append(item['completed'],'Interpretation',t['title'],tags,[name],
           [v[k] for k in ('finding','counterexample','mechanism','limitation','question')],
           name+'-interpretation',folder/'interpretation.json')
    follow = folder/'followup'/'review.json'
    if follow.is_file():
        report = records['review'] = read(follow)
        v = report['review']
        if report['response_digest']!=digest(v) or report['interpretation']!=digest(item):
            raise ValueError('Tampered measurement review')
        t['next'] = v['action'].capitalize()+' · '+v['change']
        append(report['completed'],'Literature review',method+' · '+v['action'],tags,[name],
               [v[k] for k in ('finding','limitation','change','control','prediction','reject_if','prerequisites')],
               name+'-followup',follow)
    return True


def ranked(topics,archive):
    for t in topics.values():
        if 'outcome' not in t or t.get('registration',{}).get('design',{}).get('operator') not in (
                'reference-recognition','axis-exchange','spatial-head','field-centering'):
            continue
        d = t['registration']['design']
        r = t['outcome']['results']
        exchange = d['operator'] in ('axis-exchange','spatial-head','field-centering')
        _,precedent = design.parent(d['source_trial'] if exchange else d['latest'])
        controls = ({r['reference']:r['reference'],r['control']:'overlap-late'} if exchange else
                    {k:k for k in (r['reference'],r['control'],'overlap-'+d['alternate'],'overlap-late')})
        for f,row in r['fields'].items():
            old = precedent['fields'][f]
            for k in ('metrics','thresholds','extra'):
                for control,source_label in controls.items():
                    if row[k][control]!=old[k][source_label]:
                        raise ValueError('A verified comparator changed')
        scores = {k:v['estimate']['delta']['dice'] for k,v in r['comparisons'].items()}
        ref = r['comparisons'][r['reference']]
        effect = ref['estimate']
        if effect['parent']!=archive['estimate']['candidate']:
            raise ValueError('The archive comparison changed')
        yield dict(trial=t['id'],title=t['title'],arm=r['candidate'],completed=t['outcome']['completed'],
                   controls=scores,supported=r['prediction_met'],primary=True,reference=effect['parent'],
                   diagnostics=ref['metrics'],**{k:v for k,v in effect.items() if k!='parent'})
