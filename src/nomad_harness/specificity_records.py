"""Explain which observations justified the control and separate attribution from mask quality."""
from . import site_measure, specificity_cycle, specificity_design, specificity_trial
from .data import MARKED
from .fixed_board import paired
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result, fixed
    program['specificity'] = []
    for path in sorted((root/'specificity').glob('*/screening.json')):
        folder = path.parent
        parent = slug(folder.name)
        screen = read(path)
        q = screen['question']
        if q!=specificity_design.question(root,parent):
            raise ValueError('Changed objective attribution')
        history = dict(screening=screen)
        program['specificity'].append(history)
        base = q['source']
        related = [base,parent]
        name = slug('foreground-'+parent)
        prefix = root.name+'-sites-'+parent
        title = 'Compare centerline and uniform foreground supervision'
        append(screen['completed'],'Eligibility','Which training sites mattered? · '+base,related,[base],
               [q['prior']['next_experiment'],q['reason'],'Dice changes · '+', '.join(
                    k+' '+points(v) for k,v in q['changes'].items())],prefix+'-eligibility',path)
        path = folder/'proposal.json'
        if not path.is_file():
            continue
        item = history['proposal'] = read(path)
        v = item['hypotheses']
        if not q['eligible'] or digest(v)!=item['response_digest'] or item['screening']!=digest(screen):
            raise ValueError('Unbound control investigation')
        topic = dict(id=name,area=q['area'],title=title,method='site-control',prior=base,related=related,
                     prediction=v['explanation'],control=q['prior']['control'],status='Investigating',
                     decision=v['question'],next='Screen both explanations with Valency.',effects=[],proposals=[])
        if name in topics:
            raise ValueError('Duplicate control thread')
        topics[name] = topic
        by_area[q['area']]['threads'].append(topic)
        tags = [name,*related]
        for t in related:
            topics[t]['related'].append(name)
        append(item['completed'],'Investigator',title,tags,[base],
               [v[k] for k in ('question','explanation','alternative','risk')]+v['queries'],prefix+'-plan',path)
        path = folder/'review.json'
        if not path.is_file():
            continue
        _,review = specificity_design.authority(root,parent)
        history['review'] = review
        v = review['review']
        topic.update(control=v['control'],prediction=v['prediction'],decision=v['reason'],
                     status='Deferred' if v['action']=='defer' else 'Approved',next=v['reject_if'])
        append(review['completed'],'Valency review',title+' · '+v['action'],tags,[base],
               [v[k] for k in ('finding','limitation','reason','prediction','control','reject_if')]+[
                   f"{len(v['screening'])} works screened. Included IDs · "+(', '.join(v['sources']) or 'none')+'.'],
               prefix+'-review',path)
        path = folder/'job.json'
        if not path.is_file():
            continue
        job = history['job'] = read(path)
        folder2 = PUBLIC/name
        reg = read(folder2/'registration.json')
        d = specificity_design.design(root,parent)
        if (name!=job['name'] or digest(reg)!=job['registration'] or reg['design']!=d
                or read(folder2/'design.json')!=d or reg['protocol']!=source(folder2/'protocol.md')
                or reg['parent']!=q['registration'] or reg['controls']!=['overlap-'+k for k in d['required']]):
            raise ValueError('Unbound implementation control')
        topic.update(status='Registered',trial=name,registration=dict(design=d,identity=digest(reg)),
                     next='Check mean longest omission separately from the five-region Dice decision.')
        append(job['created'],'Controlled comparison',title,tags,[name],
               [v['control'],f"Reserve {d['limits']['max_fits']} new fits. Use the same trained objective revision "
                f"({d['revision']}) on distinct, uniformly sampled painted sites. Cache one index set per drawing.",
                'Report centerline minus foreground longest omission in nm. Require a negative equal-region mean '
                'on the overlap grid. Report all leave-one-region-out means and the secondary original grid.'],
               prefix+'-registered',path)
        if (folder/'measurement.json').is_file():
            old = name
            job,d = site_measure.actual(root,parent)
            history['measurement'] = job
            name = job['name']
            folder2 = PUBLIC/name
            reg = read(folder2/'registration.json')
            proof = read(folder2/'provenance.json')
            if (name in topics or digest(reg)!=job['registration'] or reg['design']!=d
                    or read(folder2/'design.json')!=d or source(folder2/'protocol.md')!=reg['protocol']
                    or reg['original']!=job['prior']['registration'] or reg['imported_cost']!=proof['cost']
                    or (PUBLIC/old/'results.json').exists()):
                raise ValueError('Changed measurement revision or duplicate publication')
            reason = 'All fields were sealed. Aggregation lacked paired diagnostics for the original grid.'
            topic.update(status='Superseded',decision=reason,next='Reuse the exact sealed predictions in '+name+'.')
            tags = [name,old,base,parent]
            for t in tags[1:]:
                topics[t]['related'].append(name)
            append(proof['stopped'],'Stopped',title,tags,[old],
                   [reason,'Missing contrast · '+proof['missing']+'. No grade or ranking from this attempt.'],
                   prefix+'-stopped',folder2/'provenance.json')
            title += ' · both grids'
            topic = dict(topic,id=name,title=title,trial=name,prior=old,related=tags[1:],status='Registered',
                         registration=dict(design=d,identity=digest(reg)),effects=[],decision=v['reason'],
                         next='Verify exact agreement with the original pixel counts and omission lengths.')
            topics[old]['superseded_by'] = name
            topics[name] = topic
            by_area[q['area']]['threads'].append(topic)
            append(job['created'],'Measurement revision',title,tags,[name],
                   [f"Retain {len(proof['receipts'])} committed jobs from {old}. No additional fits.",
                    'Compare each grid with its own controls and keep overlap primary.'],
                   prefix+'-revised',folder/'measurement.json')
        outcome = checked_result(name,digest(reg))
        if not outcome:
            continue
        topic['outcome'] = outcome
        r = outcome['results']
        fixed(topic,r)
        omissions = {k:specificity_trial.omissions(r['fields'],k) for k in d['grids']}
        m = omissions['overlap']
        if r['omissions']!=omissions or (m['region_mean']<0)!=r['centerline_specific']:
            raise ValueError('Omission direction or denominator changed')
        topic['omissions'] = m
        mechanism = 'shorter' if r['centerline_specific'] else 'equal or longer'
        topic['decision'] += (f" Centerline omissions were {mechanism} against matched foreground supervision "
                              f"({m['region_mean']:+.2f} nm, equal regions).")
        topic['next'] = 'Review regional exceptions and grid dependence with the investigator.'
        append(outcome['completed'],'Measured result',title,tags,[name],
               [topic['decision'],'Foreground Dice changes · '+', '.join(
                    k+' '+points(r['comparisons'][k]['estimate']['delta']['dice']) for k in reg['controls']),
                f"Centerline minus foreground longest omission · equal fields {m['field_mean']:+.2f} nm, "
                f"equal regions {m['region_mean']:+.2f} nm, original grid {omissions['original']['region_mean']:+.2f} nm.",
                'Individual fields · '+', '.join(f'{f} {z:+.2f} nm' for f,z in m['fields'].items()),
                'Leave each region out · '+', '.join(f'without {g} {z:+.2f} nm' for g,z in m['without'].items())],
               prefix+'-outcome',folder2/'results.json')
        path = folder/'report.json'
        if path.is_file():
            report = history['report'] = read(path)
            v = report['review']
            if (report['response_digest']!=digest(v) or report['registration']!=digest(reg)
                    or report['outcome']!=digest(r) or report['packet']!=digest(specificity_cycle.evidence(reg,r))):
                raise ValueError('Changed control assessment')
            topic['next'] = v['action'].capitalize()+' · '+v['next_experiment']
            append(report['completed'],'Investigator',title+' · '+v['action'],tags,[name],
                   [v[k] for k in ('finding','mechanism','risk','limitation','next_experiment','control','reject_if')],
                   prefix+'-interpretation',path)


