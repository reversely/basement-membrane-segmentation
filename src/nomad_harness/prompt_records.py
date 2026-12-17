"""Keep native prompt mechanisms, stage scores and fixed promotion separate on the same fields."""
from . import prompt_cycle, prompt_design
from .data import MARKED
from .fixed_board import paired
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result, fixed
    program['prompt_transfers'] = []
    for job in sorted((root/'references').glob('*/transfer.json')):
        folder = job.parent
        order = read(job)
        name = slug(order['name'])
        trial = PUBLIC/name
        reg = read(trial/'registration.json')
        d = reg['design']
        if (name!=d['proposal'] or d!=prompt_design.design(root) or d!=read(trial/'design.json')
                or order['registration']!=digest(reg) or order['review']!=d['review']
                or reg['protocol']!=source(trial/'protocol.md')):
            raise ValueError('Changed native prompt registration')
        history = dict(job=order)
        program['prompt_transfers'].append(history)
        investigator = read(folder/'review.json')['review']
        related = [folder.name,'cofi-coarse','cofi-prompts','cofi-decoder',d['source_trial']]
        tags = [name,*related]
        topic = dict(id=name,trial=name,area=d['area'],title='Can protecting rejected foreground shorten missed stretches?',
                     prior=d['source_trial'],method='DeepLabV3 and original SAM ViT-H',related=related,
                     prediction=investigator['prediction'],control=investigator['control'],status='Registered',
                     decision='Three training images for each of five excluded regions. Six paired masks per field.',
                     next=investigator['reject_if'],effects=[],proposals=[],
                     registration=dict(design=d,identity=digest(reg)))
        if name in topics:
            raise ValueError('Duplicate prompt comparison')
        for k in related:
            topics[k]['related'].append(name)
        topics[name] = topic
        by_area[d['area']]['threads'].append(topic)
        pairs = [f"{g} · fit on {', '.join(f['train'])}, test on {', '.join(f['test'])}."
                 for g,f in d['folds'].items()]
        append(order['created'],'Controlled fit','CoFi · register three prompt policies and six masks',tags,[name],
               [investigator['prediction'],investigator['control'],*pairs,investigator['harm'],
                investigator['reject_if'],'A single support draw cannot establish stability across training sets.'],
               root.name+'-transfer-'+name,job)
        result = checked_result(name,digest(reg))
        if not result:
            continue
        topic['outcome'] = result
        r = result['results']
        fixed(topic,r)
        fields = r['fields']
        primary,control = d['primary'],d['control']
        contrasts = r['comparisons']
        gap = contrasts[control]['omissions_nm']
        holds = gap<0 and all(contrasts[k]['estimate']['delta']['dice']>=0 for k in d['safeguards'])
        if r['mechanism']!=holds:
            raise ValueError('Wrong missed-length interpretation')
        rows = []
        for k in d['arms']:
            score = paired(fields,k,r['reference'])
            if score!=r['stage_scores'][k]:
                raise ValueError('Native stage score does not reproduce')
            def pct(value):
                return f'{value:.2%}' if value is not None else 'Unavailable'
            rows.append([k,*[pct(score['candidate'][v]) for v in ('dice','precision','recall')],
                         points(score['delta']['dice']),f"{score['relative']:+.2%}",score['wins']])
        topic['observations'] = dict(run=d['study'],source='experiments/'+name+'/results.json',
                columns=['Mask','Dice','Precision','Recall','vs archive','Relative','Regions improved'],rows=rows,
                note='Each stage is compared to archived overlap on all nine fields. Three decoder variants '
                     'share the same trained model and image embedding within a field.')
        note = (f"Average longest missed stretch changed by {gap:+.1f} nm against the published prompts. "
                +('The omission and Dice conditions both passed.' if holds else
                  'The registered protection hypothesis failed.'))
        topic['decision'] += ' '+note
        for k in related[1:4]:
            topics[k]['status'] = 'Measured'
            topics[k]['next'] = note
        topics['cofi-coarse']['decision'] = f"The raw coarse mask reached {rows[0][1]} Dice."
        topics['cofi-prompts']['decision'] = note
        topics['cofi-decoder']['decision'] = (f"Unpruned points reached {rows[3][1]} Dice, "
            f"source points {rows[4][1]} and protected points {rows[5][1]}.")
        field_notes = []
        for f,v in fields.items():
            stages = v['stages']
            signed = stages['signed'][control]
            field_notes.append(f"{f} · {stages['absent']} of {stages['sites']} centerline sites were missing "
                f"before pruning. Area removed {stages['lost_area']}, extent removed {stages['lost_extent']}. "
                f"{signed['negative_rejected_marked']} rejected negatives hit the drawing. The longest miss "
                f"changed by {v['extra'][primary]-v['extra'][control]:+.1f} nm after protection.")
        append(result['completed'],'Measured result','CoFi · separate the coarse, filtering and decoder effects',
               tags,[name],[topic['decision'],topics['cofi-coarse']['decision'],topics['cofi-decoder']['decision'],
                           *field_notes],root.name+'-measured-'+name,trial/'results.json')
        path = folder/'interpretation.json'
        if not path.exists():
            continue
        interpretation = history['interpretation'] = read(path)
        v = interpretation['hypotheses']
        packet = dict(prior=investigator,measured=prompt_cycle.evidence(reg,r))
        if (interpretation['packet']!=digest(packet) or interpretation['response_digest']!=digest(v)
                or interpretation['outcome']!=digest(r) or interpretation['registration']!=digest(reg)):
            raise ValueError('Changed prompt interpretation')
        topic['next'] = v['question']
        append(interpretation['completed'],'Investigator','CoFi · examine '+v['stage'],tags,[name],
               [v[k] for k in ('finding','mechanism','counterexample','risk','question')]+v['queries'],
               root.name+'-interpreted-'+name,path)
        path = folder/'followup'/'review.json'
        if path.exists():
            report = history['report'] = read(path)
            v = report['review']
            records = [read(path.parent/(slug(q['id'])+'.json')) for q in read(path.parent/'queries.json')]
            included = {k['id'] for k in v['screening'] if k['status']=='included'}
            if (report['interpretation']!=digest(interpretation) or report['response_digest']!=digest(v)
                    or [digest(x) for x in records]!=report['searches'] or set(v['sources'])-included
                    or any(x['server']!='valency' or x['plan']!=digest(interpretation) for x in records)
                    or {p['id'] for x in records for p in x['papers']}!={p['id'] for p in v['screening']}):
                raise ValueError('Invalid post-transfer screening')
            topic['next'] = v['action'].capitalize()+' · '+v['change']
            append(report['completed'],'Literature review','CoFi · '+v['action']+' the next intervention',tags,[name],
                   [v[k] for k in ('finding','limitation','change','control','prediction','reject_if','prerequisites')],
                   root.name+'-followup-'+name,path)


