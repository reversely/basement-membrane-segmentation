"""The chain from a diagnostic to code and independent admission, with no fabricated scores."""
from statistics import mean

from . import fixed_coding, implementation_design, loss_cycle
from .data import GROUPS, MARKED
from .fixed_board import paired
from .research import revision_digest
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def omission_summary(r,control):
    if set(r['fields'])!=set(MARKED):
        raise ValueError('Incomplete omission data')
    by_field = {f:v['extra'][r['candidate']]-v['extra'][control] for f,v in r['fields'].items()}
    by_region = {g:mean(x for f,x in by_field.items() if MARKED[f]['group']==g) for g in GROUPS}
    return dict(fields=by_field,regions=by_region,field_mean=mean(by_field.values()),
                region_mean=mean(by_region.values()))


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result, fixed
    program['implementations'] = []
    for path in sorted((root/'implementations').glob('*/screening.json')):
        folder = path.parent
        parent = slug(folder.name)
        screening = read(path)
        q = screening['question']
        if q!=implementation_design.question(root,parent):
            raise ValueError('Changed implementation eligibility for '+parent)
        history = dict(screening=screening)
        program['implementations'].append(history)
        diagnostic = q['source']
        name = 'loss-'+parent
        title = ('Train on the lowest-scoring quarter of the centerline' if q['factor']=='depth' else
                 'Reward coverage of each complete training centerline')
        append(screening['completed'],'Eligibility','Implementation review · '+diagnostic,
               [parent,diagnostic],[diagnostic],[q['interpretation_text']['next_experiment'],q['reason']],
               root.name+'-implementation-'+parent,path)
        path = folder/'assignment.json'
        if not path.is_file():
            continue
        assignment = history['assignment'] = read(path)
        v = assignment['decision']
        if q!=assignment['question'] or digest(v)!=assignment['response_digest']:
            raise ValueError('Unbound operator assignment')
        implementation_design.validate_choice(q,v)
        family = v['operator']
        if family=='defer':
            append(assignment['completed'],'Deferred','Defer implementation · '+parent,[parent,diagnostic],
                   [diagnostic],[v['reason'],v['risk']],root.name+'-defer-'+parent,path)
            continue
        row = dict(id=name,area=q['area'],title=title,method=family,prior=parent,related=[parent,diagnostic],
                   prediction=v['prediction'],control=v['control'],status='Assigned',decision=v['reason'],
                   next='Submit the objective and tests for independent review.',effects=[],proposals=[])
        if name in topics:
            raise ValueError('Duplicate loss implementation thread')
        topics[name] = row
        by_area[q['area']]['threads'].append(row)
        for thread in row['related']:
            topics[thread]['related'].append(name)
        tags = [name,diagnostic,parent]
        append(assignment['completed'],'Implementation assigned',title,tags,[diagnostic],
               [v['reason'],q['proposal']['change'],v['control'],v['prediction'],v['risk'],v['reject_if'],
                f"{q['fits']} fits reserved. Source IDs · "+', '.join(v['citations'])],
               root.name+'-assigned-'+parent,path)
        path = folder/'submission.json'
        if not path.is_file():
            continue
        submission = read(path)
        key = fixed_coding.scope(assignment)
        brief,_,_ = fixed_coding.brief(root,assignment)
        rev = revision_digest(key+'-objective',brief,submission['patch'],submission['tests'])
        if submission['revision']!=rev or submission['scope']!=key:
            raise ValueError('Incorrect scoped source revision')
        history['submission'] = {k:submission[k] for k in ('completed','revision','turn','usage')}
        row.update(status='Submitted',decision='An implementation agent submitted a candidate and tests.',
                   next='Check values and gradients on real training observations in isolated processes.')
        append(submission['completed'],'Source submitted',title+' · submitted',tags,[diagnostic],
               [row['decision'],f"Revision {rev} covers the change, tests and complete authorization.",
                row['next']],root.name+'-submitted-'+parent,path)
        path = folder/'validation.json'
        if not path.is_file():
            continue
        validation = history['validation'] = read(path)
        design = implementation_design.design(root,assignment,validation)
        if validation['submission']!=digest(submission) or rev!=design['revision']:
            raise ValueError('Changed build verification')
        processes = validation['processes']
        tests = processes['tests']['passed']
        checks = processes['unchanged']['checks']+processes['penalty']['checks']
        n = sum(x['count'] for x in validation['inputs']['fields'])
        summary = (f"{tests} agent tests passed. Independent checks covered {len(checks)} value and gradient "
                   f"comparisons using {n:,} real training logits and their subsets.")
        row.update(status='Validated',decision=summary,next='Fit both arms in all five regions and seal predictions.')
        append(validation['completed'],'Independent checks',title+' · ready to fit',tags,[diagnostic],
               [summary,f"Maximum absolute gradient error {max(x['gradient_error'] for x in checks):.3g}. "
                'The unchanged function and candidate ran separately from the submitted tests.',
                'No test score is an efficacy measurement. '+row['next']],root.name+'-validated-'+parent,path)
        job = folder/'job.json'
        if not job.is_file():
            continue
        target = PUBLIC/name
        hist = history['job'] = read(job)
        reg = read(target/'registration.json')
        if (hist['registration']!=digest(reg) or hist['name']!=name or reg['design']!=design
                or design!=read(target/'design.json') or reg['protocol']!=source(target/'protocol.md')
                or reg['parent']!=digest(read(PUBLIC/parent/'registration.json'))
                or reg['parent_result']!=read(PUBLIC/parent/'results.json')['result_digest']):
            raise ValueError('Unbound objective registration')
        row.update(trial=name,registration=dict(design=design,identity=digest(reg)),status='Registered')
        append(hist['created'],'Controlled fit',title+' · five regions',tags,[name],
               [v['prediction'],v['control'],v['reject_if'],
                'The zero-weight fit must reproduce the parent before the supplied objective can be compared.'],
               root.name+'-fit-'+parent,job)
        recovery = folder/'transport.json'
        if recovery.exists():
            from . import loss_transport
            new = history['transport'] = read(recovery)
            old = name
            name = slug(new['name'])
            target = PUBLIC/name
            proof = read(target/'transport.json')
            next_reg = read(target/'registration.json')
            d = loss_transport.design(design,proof)
            if (new['prior']!=hist or new['proof']!=digest(proof) or proof['registration']!=digest(reg)
                    or next_reg['imported']!=digest(reg) or next_reg['design']!=d or d['proposal']!=name
                    or next_reg['protocol']!=source(target/'protocol.md') or next_reg['design']!=read(target/'design.json')
                    or new['registration']!=digest(next_reg) or name in topics or (PUBLIC/old/'results.json').exists()):
                raise ValueError('Unbound model transport')
            reg = next_reg
            row.update(status='Superseded',superseded_by=name,
                       decision='Raw parent logits did not reproduce on '+proof['field']+'.',
                       next='Compare the corrected checkpoint layout in '+name+'.')
            row['related'].append(name)
            tags = [name,old,diagnostic,parent]
            counts = [f"{g} · {x['differing']} differing logits. Maximum absolute change {x['max_absolute']:.6g}."
                      for g,x in proof['failed'][0].items()]
            append(proof['stopped'],'Blocked',title+' · control mismatch',tags,[old],
                   [row['decision'],*counts,'Evaluation never opened. The isolated worker returned the same '
                    'learned parameters in C order. The original first matrix was transposed.'],
                   root.name+'-layout-failure-'+parent,target/'transport.json')
            row = dict(id=name,area=q['area'],title=title,method=family,prior=old,related=[old,parent,diagnostic],
                       prediction=v['prediction'],control=v['control'],status='Registered',effects=[],proposals=[],
                       trial=name,registration=dict(design=d,identity=digest(reg)),
                       decision='Decode all ten committed heads with their original parameter layout.',
                       next='Verify both grids before the common five-region evaluation.')
            topics[name] = row
            by_area[q['area']]['threads'].append(row)
            for t in (parent,diagnostic):
                topics[t]['related'].append(name)
            append(new['created'],'Controlled inference',title+' · reproduce parent layout',tags,[name],
                   [row['decision'],'Both arms retain their own learned weights. Require byte-identical '
                    'control checkpoints, exact thresholds and raw logits. Repeat all calibration and prediction.',
                    v['control'],v['reject_if']],root.name+'-layout-'+parent,recovery)
        result = checked_result(name,digest(reg))
        if not result:
            continue
        row['outcome'] = result
        r = result['results']
        fixed(row,r)
        primary = r['candidate']
        e = r['comparisons'][r['control']]['estimate']
        delta = ', '.join(g+' '+points(x['delta']['dice']) for g,x in e['regions'].items())
        decision = (points(e['delta']['dice'])+f" against zero weight ({e['relative']:+.2%} relative).")
        lengths = row['omissions'] = omission_summary(r,r['control'])
        weighted = (f"Longest omission against zero weight · {lengths['region_mean']:+.2f} nm "
                    f"with equal region weights. The simple mean across nine fields is "
                    f"{lengths['field_mean']:+.2f} nm. Negative changes mean shorter omissions.")
        row['decision'] += ' '+decision+' '+weighted
        row['observations'] = dict(run=design['study'],source='experiments/'+name+'/results.json',
            columns=['Region','Dice vs zero weight','Precision','Recall','Longest miss'],
            rows=[[g,*[points(x['delta'][m]) for m in ('dice','precision','recall')],
                   f"{lengths['regions'][g]:+.2f} nm"] for g,x in e['regions'].items()],
            note='Changes against the zero-weight training control. '+weighted)
        row['next'] = 'Check the original rejection rule and the cost in missed length.'
        append(result['completed'],'Measured result','Result · '+title,tags,[name],
               [row['decision'],'Regional changes against zero weight · '+delta,
                'Longest missed stretch change against zero weight · '+', '.join(
                   f"{f} {x['extra'][primary]-x['extra'][r['control']]:+.1f} nm" for f,x in r['fields'].items())],
               root.name+'-outcome-'+parent,target/'results.json')
        path = folder/'report.json'
        if path.is_file():
            report = history['report'] = read(path)
            review = report['review']
            if (report['registration']!=digest(reg) or report['outcome']!=digest(r)
                    or report['packet']!=digest(loss_cycle.packet(assignment,reg,r))
                    or report['response_digest']!=digest(review)):
                raise ValueError('Changed objective interpretation')
            row['next'] = review['next_experiment']
            append(report['completed'],'Investigator',title+' · '+review['mechanism'],tags,[name],
                [weighted,*[review[k] for k in ('finding','regional_risk','reasoning','next_experiment','control','reject_if')]],
                root.name+'-review-'+parent,path)


