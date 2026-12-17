"""Prepare a bounded literature handoff from a specific retrospective research thread."""
import json
from datetime import datetime, timezone

from .supervision import lock_controller
from .valency import AREAS, CACHE, PUBLIC, SEARCH, digest, location, slug, write


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def observation(key, thread):
    path = AREAS.parent/'experiments'/slug(key)
    plan, report = read(path/'registration.json'),read(path/'results.json')
    design = plan['design']
    findings = read(AREAS/slug(design['area'])/'findings.json')
    idea, = [p for p in findings['proposals'] if p['id']==key]
    if (thread not in idea['threads'] or digest(idea)!=plan['proposal']
            or digest(plan)!=report['registration'] or digest(report['results'])!=report['result_digest']):
        raise ValueError('This observation is unverified or belongs to a different thread')
    return dict(id=key,registration=report['registration'],result=report['result_digest'],
                prediction=idea['prediction'],reject=idea['reject'],observed=report['results']['mean'])


def earlier(area, review):
    path = AREAS/slug(area)
    yield path
    for folder in sorted((path/'rounds').glob('*')):
        if folder.name!=review and (folder/'registration.json').is_file():
            yield folder


def prepare(thread, review, evidence, searches, hits):
    slug(review)
    if not 0 < searches <= hits:
        raise ValueError('Reserve at least one hit per search')
    config = read(AREAS.parent/'research-areas.json')
    matches = [(a,t) for a in config['areas'] for t in a['threads'] if t['id']==thread]
    if len(matches)!=1:
        raise ValueError('Unknown hypothesis thread')
    area,topic = matches[0]
    name = area['id']
    directory = location(AREAS,name,review)
    target = directory/'brief.json'
    if target.exists():
        raise ValueError('This round already has a worker brief at '+str(target))
    prior, ideas = [], []
    for folder in earlier(name,review):
        prior += [q['id'] for q in read(folder/'queries.json')]
        if (folder/'findings.json').is_file():
            ideas += [p['id'] for p in read(folder/'findings.json')['proposals'] if thread in p['threads']]
    brief = dict(area=name,thread=thread,round=review,created=datetime.now(timezone.utc).isoformat(),
                 scope='Retrospective literature review. No implementation, training or authorization.',
                 question=area['question'],method=topic['method'],prediction=topic['prediction'],
                 decision=topic['decision'],next_question=topic['next'],
                 observation=observation(evidence,thread) if evidence else None,
                 prior_queries=prior,prior_proposals=ideas,max_searches=searches,max_hits=hits,
                 instructions=[
                    'Inspect the prior area review, related thread and original phase before registering a question.',
                    'Use only public scientific terms and Valency paper sources. Do not transmit local records or identifiers.',
                    'State what the new control can separate. Check adverse evidence, duplicate works and transfer limits.',
                    'Screen every distinct source ID. Record evidence level and what would falsify a proposed explanation.',
                    'Return a scoped review even if no new method is supported. Do not issue numeric jobs.'])
    directory.mkdir(exist_ok=True,parents=True)
    with target.open('x',encoding='utf-8',newline='\n') as handle:
        json.dump(brief,handle,indent=2,ensure_ascii=False,allow_nan=False)
        handle.write('\n')
    print('Prepared',name,thread,'review at',target,flush=True)
    print(brief['next_question'],flush=True)


def fingerprint(query):
    args = query['arguments']
    text = [args.get(k) for k in ('query','queries','title','abstract','paper_id','id') if args.get(k)]
    return digest([query['tool'], ' '.join(str(text).casefold().split()) if text else args,
                   sorted(args.get('sources',[]))])


def check_request(area, review, protocol, queries):
    directory = location(AREAS,area,review)
    brief = read(directory/'brief.json')
    if brief['area']!=area or brief['round']!=review:
        raise ValueError('Research brief belongs to another round')
    if brief['observation'] and observation(brief['observation']['id'],brief['thread'])!=brief['observation']:
        raise ValueError('Review evidence has changed')
    state = CACHE/slug(area)
    state.mkdir(parents=True,exist_ok=True)
    with (state/'registration.lock').open('a+b') as lock:
        lock_controller(lock)
        prior = [q for folder in earlier(area,review) for q in read(folder/'queries.json')]
        seen = {fingerprint(q) for q in prior}
        names = {q['id'] for q in prior}
        hits = 0
        for q in queries:
            args = q['arguments']
            if q['id'] in names or fingerprint(q) in seen:
                raise ValueError('Repeated query or ID in area review '+q['id'])
            limit = 1 if q['tool']=='get_paper_by_id' else args.get('limit')
            if (q['tool'] not in SEARCH or not args.get('sources') or not set(args['sources'])<=PUBLIC
                    or type(limit)!=int or not 1<=limit<=100):
                raise ValueError('Require a bounded public Valency search')
            names.add(q['id'])
            seen.add(fingerprint(q))
            hits += limit
        if len(queries)>brief['max_searches'] or hits>brief['max_hits']:
            raise ValueError('Review exceeds the assigned searches or result limit')
        registration = dict(brief=digest(brief),protocol=digest(protocol),requests=digest(queries),
                            searches=len(queries),max_hits=hits)
        path = directory/'registration.json'
        if path.is_file() and read(path)!=registration:
            raise ValueError('This review has already been registered with different inputs')
        if not path.is_file():
            write(path,registration)
    return brief
