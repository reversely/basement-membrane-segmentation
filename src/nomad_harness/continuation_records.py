"""Expose the complete investigator path from a recurring loss to a screened, measured follow-up."""
from . import continuation_design
from .trial_control import PUBLIC, digest, read, slug, source
from .trial_records import points


def attach(root,program,topics,by_area,append):
    from .cycle_records import checked_result
    program['continuations'] = []
    for file in sorted((root/'continuations').glob('*/screening.json')):
        folder = file.parent
        parent = slug(folder.name)
        s = read(file)
        if s!=continuation_design.screen(root,parent):
            raise ValueError('Changed eligibility for investigator continuation')
        entry = dict(screening=s,searches=[])
        program['continuations'].append(entry)
        original = topics[parent]
        if not s['eligible']:
            continue
        path = folder/'proposal.json'
        if not path.exists():
            continue
        _,identity = continuation_design.rules(root)
        a = entry['proposal'] = read(path)
        prior = a['hypotheses']
        if a['screening']!=s or a['policy']!=identity or digest(prior)!=a['response_digest']:
            raise ValueError('Unbound investigator question')
        name = 'match-'+parent
        rate = prior['match']
        title = ('Match training '+rate+' · '+s['candidate'] if rate!='close' else
                 'Review the remaining loss · '+s['candidate'])
        t = dict(id=name,area=s['area'],title=title,method='Rate matching',status='Review',related=[parent],
                 prior=parent,prediction=prior['discriminator'],control=prior['alternative'],
                 decision=prior['rationale'],next='Screen the Valency results.',effects=[],proposals=[])
        by_area[s['area']]['threads'].append(t)
        topics[name] = t
        original['related'].append(name)
        observed = s['recurring'][prior['evidence']]
        units = 'omission_nm' in prior['evidence']
        changes = [g+' '+(f'{v:+.1f} nm' if units else points(v)) for g,v in observed.items()]
        append(a['completed'],'Follow-up question',title,[parent,name],[parent],
               [prior['evidence']+' · '+', '.join(changes),prior['rationale'],prior['alternative'],
                prior['discriminator'],*prior['queries']],'question-'+parent,path)
        path = folder/'review.json'
        if not path.is_file():
            continue
        review = entry['review'] = read(path)
        v = review['findings']
        queries = read(folder/'queries.json')
        readings = [read(folder/(slug(q['id'])+'.json')) for q in queries]
        ids = {p['id'] for r in readings for p in r['papers']}
        selected = {r['id'] for r in v['screening'] if r['status']=='included'}
        if (review['policy']!=identity or review['proposal']!=digest(a) or review['screening']!=s
                or review['response_digest']!=digest(v) or [digest(r) for r in readings]!=review['searches']
                or any(r['plan']!=digest(a) or r['server']!='valency' or r['query']!=q for q,r in zip(queries,readings))
                or [q['arguments']['query'] for q in queries]!=prior['queries'] or len(ids)!=len(v['screening'])
                or ids!={r['id'] for r in v['screening']} or set(v['sources']+v['method']['sources'])-selected):
            raise ValueError('Changed screening for '+parent)
        entry['searches'] = readings
        method = v['method']
        locked = (f"Match the {rate} of the fresh logistic refit on each fold's training fields. "
                  f"Compare {s['candidate']} with its original {s['control']} control and the refit. "
                  'Use the nearest attainable training rate, then higher training Dice and the higher '
                  'cutoff. Reuse the original maps and single draw. No new permutations or fits.')
        t.update(prediction=v['prediction'],control=locked if v['action']=='measure' else v['control'],
                 decision=v['finding'],next=v['reject_if'],screening=path.relative_to(PUBLIC.parent).as_posix(),
                 status='Authorized' if v['action']=='measure' else 'Closed')
        append(review['completed'],'Valency review','Research · '+title,[parent,name],[parent],
               [v['finding'],v['limits'],v['prediction'],'Investigator suggestion · '+v['control'],
                *(['Registered comparison · '+locked] if v['action']=='measure' else []),v['reject_if'],
                method['action'].capitalize()+' · '+method['change'],method['control'],method['prediction'],
                method['reject_if'],method['labels'],method['cost']],'screen-'+parent,path)
        public = PUBLIC/name
        if not (public/'registration.json').exists():
            continue
        p = read(public/'registration.json')
        if (p['design']!=continuation_design.design(root,review) or p['design']!=read(public/'design.json')
                or p['protocol']!=source(public/'protocol.md') or p['outcome']!=s['outcome']):
            raise ValueError('Invalid matched-rate registration')
        t.update(trial=name,registration=dict(design=p['design'],identity=digest(p)),status='Registered')
        result = checked_result(name,digest(p))
        if not result:
            continue
        r = result['results']
        t['outcome'] = result
        for k,contrast in sorted(r['comparisons'].items(),key=lambda pair:(pair[0]==r['control'],pair[0])):
            t['effects'].append(dict(name=r['candidate']+' vs '+k,trial=name,run=name,evidence='results.json',
                    scope='Training '+r['objective']+' matched · Five regions',diagnostic=contrast['metrics'],
                    **contrast['estimate']))
        e = t['effects'][-1]
        t['status'] = 'Supported' if r['prediction_met'] else 'Mixed' if r['mask_gain'] else 'Discard'
        t['decision'] = (f"Validation Dice {e['candidate']['dice']:.2%}, {points(e['delta']['dice'])} "
            f"against the matched control ({e['relative']:+.2%} relative). "
            f"Held-out {rate} changed by {points(e['delta'][rate])}. This is a threshold diagnostic.")
        append(result['completed'],'Measured result','Result · '+title,[parent,name],[name],
               [t['decision'],'Regional Dice against the matched control · '+', '.join(
                g+' '+points(x['delta']['dice']) for g,x in e['regions'].items())],
               'matched-result-'+parent,public/'results.json')
        if (folder/'report.json').exists():
            report = entry['report'] = read(folder/'report.json')
            response = report['review']
            if (report['outcome']!=digest(r) or report['prior']!=digest(review)
                    or report['registration']!=digest(p) or report['response_digest']!=digest(response)):
                raise ValueError('Changed follow-up interpretation')
            t['next'] = response['method'].capitalize()+' · '+response['next_experiment']
            append(report['completed'],'Investigator','Interpret · '+title,[parent,name],[name],
                   [response[k] for k in ('finding','counterexample','interpretation','next_experiment','control','reject_if')],
                   'matched-report-'+parent,folder/'report.json')