def ranked(topics,archive):
    """Extend the frozen ranking policy with independently bound objective trials."""
    for t in topics.values():
        if 'outcome' not in t or 'registration' not in t:
            continue
        d = t['registration']['design']
        if d['operator']!='fixed-loss':
            continue
        r = t['outcome']['results']
        a,ref = r['candidate'],r['reference']
        if (a!='overlap-penalty' or ref!='overlap-archive' or r['control']!='overlap-unchanged'
               or d['search']!='all' or d['study']!=archive['run'] or d['parent']!='W+E'
               or set(r['fields'])!=set(MARKED)):
            raise ValueError('Unexpected primary objective comparison')
        for field,v in r['fields'].items():
            counts = v['metrics']
            if (counts['overlap-parent']['whole']!=counts[r['control']]['whole']
                    or any(counts[ref]['whole'][m]!=archive['fields'][field]['changed'][m]
                           for m in ('painted','predicted','intersection'))
                    or any(k['whole']['painted']!=counts[ref]['whole']['painted'] for k in counts.values())):
                raise ValueError('Inconsistent original drawing or reference prediction')
        controls = {}
        for k in (ref,'overlap-linear','overlap-parent',r['control']):
            result = paired(r['fields'],a,k)
            if result!=r['comparisons'][k]['estimate']:
                raise ValueError('Training effect does not match field counts')
            controls[k] = result['delta']['dice']
        effect = r['comparisons'][ref]
        estimate = effect['estimate']
        if (r['prediction_met']!=(min(controls.values())>0) or r['mask_gain']!=(controls[ref]>0)
                or estimate['parent']!=archive['estimate']['candidate']):
            raise ValueError('Unsupported training effect')
        yield dict(trial=t['id'],title=t['title'],arm=a,completed=t['outcome']['completed'],
                   controls=controls,supported=r['prediction_met'],primary=True,reference=estimate['parent'],
                   diagnostics=effect['metrics'],**{k:v for k,v in estimate.items() if k!='parent'})
