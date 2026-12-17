"""Build public hypothesis threads and a chronological record from durable research transitions."""
from datetime import datetime, timezone
from graphlib import TopologicalSorter

from .cycle import ALLOCATIONS
from .data import ROOT
from .trial_control import PUBLIC, digest, read, slug
from .trial_records import points, training


PROGRAMS = PUBLIC.parent/'cycles'


def checked_result(name,identity):
    path = PUBLIC/slug(name)/'results.json'
    if not path.is_file():
        return None
    row = read(path)
    if row['registration']!=identity or digest(row['results'])!=row['result_digest']:
        raise ValueError('Unbound research release '+name)
    return row


def fixed(topic,result):
    candidate = result['candidate']
    order = sorted(result['comparisons'],key=lambda k:(k==result['reference'],k))
    for key in order:
        stats = result['comparisons'][key]
        topic['effects'].append(dict(name=candidate+' vs '+key,scope='Fixed · Five regions',run=topic['id'],
                  evidence='results.json',trial=topic['id'],diagnostic=stats['metrics'],**stats['estimate']))
    main = topic['effects'][-1]
    topic['status'] = 'Supported' if result['prediction_met'] else 'Mixed' if result['mask_gain'] else 'Discard'
    topic['decision'] = (f"{main['candidate']['dice']:.2%} Dice across all five studied regions. "
        f"{points(main['delta']['dice'])} against archived overlap ({main['relative']:+.2%} relative). "
        f"Precision {points(main['delta']['precision'])}, recall {points(main['delta']['recall'])}. "
        f"Dice increased in {main['wins']} of five regions.")


def matrices(root,program,topics,by_area,append):
    from .matrix_policy import verify, verify_release
    program['matrices'] = []
    for folder in sorted((root/'matrices').glob('*')):
        name = slug(folder.name)
        if not (PUBLIC/name/'authority.json').is_file():
            continue
        authority = verify(name)
        plan = read(PUBLIC/name/'registration.json')
        d,matrix = plan['design'],plan['matrix']
        review = read(folder/'review.json')
        proposal = read(folder/'proposal.json')
        if digest(proposal)!=review['plan']:
            raise ValueError('Changed interaction literature assignment')
        queries = read(folder/'queries.json')
        readings = [read(folder/(slug(q['id'])+'.json')) for q in queries]
        if any(r['query']!=q or r['plan']!=digest(proposal) for q,r in zip(queries,readings)):
            raise ValueError('Changed interaction literature retrieval')
        papers = {p['id']:p for r in readings for p in r['papers']}
        findings = review['findings']
        if set(papers)!={s['id'] for s in findings['screening']}:
            raise ValueError('Incomplete interaction screening')
        links = [r['trial'] for r in matrix['factors'].values()]
        title = f"Which changes work together? · {matrix['search']} excluded"
        t = dict(id=name,title=title,area=d['area'],method='Full factorial',status='Registered',
                 trial=name,prior='interactions',related=['interactions',*links],prediction=authority['forecast'],
                 control=f"Same original grid and training coordinates. Compare each of {len(matrix['cells'])} "
                         f"cells with the parent, strongest single ({matrix['best_single']}) and every immediate subset.",
                 decision=f"{matrix['fits']} additional fits. "+findings['finding'],
                 next='Require a positive change over the strongest single and every single-factor removal.',
                 registration=dict(design=d,identity=digest(plan)),effects=[],proposals=[])
        for k in t['related']:
            if name not in topics[k]['related']:
                topics[k]['related'].append(name)
        entry = dict(id=name,review=review,searches=readings,authority=authority,matrix=matrix)
        program['matrices'].append(entry)
        h = proposal['hypotheses']
        append(proposal['completed'],'Interaction design','Identify interactions · '+name,
               [name,'interactions',*links],[name],[h['complementarity'],h['interference'],h['alternative']],
               'plan-'+name,folder/'proposal.json')
        append(review['completed'],'Valency review','Screen the interaction evidence · '+name,
               [name,'interactions'],[name],[findings['finding'],findings['limits'],findings['prediction'],
               findings['alternative'],authority['authority'],*authority['limitations']],
               'evidence-'+name,folder/'review.json')
        release = checked_result(name,digest(plan))
        if release:
            r = release['results']
            approved = verify_release(name,r)
            t['outcome'] = release
            for arm,row in sorted(r['effects'].items(),key=lambda pair:(pair[0]==r['candidate'],pair[0])):
                for baseline,stats in [('parent',row['parent']),(r['control'],row['best'])]:
                    if arm!=baseline:
                        t['effects'].append(dict(name=arm+' vs '+baseline,scope=d['search']+' excluded · Original grid',
                                        trial=name,run=name,evidence='results.json',**stats))
            t['status'] = 'Supported' if r['prediction_met'] else 'Mixed' if approved else 'Discard'
            estimate = r['comparisons'][r['control']]['estimate']
            t['decision'] = (f"The full combination changed Dice by {points(estimate['delta']['dice'])} against "
                             f"{r['control']}. {len(approved)} combinations beat the strongest single and every "
                             'immediate subset.')
            append(release['completed'],'Measured result','Result · '+title,[name,'interactions'],[name],
                   [t['decision']],'result-'+name,PUBLIC/name/'results.json')
        if (folder/'report.json').is_file():
            report = read(folder/'report.json')
            if report['outcome']!=release['result_digest']:
                raise ValueError('Unmatched matrix interpretation')
            entry['report'] = report
            t['next'] = report['review']['next_experiment']
            append(report['completed'],'Investigator','Interpret the interactions · '+name,
                   [name,'interactions'],[name],[v for v in report['review'].values() if isinstance(v,str)],
                   'report-'+name,folder/'report.json')
        topics[name] = t
        by_area[d['area']]['threads'].append(t)