def ranked(topics,archive):
    for t in topics.values():
        if 'outcome' not in t or 'registration' not in t:
            continue
        d = t['registration']['design']
        if d['operator']!='prompt-transfer':
            continue
        r = t['outcome']['results']
        arm,ref = r['candidate'],r['reference']
        if (d['search']!='all' or d['study']!=archive['run'] or arm!=d['primary']
                or ref!='overlap-archive' or set(r['fields'])!=set(MARKED)):
            raise ValueError('Different native benchmark scope')
        for field,row in r['fields'].items():
            expected = archive['fields'][field]['changed']
            current = row['metrics'][ref]['whole']
            if (any(current[k]!=expected[k] for k in ('painted','predicted','intersection')) or
                    any(v['whole']['painted']!=current['painted'] for v in row['metrics'].values())):
                raise ValueError('Altered reference counts')
        gains = {}
        for other in (ref,d['motivation']['arm'],d['raw_parent'],*d['safeguards']):
            check = paired(r['fields'],arm,other)
            if check!=r['comparisons'][other]['estimate']:
                raise ValueError('Wrong native comparison')
            gains[other] = check['delta']['dice']
        effect = r['comparisons'][ref]
        estimate = effect['estimate']
        if (r['prediction_met']!=(min(gains.values())>0) or estimate['parent']!=archive['estimate']['candidate']
                or r['mask_gain']!=(gains[ref]>0)):
            raise ValueError('Unsupported native promotion')
        yield dict(trial=t['id'],title=t['title'],arm=arm,completed=t['outcome']['completed'],
                   controls=gains,supported=r['prediction_met'],primary=True,reference=estimate['parent'],
                   diagnostics=effect['metrics'],**{k:v for k,v in estimate.items() if k!='parent'})
