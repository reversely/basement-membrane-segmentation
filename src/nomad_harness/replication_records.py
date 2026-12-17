"""Verified progression from a signed request to a fixed, complete block of draws."""
from .replication_design import KIND, authority, design, screen, summarize
from .trial_control import PUBLIC, digest, read, source
from .trial_records import points


def attach(root, program, topics, by_area, append):
    if program['plan']['policy'].get('kind') != KIND:
        return False
    from .cycle_records import checked_result
    name, folder = root.name, root/'review'
    if not (folder/'screening.json').exists():
        return True
    screening = read(folder/'screening.json')
    q = screening['question']
    if q != screen(root) or name in topics:
        raise ValueError('Unbound or duplicate replication screening')
    parent, implementation = q['parent'],q['implementation']
    original = topics[parent]
    related = [parent,implementation]
    for t in related:
        topics[t]['related'].append(name)
    topic = dict(id=name, title='Does centerline support shorten omissions across training draws?',
                 area=original['area'],method=original['method'],related=related,prior=parent,
                 prediction=q['request']['next_experiment'],control=q['request']['control'],
                 next=q['request']['reject_if'],decision='Check the paired site contrast before any new fit.',
                 status='Review' if q['eligible'] else 'Closed',effects=[],proposals=[])
    topics[name] = topic
    by_area[topic['area']]['threads'].append(topic)
    program['replication'] = dict(screening=screening)
    tags = [name,*related]
    initial = q['findings']['overlap']
    append(screening['completed'],'Evidence review',topic['title'],tags,[parent],[
        f"The first matched draw changed the equal-region longest missed run by {initial['omissions']['region_mean']:+.2f} nm "
        f"and Dice by {points(initial['scores']['delta']['dice'])} against equal-count painted support.",
        q['request']['next_experiment'],q['request']['reject_if']],name+'-screening',folder/'screening.json')
    if not (folder/'review.json').is_file():
        return True
    _,review = authority(root)
    proposal = read(folder/'proposal.json')
    v = review['review']
    program['replication']['review'] = review
    topic.update(decision=v['reason'],prediction=v['prediction'],control=v['control'],
                 status='Deferred' if v['action']=='defer' else 'Approved',next=v['reject_if'])
    append(proposal['completed'],'Investigator','Frame the paired training test',tags,[parent],
           [proposal['hypotheses'][k] for k in ('question','mechanism','alternative')],
           name+'-proposal',folder/'proposal.json')
    append(review['completed'],'Valency review','Screen the evidence for replication',tags,[parent],
           [v[k] for k in ('finding','limitation','reason','control','prediction','reject_if')],
           name+'-review',folder/'review.json')
    if not (root/'registrations.json').exists():
        return True
    reg = read(root/'registrations.json')
    if (reg['screening'] != digest(screening) or reg['review'] != digest(review) or v['action'] != 'compare'
            or reg['schedule'] != q['schedule'] or reg['fits'] != q['fits']
            or len(reg['jobs']) != len(q['schedule'])):
        raise ValueError('Unbound draw block')
    append(reg['completed'],'Registration','Reserve all matched training draws',[*tags,*reg['jobs']],list(reg['jobs']),
           [f"{q['fits']} fits across {len(q['schedule'])} paired draws. All comparisons use the same nine fields.",
            'Each fold has an ordinary reference, a zero-weight reproduction and two equal-count supervision arms. '
            'Every draw must finish before the effect across draws is assessed.'],name+'-registration',root/'registrations.json')
    done = 0
    for index in range(1,len(reg['schedule'])+1):
        d = design(root,index)
        trial = d['proposal']
        registration = read(PUBLIC/trial/'registration.json')
        if (reg['jobs'][trial] != digest(registration) or registration['design'] != d or trial in topics
                or registration['protocol'] != source(PUBLIC/trial/'protocol.md')):
            raise ValueError('Mismatched registered draw')
        title = 'Centerline versus painted support · Draw '+str(index)
        topic['related'].append(trial)
        item = dict(id=trial,title=title,area=topic['area'],method=topic['method'],related=[name,parent],
                    prior=name,trial=trial,status='Registered',effects=[],proposals=[],prediction=v['prediction'],
                    control=v['control'],registration=dict(design=d,identity=digest(registration)),
                    decision='Hold out each of the five regions. Match the sampling and initialization within each fold.',
                    next='Interpret only after all registered draws finish.')
        topics[trial] = item
        by_area[topic['area']]['threads'].append(item)
        outcome = checked_result(trial,reg['jobs'][trial])
        if not outcome:
            continue
        r = outcome['results']
        if r['draw'] != d['draw']:
            raise ValueError('Unexpected paired seeds')
        done += 1
        for field_key,grid in [('original_grid','Original'),('comparisons','Overlap')]:
            for other,stats in sorted(r[field_key].items(),key=lambda kv:kv[0]==r['control']):
                item['effects'].append(dict(name='Centerline vs '+other,scope=f'Draw {index} · '+grid,
                    run=trial,trial=trial,evidence='results.json',diagnostic=stats['metrics'],**stats['estimate']))
        delta = r['comparisons'][r['control']]['estimate']
        omission = r['omissions']['overlap']
        text = (f"Centerline minus equal-count painted support changed the mean longest omission by "
                f"{omission['region_mean']:+.2f} nm. Dice changed {points(delta['delta']['dice'])} "
                f"({delta['relative']:+.2%} relative), precision {points(delta['delta']['precision'])} "
                f"and recall {points(delta['delta']['recall'])}.")
        item.update(status='Measured',outcome=outcome,decision=text)
        append(outcome['completed'],'Measured result',title,[trial,*tags],[trial],[text,
               f"With equal field weights the omission change was {omission['field_mean']:+.2f} nm. "
               f"T40 changed {omission['regions']['T40']:+.2f} nm."],trial+'-result',PUBLIC/trial/'results.json')
    count = len(reg['schedule'])
    topic.update(status='Measured' if done==count else 'Registered',
                 decision=f'{done} of {count} matched training draws measured. The original draw is excluded.')
    if not (root/'summary.json').exists():
        return True
    summary = read(root/'summary.json')
    if (done != count or summary['registration'] != digest(reg)
            or digest(summary['results']) != summary['result_digest'] or summary['results'] != summarize(root)):
        raise ValueError('Unverified draw aggregate')
    estimates = summary['results']['estimates']
    primary = estimates['overlap']
    omitted, dice = primary['omission'],primary['dice']
    text = (f"Across {count} new draws, the equal-region change in longest omission was {omitted['mean']:+.2f} nm "
            f"(95% interval {omitted['low']:+.2f} to {omitted['high']:+.2f}). Dice changed "
            f"{points(dice['mean'])} ({primary['relative_dice']:+.2%} relative).")
    topic.update(status={'supported':'Supported','reject':'Discard','inconclusive':'Mixed'}[omitted['conclusion']],
        decision=text,observations=dict(run=name,evidence='summary.json',
            columns=['Draw','Omission (nm)','Original (nm)','Dice','T40 (nm)'],
            rows=[[str(i+1),f'{z:+.2f}',f"{estimates['original']['omission']['draws'][i]:+.2f}",
                   points(dice['draws'][i]),f"{primary['regions']['T40']['omission_nm'][i]:+.2f}"]
                  for i,z in enumerate(omitted['draws'])],
            note='Centerline minus equal-count foreground. Intervals describe training variation on the same images.'))
    append(summary['completed'],'Replication',topic['title'],tags,list(reg['jobs']),[text,
           'Omission conclusion · '+omitted['conclusion']+'. Dice conclusion · '+dice['conclusion']+'.'],
           name+'-result',root/'summary.json')
    if (root/'report.json').exists():
        item = read(root/'report.json')
        if item['summary'] != digest(summary['results']) or item['response_digest'] != digest(item['review']):
            raise ValueError('Changed replication interpretation')
        topic['next'] = item['review']['next_experiment']
        append(item['completed'],'Investigator','Interpret the independent training draws',tags,list(reg['jobs']),
               [z for k,z in item['review'].items() if k!='action'],name+'-decision',root/'report.json')
    return True
