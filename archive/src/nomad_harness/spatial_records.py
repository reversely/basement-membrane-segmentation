"""Keep held-out common evaluations and their investigator turns outside the source development reviews."""
from . import spatial_cycle, spatial_design
from .fixed_board import paired
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result, fixed
    program['spatial'] = []
    for file in sorted((root/'spatial').glob('*/screening.json')):
        folder = file.parent
        record = read(file)
        s = record['screening']
        if s!=spatial_design.screen(root,folder.name):
            raise ValueError('Changed transfer evidence')
        history = dict(screening=record)
        program['spatial'].append(history)
        prefix = root.name+'-spatial-'+folder.name
        draws = list(s['draws'])
        notes = [('Admit the matched five-region comparison.' if s['eligible'] else
                  'No five-region training. At least one required paired contrast was nonpositive.')]
        for name,data in s['draws'].items():
            notes.append(name+' · '+', '.join(k+' '+points(v) for k,v in data['deltas'].items()))
        append(record['completed'],'Eligibility','Common comparison · '+s['operator'],draws,draws,
               notes,prefix+'-screen',file)
        job = folder/'job.json'
        if not job.exists():
            continue
        v = history['job'] = read(job)
        name = slug(v['name'])
        reg = read(PUBLIC/name/'registration.json')
        d = reg['design']
        if (digest(reg)!=v['registration'] or d!=spatial_design.design(root,s) or name in topics
                or d['proposal']!=name or reg['protocol']!=source(PUBLIC/name/'protocol.md')):
            raise ValueError('Unbound common test')
        related = [*draws,d['source_trial']]
        tags = [name,*related]
        for k in related:
            topics[k]['related'].append(name)
        title = 'Five regions · '+topics[draws[0]]['title'].split(' · ')[0]
        topic = dict(id=name,trial=name,area=s['area'],title=title,prior=d['source_trial'],method=s['operator'],
                     related=related,prediction=topics[draws[0]]['prediction'],control=topics[draws[0]]['control'],
                     status='Registered',decision='Repeat the development method in all five groups.',
                     next='Require a positive overlap-grid Dice gain against '+', '.join(d['controls'])+'.',
                     effects=[],proposals=[],registration=dict(design=d,identity=v['registration']))
        topics[name] = topic
        by_area[s['area']]['threads'].append(topic)
        append(v['created'],'Controlled comparison',title,tags,[name],
               [topic[k] for k in ('prediction','control','next')]+[f"New fits reserved · {s['fits']}."],
               prefix+'-registered',job)
        result = checked_result(name,v['registration'])
        if not result:
            continue
        topic['outcome'] = result
        r = result['results']
        fixed(topic,r)
        gains = {'overlap-'+a:paired(r['fields'],r['candidate'],'overlap-'+a)['delta']['dice'] for a in d['controls']}
        if (gains!=r['gains'] or min(gains.values())>0 and not r['prediction_met']
                or r['prediction_met'] and min(gains.values())<=0):
            raise ValueError('Wrong spatial promotion decision')
        topic['next'] = 'Interpret grid dependence and the registered mechanism separately.'
        append(result['completed'],'Measured result',title,tags,[name],
               [topic['decision'],'Overlap Dice · '+', '.join(k+' '+points(x) for k,x in gains.items()),
                'Original grid · '+', '.join(k+' '+points(x) for k,x in r['original_grid']['gains'].items()),
                'Mechanism · '+', '.join(k+(' passed' if x else ' failed') for k,x in r['mechanism']['tests'].items())],
               prefix+'-result',PUBLIC/name/'results.json')
        path = folder/'report.json'
        if path.exists():
            report = history['report'] = read(path)
            h = report['review']
            if (report['outcome']!=result['result_digest'] or report['registration']!=digest(reg)
                    or report['response_digest']!=digest(h) or report['packet']!=digest(spatial_cycle.evidence(d,r))):
                raise ValueError('Changed common interpretation')
            topic['next'] = h['action'].capitalize()+' · '+h['next_experiment']
            append(report['completed'],'Investigator',title+' · '+h['action'],tags,[name],
                   [h[k] for k in ('finding','mechanism','counterexample','limitations','next_experiment',
                                   'control','reject_if')],prefix+'-interpretation',path)


def ranked(topics,archive):
    for topic in topics.values():
        if 'outcome' not in topic or topic.get('registration',{}).get('design',{}).get('operator')!='refinement-transfer':
            continue
        d = topic['registration']['design']
        v = topic['outcome']['results']
        arm = 'overlap-'+d['primary']
        e = v['comparisons']['overlap-archive']
        if (d['search']!='all' or d['study']!=archive['run'] or v['candidate']!=arm
                or v['reference']!='overlap-archive' or e['estimate']['parent']!=archive['estimate']['candidate']):
            raise ValueError('Mismatched common spatial benchmark')
        for f,row in archive['fields'].items():
            counts = v['fields'][f]['metrics']['overlap-archive']['whole']
            if any(counts[k]!=row['changed'][k] for k in ('painted','intersection','predicted')):
                raise ValueError('Changed fixed drawing or archived mask')
        for k in v['gains']:
            if paired(v['fields'],arm,k)!=v['comparisons'][k]['estimate']:
                raise ValueError('Score not supported by native pixel counts')
        yield dict(trial=topic['id'],title=topic['title'],arm=arm,completed=topic['outcome']['completed'],
                   controls=v['gains'],supported=v['prediction_met'],primary=True,reference=e['estimate']['parent'],
                   diagnostics=e['metrics'],**{k:x for k,x in e['estimate'].items() if k!='parent'})