def ranked(topics,archive):
    for t in topics.values():
        d = t.get('registration',{}).get('design',{})
        if d.get('operator')!='site-control' or 'outcome' not in t:
            continue
        v = t['outcome']['results']
        a,ref = v['candidate'],v['reference']
        if (a!='overlap-foreground' or ref!='overlap-archive' or v['control']!='overlap-centerline'
                or d['parent']!='W+E' or d['study']!=archive['run'] or d['search']!='all'
                or set(v['fields'])!=set(MARKED)):
            raise ValueError('Unexpected comparison scope')
        prior = topics[d['source_trial']]['outcome']['results']
        for f,r in v['fields'].items():
            for arm in d['required']:
                k = 'overlap-'+arm
                old = prior['candidate'] if arm=='centerline' else k
                if (r['metrics'][k]!=prior['fields'][f]['metrics'][old]
                        or r['thresholds'][k]!=prior['fields'][f]['thresholds'][old]):
                    raise ValueError('Changed reference arm')
            if (r['metrics'][a]['whole']['painted']!=r['metrics'][ref]['whole']['painted']
                    or any(r['metrics'][ref]['whole'][m]!=archive['fields'][f]['changed'][m]
                           for m in ('painted','intersection','predicted'))):
                raise ValueError('Changed archive or drawing')
        gains = {}
        for arm in d['required']:
            b = 'overlap-'+arm
            e = paired(v['fields'],a,b)
            if e!=v['comparisons'][b]['estimate']:
                raise ValueError('Wrong control effect')
            gains[b] = e['delta']['dice']
        effect = v['comparisons'][ref]
        est = effect['estimate']
        if (est['parent']!=archive['estimate']['candidate'] or (min(gains.values())>0)!=v['prediction_met']
                or (gains[ref]>0)!=v['mask_gain']):
            raise ValueError('Unsupported foreground transfer')
        yield dict(trial=t['id'],title=t['title'],arm=a,completed=t['outcome']['completed'],
                   controls=gains,supported=v['prediction_met'],primary=True,reference=est['parent'],
                   diagnostics=effect['metrics'],**{k:z for k,z in est.items() if k!='parent'})