def ordered_programs():
    """Attach a trial's original topic before any cycles that use it as evidence."""
    plans = {p.parent.name:read(p) for p in sorted(PROGRAMS.glob('*/plan.json'))}
    dependencies = {}
    for name,plan in plans.items():
        if plan['id']!=name:
            raise ValueError('Mismatched research cycle')
        parents = {plan['policy'].get('predecessor')}
        parents.update(plan['policy'].get('prerequisite_cycles',[]))
        if review:=plan['policy'].get('review_of'):
            parents.add(slug(review))
        for seed in plan['seeds']:
            path = PUBLIC/slug(seed)/'design.json'
            if path.is_file():
                parents.add(read(path).get('cycle'))
        dependencies[name] = sorted((parents & plans.keys())-{name})
    for name in TopologicalSorter(dependencies).static_order():
        yield PROGRAMS/name,plans[name]


def attach(areas,topics):
    by_area = {a['id']:a for a in areas}
    timeline,programs = [],[]
    # A registration has one cycle. Read the immutable panel once per
    # publication, before following the dependency order of its owners.
    registrations = {}
    for file in PUBLIC.glob('*/registration.json'):
        registration = read(file)
        design = registration['design']
        if 'repeat_of' in design or design['operator']=='five-region':
            registrations.setdefault(design.get('cycle'),[]).append((design['proposal'],registration))
    def append(at,kind,label,threads,runs,blocks,identifier,path):
        when = datetime.fromisoformat(at).astimezone(timezone.utc)
        timeline.append(dict(timestamp=at,date=when.strftime('%Y-%m-%d · %H:%M UTC'),
                        title=label,stage=kind,threads=threads,runs=runs,slug=identifier,
                        blocks=blocks,source=path.relative_to(PUBLIC.parent).as_posix()))
    for root,plan in ordered_programs():
        program = dict(id=plan['id'],plan=plan,decisions=[],assignments=[],reports=[],reviews=[])
        programs.append(program)
        # Repeated and fixed trials are new questions attached to the same scientific area.
        records = registrations.get(root.name,[])
        for name,p in sorted(records):
            d = p['design']
            all_regions = d['operator']=='five-region'
            parent = d['source_trial'] if all_regions else d['repeat_of']
            original = topics[parent]
            src = root/('assignments' if all_regions else 'decisions')/(parent+'.json')
            approval = read(src)
            if digest(approval)!=d['assignment' if all_regions else 'decision'] or name in topics:
                raise ValueError('Invalid or duplicate successor '+name)
            assigned = approval['decision']
            title = ('Five regions · ' if all_regions else 'Second draw · ')+original['title']
            explanation = ('Compare both grids in all five folds against the archived overlap score, '
                           'a fresh logistic fit and the matched active control.' if all_regions else
                           'Repeat the same intervention and controls with new training pixels in every fold.')
            t = dict(id=name,title=title,area=d['area'],method=original['method'],status='Registered',
                     trial=name,prior=parent,related=[parent,'interactions'],prediction=assigned['prediction'],
                     control=assigned['matched_control'],decision=explanation,next=assigned['reject_if'],
                     registration=dict(design=d,identity=digest(p)),effects=[],proposals=[])
            if name not in original['related']:
                original['related'].append(name)
            result = checked_result(name,digest(p))
            if result:
                t['outcome'] = result
                if all_regions:
                    fixed(t,result['results'])
                else:
                    training(t,d,result['results'])
                    for e in t['effects']:
                        e['scope'] += ' · Draw 2'
            topics[name] = t
            by_area[d['area']]['threads'].append(t)
        for file in sorted((root/'decisions').glob('*.json')):
            item = read(file)
            name,decision = item['trial'],item['decision']
            topic = topics[name]
            if (item['outcome']!=topic['outcome']['result_digest'] or
                    item['registration']!=topic['registration']['identity'] or
                    digest(decision)!=item['turn']['response_digest']):
                raise ValueError('Unbound investigator decision for '+name)
            topic['investigation'] = item
            topic['next'] = decision['next_experiment']
            program['decisions'].append(item)
            linked = [name]
            if name+'-repeat' in topics:
                linked.append(name+'-repeat')
            append(item['turn']['ended'],'Investigator',decision['action'].capitalize()+' · '+topic['title'],
                   linked,linked,[decision['rationale'],decision['alternative'],decision['next_experiment'],
                   decision['matched_control'],decision['prediction'],decision['reject_if']],
                   root.name+'-decision-'+name,file)
        for file in sorted((root/'assignments').glob('*.json')):
            item = read(file)
            parent = item['screening']['parent']
            if (digest(item['decision'])!=item['turn']['response_digest'] or
                    item['screening']['outcome']!=topics[parent]['outcome']['result_digest']):
                raise ValueError('Unbound five-region assignment')
            program['assignments'].append(item)
            child = 'five-'+parent
            linked = [parent]+([child] if child in topics else [])
            d = item['decision']
            append(item['turn']['ended'],'Five-region assignment','Test all regions · '+topics[parent]['title'],
                   linked,linked,[d['rationale'],d['alternative'],d['next_experiment'],d['matched_control'],
                   d['prediction'],d['reject_if']],root.name+'-assignment-'+parent,file)
        for file in sorted((root/'reports').glob('*.json')):
            item = read(file)
            topic = topics[item['trial']]
            if item['outcome']!=topic['outcome']['result_digest']:
                raise ValueError('Unbound fixed-score report')
            program['reports'].append(item)
            topic['next'] = item['review']['next_experiment']
            append(item['completed'],'Five-region interpretation','Interpret · '+topic['title'],
                   [topic['id'],topic['prior']],[topic['id']],list(item['review'].values()),
                   root.name+'-report-'+topic['id'],file)
        for file in sorted((root/'reviews').glob('*.json')):
            item = read(file)
            topic = topics[item['trial']]
            summary = item['review']
            program['reviews'].append(item)
            append(item['completed'],'Valency review','Research · '+topic['title'],[topic['id']],[topic['id']],
                   [summary[k] for k in ('finding','limitation','method','control','prediction','reject_if')],
                   root.name+'-review-'+topic['id'],file)
        matrices(root,program,topics,by_area,append)
        from . import (continuation_records, implementation_records, prompt_records, reference_records,
                       fusion_records, objective_records, refinement_records, spatial_records, specificity_records,
                       transfer_records)
        transfer_records.attach(root,program,topics,by_area,append)
        continuation_records.attach(root,program,topics,by_area,append)
        reference_records.attach(root,program,topics,by_area,append)
        prompt_records.attach(root,program,topics,by_area,append)
        implementation_records.attach(root,program,topics,by_area,append)
        specificity_records.attach(root,program,topics,by_area,append)
        objective_records.attach(root,program,topics,by_area,append)
        refinement_records.attach(root,program,topics,by_area,append)
        fusion_records.attach(root,program,topics,by_area,append)
        spatial_records.attach(root,program,topics,by_area,append)
        from . import directional_records, frontier_records, replication_records
        from interplane import (capacity_review, evidence_records, paired_records, prerequisite_records,
                                route_review, serial_records, successor)
        owners = (replication_records,directional_records,frontier_records,serial_records,evidence_records,
                  prerequisite_records,paired_records,capacity_review,route_review)
        if any(m.attach(root,program,topics,by_area,append) for m in owners):
            successor.attach(root,program,topics,append)
            continue
        for name in list(plan['seeds'])+[k for k,_ in records]:
            topic = topics[name]
            if 'outcome' not in topic:
                continue
            result = topic['outcome']['results']
            main = result['comparisons'][result.get('reference','parent')]['estimate']
            rows = [topic['decision'], 'Regional Dice changes against the reference were '+
                    ', '.join(k+' '+points(v['delta']['dice']) for k,v in main['regions'].items())+'.']
            cost = topic['outcome']['cost']
            rows.append(f"{cost['elapsed_seconds']/60:.1f} minutes of recorded work across "
                        f"{cost['attempts']} job attempts. All controls completed before publication.")
            append(topic['outcome']['completed'],'Measured result','Result · '+topic['title'],
                   [name]+([topic['prior']] if 'prior' in topic else []),[name],rows,
                   root.name+'-result-'+name,PUBLIC/name/'results.json')
    return programs,sorted(timeline,key=lambda a:(a['timestamp'],a['slug']))


def local_status(programs):
    """Do not publish machine paths, command lines, tool output or model prompts."""
    live = []
    for p in programs:
        path = ROOT/'.nomad'/'cycles'/slug(p['id'])/'state.json'
        if not path.is_file():
            continue
        state = read(path)
        active = state.get('agent')
        row = {k:state[k] for k in ('id','status','started','used','dispatches','successors','errors','five','matrix',
                                  'transfer','publication_error','readouts','recognition','evidence',
                                  'sources','source_error','prerequisite','pairing','numeric_queue')
               if k in state}
        row['limits'] = p['plan']['limits']
        row['allocations'] = {name:{k:state[name][k] for k in ('limits','used','entries','errors')}
                              for name in ALLOCATIONS
                              if name in state}
        row['investigator'] = {k:active[k] for k in ('task','started','attempt') if k in active} if active else None
        row['last_event'] = {k:v for k,v in state['events'][-1].items()
                             if k in ('at','event','trial','task','action','successor','trials')}
        live.append(row)
    return live
