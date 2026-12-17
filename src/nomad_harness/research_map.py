"""Connect the journal, measured comparisons and screened literature by scientific question."""
from collections import Counter
from functools import lru_cache
from graphlib import TopologicalSorter
import json
import os
import re
from threading import Lock
from urllib.parse import quote, urlparse

from .comparisons import compare, paired, read_training
from .data import GROUPS, ROOT
from .factor_design import existing_interactions
from .fixed_board import board
from .trial_records import attach as attach_trial
from .valency import digest, slug


DOCS = ROOT / 'docs' / 'progress'
REPORTS = ROOT / 'artifacts' / 'reports'
STAGES = {
    'diagnostic': 'Check existing maps',
    'conditional': 'Requires evidence',
    'deferred': 'Trigger absent',
    'future-protocol': 'Future protocol',
    'measured': 'Measured',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def journal(text, topics):
    rows, seen = [], set()
    for entry in re.split(r'(?m)^## ', text)[1:]:
        header, meta, *blocks = re.split(r'\n\n+', entry.strip())
        date, title = header.split(' | ', 1)
        slug = re.sub('[^a-z0-9]+', '-', title.lower()).strip('-')
        stage = re.match(r'^\*\*([^*]+)\*\*', meta)
        tags = re.findall(r'\[([^\]]+)\]\(threads/([a-z0-9-]+)\.md\)', meta)
        runs = re.findall(r'`([a-zA-Z0-9_-]+)`', meta)
        if (not stage or not blocks or slug in seen or not tags
                or any(topics.get(key, {}).get('title') != label for label, key in tags)):
            raise ValueError('Invalid journal entry or thread reference in ' + title)
        seen.add(slug)
        rows.append(dict(date=date, title=title, slug=slug, stage=stage[1], blocks=blocks,
                         threads=[key for label, key in tags], runs=runs))
    return rows


def source_link(paper):
    identifier = quote(paper['id'], safe='./')
    if paper['source'] == 'pubmed':
        return 'https://pubmed.ncbi.nlm.nih.gov/' + identifier + '/'
    if paper['source'] == 'arxiv':
        return 'https://arxiv.org/abs/' + identifier
    if paper.get('doi'):
        return 'https://doi.org/' + quote(paper['doi'], safe='./')
    if paper['source'] == 'biorxiv':
        return 'https://www.biorxiv.org/content/' + identifier


def literature_round(directory):
    if not (directory/'queries.json').exists():
        return None
    requests = read(directory/'queries.json')
    protocol = (directory/'protocol.md').read_text(encoding='utf-8')
    brief = read(directory/'brief.json') if (directory/'brief.json').exists() else None
    if brief:
        registered = read(directory/'registration.json')
        if (registered['brief']!=digest(brief) or registered['protocol']!=digest(protocol)
                or registered['requests']!=digest(requests)):
            raise ValueError('Review has changed since registration')
    papers, queries = {}, []
    for q in requests:
        path = directory/'searches'/(q['id']+'.json')
        if not path.exists():
            queries.append(dict(q, status='pending', ids=[]))
            continue
        report = read(path)
        if report['query'] != q or report['server'] != 'valency':
            raise ValueError('Search receipt does not match the protocol')
        if brief and (report['brief_digest']!=digest(brief) or report['protocol_digest']!=digest(protocol)):
            raise ValueError('A search belongs to another review')
        ids = []
        for p in report['papers']:
            entry = papers.setdefault(p['id'], dict(p, url=source_link(p), queries=[], status='unscreened'))
            entry['queries'].append(q['id'])
            ids.append(p['id'])
        queries.append(dict(q, status='recorded', started=report['started'], ids=ids,
                            original_protocol=report['protocol_digest']==digest(protocol),
                            warnings=report['warnings'], digest=report['response_digest']))
    if (directory/'screening.json').exists():
        seen = set()
        for item in read(directory/'screening.json'):
            key = item['id']
            if (key in seen or key not in papers or not item['reason'].strip() or
                    item['status'] not in ('included','background','excluded','duplicate')):
                raise ValueError('Unmatched or duplicate screening decision for ' + key)
            seen.add(key)
            papers[key].update(status=item['status'], reason=item['reason'])
    findings = read(directory/'findings.json') if (directory/'findings.json').exists() else {}
    reviewed = {}
    for item in findings.get('papers', []):
        key = item['id']
        url = urlparse(item['url'])
        if (url.scheme != 'https' or not url.hostname or key in reviewed or key not in papers or
                item['query'] not in papers[key]['queries'] or papers[key]['status'] != 'included'):
            raise ValueError('A finding needs a screened paper and its recorded query')
        reviewed[key] = item
        papers[key].update(item)
    for key,paper in papers.items():
        if paper['status']=='included' and key not in reviewed:
            paper['status']='selected'
    for idea in findings.get('proposals', []):
        if not idea['sources'] or set(idea['sources']) - reviewed.keys():
            raise ValueError('Proposal requires screened evidence')
        if (idea.get('stage') not in STAGES or not idea.get('threads')
                or not all(idea.get(k,'').strip() for k in (
                    'title','prediction','control','measure','reject','cost','reason','requires'))):
            raise ValueError('Incomplete proposal or decision')
        idea['stage_label'] = STAGES[idea['stage']]
    counts = Counter(p['status'] for p in papers.values())
    ordered = sorted(papers.values(), key=lambda p:(p.get('first_available',{}).get('value') or 'unknown', p['id']))
    return dict(searches=queries, hits=sum(len(q['ids']) for q in queries), records=len(papers), counts=dict(counts),
                papers=ordered, question=findings.get('question'), conclusion=findings.get('conclusion'),
                limitations=findings.get('limitations'), proposals=findings.get('proposals', []),
                protocol=protocol, brief=brief,screened=len(papers)-counts['unscreened'])


def score_rounds(area):
    """Keep original source IDs and query provenance when joining score-driven area reviews."""
    for path in sorted((DOCS/'cycles').glob('*/reviews/*.json')):
        trial = path.stem
        if read(DOCS/'experiments'/trial/'design.json')['area']!=area:
            continue
        root = path.parent.parent
        source = root/'searches'/path.name
        record,report,decision = read(source),read(path),read(root/'decisions'/path.name)
        v = report['review']
        status = {x['id']:x for x in v['screening']}
        if (digest(decision)!=report['decision'] or record['decision']!=digest(decision)
                or report['search']!=record['response_digest'] or record['server']!='valency'
                or set(status)!={p['id'] for p in record['papers']} or len(status)!=len(v['screening'])
                or set(v['sources'])-{i for i,r in status.items() if r['status']=='included'}):
            raise ValueError('Invalid development literature receipt')
        name = slug('research-'+trial)
        query = dict(record['query'],id=name,status='recorded',ids=[p['id'] for p in record['papers']],
                     started=record['started'],digest=record['response_digest'])
        papers = {}
        for p in record['papers']:
            row = status[p['id']]
            entry = papers[p['id']] = dict(p,url=source_link(p),queries=[name],query=name,status=row['status'],
                        reason=row['reason'],receipt=source.relative_to(DOCS).as_posix())
            if row['status']=='included':
                entry.update(method='Screened for '+trial+'.',evidence='abstract or excerpt',
                             finding=row['reason'],limits=v['limitation'])
        brief = dict(round=name,area=area,thread=trial,created=record['started'],
                     next_question=decision['decision']['next_experiment'])
        yield dict(searches=[query],hits=len(record['papers']),records=len(papers),papers=list(papers.values()),
                   counts=dict(Counter(p['status'] for p in papers.values())),question=brief['next_question'],
                   conclusion=v['finding'],limitations=v['limitation'],proposals=[],brief=brief,
                   protocol=decision['decision']['rationale']+' '+v['control'],screened=len(papers))
    followups = list((DOCS/'cycles').glob('*/continuations/*/review.json'))
    followups.extend((DOCS/'cycles').glob('*/references/*/review.json'))
    followups.extend((DOCS/'cycles').glob('*/references/*/followup/review.json'))
    followups.extend((DOCS/'cycles').glob('*/refinements/*/followup/review.json'))
    followups.extend((DOCS/'cycles').glob('*/specificity/*/review.json'))
    followups.extend((DOCS/'cycles').glob('*/objective-matrix/*/review.json'))
    followups.extend((DOCS/'cycles').glob('*/fusion-controls/*/review.json'))
    followups.extend((DOCS/'cycles').glob('*/review/review.json'))
    followups.extend((DOCS/'cycles').glob('*/followup/review.json'))
    followups.extend((DOCS/'cycles').glob('*/*/followup/review.json'))
    for review in sorted(set(followups)):
        record = read(review)
        folder = review.parent
        branch = folder.parent.name
        original = branch=='references'
        replication = folder.name=='review'
        control = replication or branch in ('specificity','objective-matrix','fusion-controls')
        transfer = folder.name=='followup'
        if transfer:
            root = folder.parents[2]
            if folder.parent.parent == DOCS/'cycles':
                policy = read(folder.parent/'plan.json')['policy']
                q = read(folder.parent/'screening.json')['question']
                s = dict(area=q['area'],source=policy['trial'],candidate=policy['primary'])
                protocol = (folder.parent/'protocol.md').read_text(encoding='utf-8')
            elif folder.parent.parent.parent==DOCS/'cycles':
                root = folder.parent.parent
                policy = read(root/'plan.json')['policy']
                spec = policy['experiments'][branch]
                s = dict(area=spec['area'],source=spec['trial'],candidate=spec['primary'])
                protocol = (root/'protocol.md').read_text(encoding='utf-8')
            elif folder.parent.parent.name=='refinements':
                q = read(folder.parent/'screening.json')['question']
                s = dict(area=q['area'],source=read(folder.parent/'jobs.json')['order'][0],
                         candidate=q['recipe']['primary'])
                protocol = (root/'refinements.md').read_text(encoding='utf-8')
            else:
                policy = read(root/'prompt-transfer.json')
                if policy['source']!=folder.parent.name:
                    raise ValueError('Unbound prompt literature review')
                s = dict(area=policy['area'],source=policy['trial'],candidate=policy['trial'])
                protocol = (root/'prompt-transfer.md').read_text(encoding='utf-8')
            proposal = read(folder.parent/'interpretation.json')
            v = record['review']
        elif control:
            q = read(folder/'screening.json')['question']
            if replication:
                previous = read(DOCS/'experiments'/q['parent']/'design.json')
                s = dict(area=previous['area'],source=branch,candidate='centerline support')
            elif branch=='objective-matrix':
                s = dict(area=q['area'],source=folder.name,candidate=q['plan']['primary'])
            elif branch=='fusion-controls':
                s = dict(area=q['area'],source='controls-'+q['draws'][0]['trial'],candidate='block 6 and 9')
            else:
                s = dict(area=q['area'],source='foreground-'+q['implementation'],candidate='foreground')
            v = record['review']
        elif original:
            policy = read(folder.parent.parent/'references.json')
            s = dict(area=policy['area'],source=folder.name,candidate=folder.name)
            v = record['review']
        else:
            s,v = record['screening'],record['findings']
        if s['area']!=area:
            continue
        if not transfer:
            path = folder.parent/'protocol.md' if replication else folder.parent.parent/(branch+'.md')
            protocol = path.read_text(encoding='utf-8')
            proposal = read(folder/'proposal.json')
        name = s['source'] if original or transfer or control else 'match-'+s['source']
        limits = v['limitation'] if original or transfer or control else v['limits']
        status = {k['id']:k for k in v['screening']}
        papers,searches = {},[]
        receipts = []
        for q in read(folder/'queries.json'):
            path = folder/(q['id']+'.json')
            row = read(path)
            if row['server']!='valency' or row['query']!=q or row['plan']!=digest(proposal):
                raise ValueError('Changed follow-up search')
            receipts.append(digest(row))
            raw = slug(name+'-'+q['id'])
            searches.append(dict(q,id=raw,status='recorded',ids=[p['id'] for p in row['papers']],
                                 started=row['started'],digest=row['response_digest']))
            for p in row['papers']:
                k = p['id']
                info = status[k]
                entry = papers.setdefault(k,dict(p,url=source_link(p),queries=[],query=raw,
                        status=info['status'],reason=info['reason'],receipt=path.relative_to(DOCS).as_posix()))
                if entry['source']!=p['source']:
                    raise ValueError('Ambiguous Valency ID')
                entry['queries'].append(raw)
                if entry['status']=='included':
                    entry.update(method='Screened for the '+s['candidate']+' follow-up.',
                                 evidence='abstract or excerpt',finding=info['reason'],limits=limits)
        rows = list(papers.values())
        if (set(papers)!=set(status) or len(status)!=len(v['screening']) or
                (control and (record['searches']!=receipts or record['proposal']!=digest(proposal))) or
                (transfer and (record['searches']!=receipts or record['interpretation']!=digest(proposal)))):
            raise ValueError('Unmatched follow-up literature screening')
        counts = Counter(p['status'] for p in rows)
        question = 'question' if transfer or control else 'hypothesis' if original else 'discriminator'
        brief = dict(round=name,area=area,thread=name,created=proposal['completed'],
                     next_question=proposal['hypotheses'][question])
        yield dict(searches=searches,hits=sum(len(q['ids']) for q in searches),records=len(rows),
                   papers=rows,counts=dict(counts),question=brief['next_question'],conclusion=v['finding'],
                   limitations=limits,proposals=[],protocol=protocol,brief=brief,screened=len(rows),
                   query_path=(folder/'queries.json').relative_to(DOCS).as_posix(),
                   screening_path=review.relative_to(DOCS).as_posix())


def literature(directory):
    """Count a repeated source once per area while preserving each screening decision."""
    base = literature_round(directory)
    extensions = [literature_round(p.parent) for p in (directory/'rounds').glob('*/registration.json')]
    extensions.extend(score_rounds(directory.name))
    reviews = ([base] if base else [])+sorted(extensions,key=lambda r:r['brief']['created'])
    if not reviews:
        return None
    base = reviews[0]
    priority = ['unscreened','duplicate','excluded','background','selected','included']
    records, searches, rounds, ideas = {}, [], [], []
    for review in reviews:
        brief = review['brief']
        key = brief['round'] if brief else None
        new = 0
        for row in review['papers']:
            if row['id'] not in records:
                new += 1
            entry = records.setdefault(row['id'],dict(row,round=key,queries=[],readings=[]))
            if entry['source']!=row['source']:
                raise ValueError('Ambiguous source ID within area '+row['id'])
            entry['readings'].append(dict(row,round=key))
            entry['queries'].extend(row['queries'])
            if priority.index(row['status'])>priority.index(entry['status']):
                entry.update({k:v for k,v in row.items() if k!='queries'},round=key)
        searches += [dict(q,round=key) for q in review['searches']]
        ideas += [dict(p,round=key) for p in review['proposals']]
        ready = sum(q['status']=='recorded' for q in review['searches'])
        status = ('collecting' if ready<len(review['searches']) else 'screening'
                  if review['screened']!=review['records'] else 'synthesis'
                  if not review['conclusion'] or review['counts'].get('selected') else 'reviewed')
        rounds.append(dict(id=key,status=status,brief=brief,protocol=review['protocol'],
                           queries=[q['id'] for q in review['searches']],recorded=ready,new_ids=new,
                           **{k:review[k] for k in ('hits','records','screened','counts','question','conclusion','limitations')}))
    if len({q['id'] for q in searches})!=len(searches):
        raise ValueError('Duplicate query identifier in area')
    counts = Counter(p['status'] for p in records.values())
    ordered = sorted(records.values(), key=lambda p:(p.get('first_available',{}).get('value') or 'unknown',p['id']))
    latest = next(r for r in reversed(rounds) if r['conclusion']) if any(r['conclusion'] for r in rounds) else rounds[0]
    return dict(base,searches=searches,rounds=rounds,hits=sum(r['hits'] for r in rounds),records=len(records),
                counts=dict(counts),screened=len(records)-counts['unscreened'],papers=ordered,proposals=ideas,
                conclusion=latest['conclusion'],limitations=latest['limitations'],
                protocol='\n\n'.join(dict.fromkeys(r['protocol'] for r in rounds)))


def attach_observation(topic, ideas):
    key = slug(topic['experiment'])
    path = DOCS/'experiments'/key
    registration = read(path/'registration.json')
    report = read(path/'results.json')
    result = report['results']
    proposal = ideas[key]
    if (registration['proposal']!=digest({k:v for k,v in proposal.items() if k not in ('stage_label','round')})
            or registration['design']!=read(path/'design.json')
            or registration['protocol']!=digest((path/'protocol.md').read_text(encoding='utf-8'))
            or report['registration']!=digest(registration) or report['result_digest']!=digest(result)):
        raise ValueError('Changed observation inputs or outcomes for '+key)
    if registration['design']['operator']!='grid-discontinuity':
        raise ValueError('Unsupported observation')
    proposal.update(stage='measured',stage_label=STAGES['measured'],outcome=topic['decision'],
                    result_thread=topic['id'])
    topic['proposals'].append(key)
    topic['measurement'] = dict(registration=report['registration'],result_digest=report['result_digest'],
                                completed=report['completed'],grid=registration['inputs']['grid'],**result)
    rows = []
    for name,row in [*result['regions'].items(),('Mean',result['mean'])]:
        rows.append([name,*[f"{row[s][phase]:.3f}" for phase in ('old','added') for s in ('parent','overlap')],
                     f"{row['removed']:.2%}" if row['removed'] is not None else 'Unavailable'])
    topic['observations'] = dict(run=registration['design']['study'],evidence='grid-interventions.json',
        columns=['Region','Old join before','Old join after','New join before','New join after','Combined reduction'],
        rows=rows,note='Excess over the other token phases, in logits. The reduction refers to their sum. '
                       'Each region receives equal weight. No mask changed in this diagnostic.')


def index_reviews(areas):
    """Join independent area reviews. A cross-listed source is still a single paper."""
    records, included, proposals = set(), {}, {}
    hits = queries = 0
    for area in areas:
        topics = {t['id']: t for t in area['threads']}
        for t in topics.values():
            t['proposals'] = []
        lit = area['literature']
        if not lit:
            continue
        hits += lit['hits']
        queries += sum(q['status']=='recorded' for q in lit['searches'])
        for paper in lit['papers']:
            source = paper['source'],paper['id']
            records.add(source)
            if paper['status']=='included':
                included.setdefault(source,[]).append((area['id'],paper))
        for idea in lit['proposals']:
            key = slug(idea['id'])
            if key in proposals or set(idea['threads'])-topics.keys():
                raise ValueError('Duplicate proposal or unrelated thread for '+key)
            proposals[key] = idea
            for name in idea['threads']:
                topics[name]['proposals'].append(key)
    for area in areas:
        lit = area['literature']
        if not lit:
            continue
        for topic in area['threads']:
            if 'experiment' in topic:
                attach_observation(topic,proposals)
            if 'trial' in topic:
                attach_trial(topic,proposals)
        lit['completed'] = [p for p in lit['proposals'] if p['stage'] in ('measured','withheld')]
        lit['registered'] = [p for p in lit['proposals'] if p['stage']=='registered']
        lit['proposals'] = [p for p in lit['proposals'] if p['stage'] not in ('measured','withheld','registered')]
    graph = {k:p['depends_on'] for k,p in proposals.items()}
    if any(set(deps)-graph.keys() for deps in graph.values()):
        raise ValueError('Unresolved proposal prerequisite')
    order = list(TopologicalSorter(graph).static_order())
    for uses in included.values():
        for own, paper in uses:
            paper['also_included'] = [other for other,_ in uses if other != own]
    return dict(hits=hits, distinct=len(records), queries=queries, included=len(included),
                readings=sum(map(len,included.values())), proposal_order=order,
                stages=dict(Counter(p['stage'] for p in proposals.values())))


def measured(studies, topics):
    """All absolute changes use paired region means. Relative changes use the ratio of those means."""
    benchmark, inner, fixed = (studies[k] for k in ('benchmark','development','overlap'))
    root = REPORTS / inner
    base = read(REPORTS/benchmark/'results.json')['per_field']
    training = read_training(root)
    combinations = existing_interactions(training)
    topics['interaction']['contrasts'] = [
        dict(search=search,offset=offset,record=record)
        for (search,offset),record in combinations.items()]
    def add(topic, name, run, evidence, result, scope, **extra):
        topics[topic]['effects'].append(dict(name=name, run=run, evidence=evidence, scope=scope, **result, **extra))
    def fields(method):
        return {f: v for k, rows in base.items() if k.split('/')[3] == method for f,v in rows.items()}
    for (search,offset),record in combinations.items():
        for arm in record['interactions']:
            for key, before in [('over_base','base'), ('over_first','first'), ('over_second','second')]:
                add('interaction',arm['both']+' vs '+arm[before],inner,'adaptive-receipts.json',arm[key],
                    search+' excluded · Seed +'+str(offset))
    for topic, parent, method in [('native','L','W'), ('encoder','W','E'), ('encoder','W','W+E'), ('encoder','E','W+E')]:
        add(topic, method+' vs '+parent, benchmark, 'results.json',
            compare(fields(parent), fields(method), GROUPS), 'Fixed benchmark')
    draws = read(root/'confirmation-evidence.json')
    for search in GROUPS:
        p = draws[search+'.plan.json']
        for offset in (0, p['seed_offset']):
            scope = search+' excluded · Draw '+('2' if offset else '1')
            add('encoder', p['method']+' vs W', inner, 'confirmation-receipts.json' if offset else 'inner-receipts.json',
                paired(training, search, 'W', p['method'], offset), scope)
    assessed = read(root/'assessment-evidence.json')
    for key, report in assessed.items():
        search, method, _ = key.split('/')
        joint = method.endswith('+E')
        for parent in (('W+E','B-global+E') if joint else ('W','B-global')):
            diagnostic = report['summary'][parent]['mean']
            add('joint-brightness' if joint else 'brightness', method+' vs '+parent, inner, 'assessment-evidence.json',
                paired(training, search, parent, method), search+' excluded · Draw 1', diagnostic=diagnostic)
    for trial in read(root/'smoothing-evidence.json').values():
        s, parent = trial['search'], trial['parent']
        def smoothed(key):
            return {f: names[key] for entries in trial['fields'].values() for f,names in entries.items()}
        for scale in sorted(trial['scales'], key=int):
            add('smoothing', parent+' '+scale+' nm vs raw', inner, 'smoothing-evidence.json',
                compare(smoothed('raw'),smoothed(scale),set(GROUPS)-{s}), s+' excluded')
    evidence = read(root/'grid-evidence.json')
    for path, trial in evidence.items():
        if not path.endswith('/results.json'):
            continue
        s = trial['search']
        scores = {f: v['scores'] for entries in trial['fields'].values() for f,v in entries.items()}
        def grid(name):
            return {f:v[name]['whole'] for f,v in scores.items()}
        for method in sorted(next(iter(scores.values()))):
            if '@' in method:
                parent, step = method.split('@')
                add('grid', parent+' shifted '+step+' px vs original', inner, 'grid-evidence.json',
                    compare(grid(parent),grid(method),set(GROUPS)-{s}), s+' excluded · Frozen cutoff')
    repeats = read(root/'grid-repeat.json')
    for record in read(root/'grid-interventions.json').values():
        p, action = record['plan'], record['action']
        s = p['search']
        def arm(name):
            return {f:r['assessment']['methods'][name or r['method']]
                    for items in record['fields'].values() for f,r in items.items()}
        add('overlap', action.title()+' vs '+p['parent'], inner, 'grid-interventions.json',
            compare(arm(p['parent']),arm(None),set(GROUPS)-{s}), s+' excluded · Draw 1',
            diagnostic=record['summary']['comparisons'][p['parent']]['mean'])
        if s+'/'+action in repeats:
            rows = repeats[s+'/'+action]['results']['fields']
            def again(k):
                return {f:r[k] for items in rows.values() for f,r in items.items()}
            add('overlap', action.title()+' vs '+p['parent'], inner, 'grid-repeat.json',
                compare(again('parent'),again('changed'),set(GROUPS)-{s}), s+' excluded · Draw 2')
    study = read(REPORTS/fixed/'comparison.json')
    results = study['results']
    def original(k):
        return {f:r[k] for f,r in results['fields'].items()}
    estimate = compare(original('parent'),original('changed'), GROUPS)
    add('overlap', 'Overlap vs '+study['plan']['method'], fixed, 'comparison.json', estimate, 'Fixed exploratory')
    return dict(run=fixed, estimate=estimate, fields=results['fields'], groups=study['plan']['folds'])


def diagnostics(studies, topics):
    """Review-only and acquisition checks have different denominators from whole-field Dice."""
    dev, restored = studies['development'], studies['reproduction']
    root = REPORTS/dev
    def table(topic, run, file, columns, rows, note):
        topics[topic]['observations'] = dict(run=run, evidence=file, columns=columns, rows=rows, note=note)

    file = 'tangents-evidence.json'
    appearances = [sample for trial in read(root/file).values() for fields in trial['fields'].values()
                   for sample in fields.values()]
    rows = []
    for k in ('Q5','Q10','Q20'):
        before = sum(v['baseline'][k]['hits'] for v in appearances)
        after = sum(v['changed']['summary'][k]['hits'] for v in appearances)
        targets = sum(v['baseline'][k]['targets'] for v in appearances)
        if targets != sum(v['changed']['summary'][k]['targets'] for v in appearances):
            raise ValueError('Mismatched tracing target sets')
        rows.append([k, targets, before, after, f'{(after-before)/before:+.2%}' if before else 'Unavailable'])
    table('tracing',dev,file,['Budget','Targets','Original hits','Changed hits','Relative'],rows,
          'Counts over repeated field appearances. The search mask stayed fixed, so the tracing change has no Dice gain.')

    file = 'retrieval-evidence.json'
    targets = [t for key, record in read(root/file).items() if key.split('/')[2]=='W+E'
               for t in record['targets'].values()]
    columns = ('retrieved','search','tracing','suppression','budget')
    rows = []
    for name in ('contrast','score','diverse'):
        losses = Counter(t['orders'][name]['Q10'] for t in targets)
        if set(losses)-set(columns):
            raise ValueError('Unaccounted review stage')
        rows.append([name.capitalize(), *[losses[c] for c in columns]])
    table('retrieval',dev,file,['Order','Found','Search loss','Trace loss','Suppressed','Beyond ten'],rows,
          f'W+E on {len(targets)} faint interval appearances at ten positions per image. The three orderings use identical predictions.')

    file = 'sampling-evidence.json'
    rows = []
    for s, trial in read(root/file).items():
        for label, record in trial['effects'].items():
            causes = Counter(v['finding'] for v in record['regions'].values())
            rows.append([trial['search'],label,causes['no relative coarsening loss'],causes['information loss'],
                         causes['grid sensitivity']])
    table('sampling',dev,file,['Excluded','Pair','No loss','Detail loss','Grid only'],rows,
          'Counts over eligible fine regions in each search. The same tissue can appear in more than one search.')

    file = 'repeats-evidence.json'
    rows = []
    for key, study in read(REPORTS/restored/file).items():
        p = study['methods']['W+E']['profiles']
        rows.append([key.removesuffix('.json').replace('-',' → '), p['jointly_reached'],p['eligible'],
                     f"{p['reach']:.2%}" if p['reach'] is not None else 'Unavailable'])
    table('repeats',restored,file,['Original → repeat','Reached in both','Eligible sites','Joint reach'],rows,
          'W+E on registered views of the same locations. Repeat reach cannot validate anatomical thickness.')

    file = 'operator-evidence.json'
    rows = []
    for key, study in read(root/file).items():
        s = study['evaluation']['summary']
        rows.append([key,s['images'],s['identical_scores'],s['identical_thresholds'],s['changed_binary_pixels']])
    table('workers',dev,file,['Excluded','Predictions','Identical scores','Identical cutoffs','Pixels changed'],rows,
          'Verification against existing predictions. The same fields do not add independent scientific evidence.')


def waiting_studies(cycles,topics):
    """Expose upstream evidence requirements without making a plan look like a registered job."""
    from interplane import evidence_design
    suppliers = {s['trial']:dict(title=s['title'],cycle=c['id'],area=s['area'])
                 for c in cycles for s in c['plan']['policy'].get('experiments',{}).values()
                 if 'trial' in s and 'title' in s and 'area' in s}
    waiting = []
    for c in cycles:
        plan = c['plan']
        if plan['policy'].get('kind')!=evidence_design.KIND or c.get('evidence'):
            continue
        spec, = plan['policy']['experiments'].values()
        needs = []
        for trial in plan['seeds']:
            if (DOCS/'experiments'/slug(trial)/'results.json').is_file():
                continue
            info = suppliers[trial]
            t = topics.get(trial)
            needs.append(dict(info,trial=trial,thread=t['id'] if t else None,
                              status=t['status'] if t else 'Awaiting review'))
        if needs:
            waiting.append(dict(id=spec['trial'],title=spec['title'],area=spec['area'],cycle=c['id'],
                                evidence=spec['evidence'].removesuffix('.md'),needs=needs))
    return waiting


def append_investigator_proposals(areas,topics,cycles,index):
    by_area = {a['id']:a for a in areas}
    def include(area,entry):
        name,stage = entry['id'],entry['stage']
        if name in index['proposal_order']:
            raise ValueError('Duplicate continuation proposal')
        index['proposal_order'].append(name)
        index['stages'][stage] = index['stages'].get(stage,0)+1
        group = ('completed' if stage in ('measured','withheld') else
                 'registered' if stage=='registered' else 'proposals')
        by_area[area]['literature'][group].append(entry)
        for k in entry['threads']:
            topics[k]['proposals'].append(name)
    for cycle in cycles:
        experiments = {**cycle.get('readouts',{}),**cycle.get('evidence',{})}
        if 'recognition' in cycle:
            experiments['recognition'] = cycle['recognition']
        for branch,row in experiments.items():
            if 'review' not in row:
                continue
            spec = cycle['plan']['policy']['experiments'][branch]
            trial = spec['trial']
            v = row['review']['review']
            stage = {'propose':'future-protocol','defer':'deferred','close':'withheld'}[v['action']]
            if v['action']=='propose':
                check = row.get('sources',{})
                status = check.get('decision')
                stage = {'eligible':'future-protocol','exclude':'withheld'}.get(status,'deferred')
                measured = topics[trial].get('prerequisite')
                if measured and status!='exclude':
                    observed = measured.get('assessment')
                    if observed is None:
                        stage = 'deferred'
                        v = dict(v,finding=measured['verdict'],prerequisites=topics[trial]['next'])
                    else:
                        stage = {'investigate':'future-protocol','eligible':'future-protocol','defer':'deferred',
                                 'close':'withheld','exclude':'withheld'}[observed['action']]
                        v = dict(v,finding=measured['verdict']+' '+observed['finding'],prerequisites=observed['next'])
                elif status!='eligible':
                    reason = topics[trial]['next']
                    v = dict(v,finding=reason,change=reason,prerequisites='Requires admissible acquired evidence.')
            include(spec['area'],dict(id=slug('after-'+trial),stage=stage,stage_label=STAGES.get(stage,'Withheld'),
                    title=row['interpretation']['hypotheses']['question'],sources=v['sources'],threads=[trial],
                    depends_on=[],reason=v['finding'],requires=v['prerequisites'],prediction=v['prediction'],
                    control=v['control'],measure=v['change'],reject=v['reject_if'],cost=v['limitation']))
        refinements = {x['screening']['question']['parent']:x for x in cycle['refinements']}
        for item in cycle['prompt_transfers']:
            if 'report' not in item:
                continue
            v = item['report']['review']
            trial = item['job']['name']
            stage = {'close':'withheld','defer':'deferred','propose':'future-protocol'}[v['action']]
            entry = dict(id=slug('method-'+trial),stage=stage,stage_label=STAGES.get(stage,'Withheld'),
                         title='Prompting · '+item['interpretation']['hypotheses']['stage'],
                         sources=v['sources'],threads=[trial],depends_on=[],reason=v['finding'],
                         requires=v['prerequisites'],prediction=v['prediction'],control=v['control'],
                         measure=v['change'],reject=v['reject_if'],cost=v['limitation'])
            include(topics[trial]['area'],entry)
        for item in cycle['reviews']:
            v = item['review']
            if v['action']!='propose':
                continue
            trial = item['trial']
            entry = dict(id=slug('method-'+trial),stage='future-protocol',stage_label=STAGES['future-protocol'],
                         title='Development proposal · '+trial,sources=v['sources'],threads=[trial],depends_on=[],
                         reason=v['method'],requires=v['labels'],prediction=v['prediction'],control=v['control'],
                         measure=v['method'],reject=v['reject_if'],cost=v['labels']+' '+v['cost'])
            if trial in refinements:
                h = refinements[trial]
                q = h['screening']['question']
                if not q['eligible'] or h.get('assignment',{}).get('decision',{}).get('decision')=='defer':
                    entry.update(stage='deferred',stage_label='Deferred',
                                 outcome=h['assignment']['decision']['reason'] if q['eligible'] else q['reason'])
                elif 'jobs' in h:
                    names = h['jobs']['order']
                    entry['threads'].extend(names)
                    if 'decision' in h:
                        entry.update(stage='measured',stage_label='Measured',
                                     outcome=' '.join(topics[t]['decision'] for t in names))
                    else:
                        entry.update(stage='registered',stage_label='Registered',
                                     outcome=h['assignment']['decision']['reason'])
            include(topics[trial]['area'],entry)
        for trial,h in refinements.items():
            if 'report' not in h:
                continue
            v = h['report']['review']
            stage = {'close':'withheld','defer':'deferred','propose':'future-protocol'}[v['action']]
            names = h['jobs']['order']
            entry = dict(id=slug('method-'+names[0]),stage=stage,stage_label=STAGES.get(stage,'Withheld'),
                         title='After two draws · '+h['interpretation']['hypotheses']['question'],
                         sources=v['sources'],threads=names,depends_on=['method-'+trial],
                         reason=v['finding'],requires=v['prerequisites'],prediction=v['prediction'],
                         control=v['control'],measure=v['change'],reject=v['reject_if'],cost=v['limitation'])
            include(topics[trial]['area'],entry)
        for item in cycle['continuations']:
            if not item.get('review'):
                continue
            s = item['screening']
            v = item['review']['findings']
            method = v['method']
            if method['action']!='propose':
                continue
            decision = item.get('report',{}).get('review',{}).get('method')
            stage = 'withheld' if decision=='discard' else 'deferred' if decision=='defer' else 'future-protocol'
            name = slug('method-'+s['source'])
            thread = 'match-'+s['source']
            entry = dict(id=name,stage=stage,stage_label=STAGES.get(stage,'Withheld'),
                         title='Training proposal · '+s['candidate'],sources=method['sources'],
                         threads=[thread,s['source']],depends_on=[],reason=method['change'],
                         requires=method['change']+' A new protocol and data-availability check are required.',
                         prediction=method['prediction'],control=method['control'],measure=method['change'],
                         reject=method['reject_if'],cost=method['labels']+' '+method['cost'])
            if decision:
                entry['outcome'] = topics[thread]['next']
            include(s['area'],entry)


def _files(folder, suffixes, recursive=True):
    """Collect revision metadata from directory entries without reading the publications."""
    with os.scandir(folder) as entries:
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                if recursive:
                    yield from _files(entry.path,suffixes)
            elif entry.name.endswith(suffixes):
                info = entry.stat()
                yield entry.path,info.st_mtime_ns,info.st_size


def publication_version():
    files = list(_files(DOCS,('research-areas.json','research-journal.md','microscopy-interplane.json',
                              'microscopy-interplane-reference.json','microscopy-join.json'),False))
    files.extend(_files(DOCS/'maps',('.md',)))
    method = DOCS.parent/'INTERPLANE.md'
    info = method.stat()
    files.append((str(method),info.st_mtime_ns,info.st_size))
    for folder in (DOCS/'literature',DOCS/'experiments',DOCS/'cycles',REPORTS):
        if folder.is_dir():
            files.extend(_files(folder,('.json','.md') if folder.name=='cycles' else ('.json','protocol.md')))
    # The publisher renders this index from the records above. Rebuilding
    # it must not invalidate the just-verified edition a second time.
    generated = str(DOCS/'cycles'/'journal.md')
    return tuple(sorted(row for row in files if row[0]!=generated))


_publication_lock = Lock()


def research():
    # lru_cache alone permits concurrent misses. The dashboard and the image
    # shelf can otherwise replay the same complete journal at the same time.
    with _publication_lock:
        return _research(publication_version())


@lru_cache(maxsize=1)
def _research(version):
    config = read(DOCS/'research-areas.json')
    topics = {}
    for area in config['areas']:
        area['literature'] = literature(DOCS/'literature'/area['id'])
        for thread in area['threads']:
            if thread['id'] in topics:
                raise ValueError('Duplicate hypothesis')
            topics[thread['id']] = thread
            thread.update(area=area['id'], effects=[])
    review = index_reviews(config['areas'])
    entries = journal((DOCS/'research-journal.md').read_text(encoding='utf-8'),topics)
    from .cycle_records import attach
    cycles,timeline = attach(config['areas'],topics)
    for area in config['areas']:
        if area['threads'] and area['lead'] not in {t['id'] for t in area['threads']}:
            raise ValueError('The area lead must identify one of its threads: '+area['id'])
    append_investigator_proposals(config['areas'],topics,cycles,review)
    manual_results = {run for entry in entries if entry['stage']=='Result' for run in entry['runs']}
    entries.extend(event for event in timeline if event['stage']!='Measured result'
                   or not manual_results.intersection(event['runs']))
    for key, topic in topics.items():
        topic['entries'] = [e['slug'] for e in entries if key in e['threads']]
        if not topic['entries'] or set(topic['related'])-topics.keys():
            raise ValueError('Missing journal entry or related question for '+key)
    comparison = measured(config['studies'],topics)
    diagnostics(config['studies'],topics)
    from .implementation_records import ranked
    from .prompt_records import ranked as native_ranked
    from .spatial_records import ranked as spatial_ranked
    from .specificity_records import ranked as control_ranked
    from .objective_records import ranked as objective_ranked
    from .frontier_records import ranked as readout_ranked
    from interplane.evidence_records import ranked as evidence_ranked
    scores = board(topics,comparison)['fixed_results']
    scores.extend(ranked(topics,comparison))
    scores.extend(native_ranked(topics,comparison))
    scores.extend(spatial_ranked(topics,comparison))
    scores.extend(control_ranked(topics,comparison))
    scores.extend(objective_ranked(topics,comparison))
    scores.extend(readout_ranked(topics,comparison))
    scores.extend(evidence_ranked(topics,comparison))
    scores.sort(key=lambda r:(-r['candidate']['dice'],r['trial'],r['arm']))
    controls = [dict(row,trial=t['id'],area=t['area']) for t in topics.values()
                for row in t.get('arm_scores',[]) if row['role']=='Control']
    controls.sort(key=lambda row:(-row['scores']['dice'],row['trial'],row['arm']))
    return dict(config,entries=entries,comparison=comparison,review=review,cycles=cycles,
                waiting_studies=waiting_studies(cycles,topics),
                strongest_readout_control=next(iter(controls),None),
                fixed_results=scores,best_fixed=next((r for r in scores if r['supported']),None))
