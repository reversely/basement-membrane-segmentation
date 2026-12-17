"""Attach the signed reading for an investigation without rewriting its evidence map."""
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.research_map import source_link
from nomad_harness.trial_control import digest, read, slug


def citations(source):
    """Only show literature whose complete review was bound to this map by a plan."""
    requested = {}
    for path in sorted(PROGRAMS.glob('*/plan.json')):
        for spec in read(path)['policy'].get('experiments',{}).values():
            if spec.get('evidence')==source and (key:=spec.get('source_review')):
                requested.setdefault(key,[]).append(spec['trial'])
    if not requested:
        return []
    found = []
    for path in sorted(PROGRAMS.glob('*/*/followup/review.json')):
        review = read(path)
        key = digest(review)
        if key not in requested:
            continue
        folder = path.parent
        body = review['review']
        queries = read(folder/'queries.json')
        records = [read(folder/(slug(q['id'])+'.json')) for q in queries]
        if (review['response_digest']!=digest(body)
                or review['interpretation']!=digest(read(folder.parent/'interpretation.json'))
                or review['searches']!=[digest(x) for x in records]
                or any(x['query']!=q or x['plan']!=review['interpretation'] or x['server']!='valency'
                       for q,x in zip(queries,records))):
            raise ValueError('Literature does not match the signed follow-up')
        papers = {p['id']:p for x in records for p in x['papers']}
        screened = {p['id']:p for p in body['screening']}
        if (set(papers)!=set(screened) or len(screened)!=len(body['screening'])
                or any(screened[k]['status']!='included' for k in body['sources'])):
            raise ValueError('Incomplete screening or uncited evidence')
        links = [dict(id=k,title=papers[k]['title'],url=source_link(papers[k]),
                      reason=screened[k]['reason']) for k in dict.fromkeys(body['sources'])]
        found.append(dict(review=key,source=path.relative_to(PROGRAMS.parents[2]).as_posix(),
                          trials=requested.pop(key),decision=body['action'],finding=body['finding'],
                          limitation=body['limitation'],screened=len(screened),papers=links))
    if requested:
        raise ValueError('Missing signed literature review for '+source)
    return found
