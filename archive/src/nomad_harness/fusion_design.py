"""Reconstruct the secondary fusion question and its authority from public evidence."""
from . import (depth_features, fixed_board, matrix_research, refinement_cycle, refinement_design,
               score_review, secondary_fusion)
from .comparisons import compare
from .data import GROUPS
from .trial_control import PUBLIC, digest, read, slug, source


LANE = 'fusion-controls'


def rules(root):
    p = read(root/(LANE+'.json'))
    checks = p['admit']
    if (p['version']!=1 or p['scope']!='development' or p['source']!='fusion'
            or p['blocks']!=list(depth_features.BLOCKS.values())
            or checks!=dict(draws=2,native=['gate','middle','late'],matched=['middle'])
            or p['primary']!='adjacent' or p['reference']!='middle' or p['control']!='uniform'
            or p['arms']!=list(secondary_fusion.ARMS) or p['matched']!=[p['control']]
            or p['required']!=[k for k in p['arms'] if k!=p['primary']]
            or p['max_fits']!=checks['draws']*(len(GROUPS)-1)*len(secondary_fusion.NEW)
            or p['review']['searches']!=2 or any(type(n) is not int or n<1 for n in p['limits'].values())):
        raise ValueError('Unsupported paired fusion design')
    return p,digest(dict(policy=p,protocol=source(root/(LANE+'.md'))))


def adjusted(fields,arm,ref,groups):
    def scores(k):
        return {f:fixed_board.counts(row['matched'][k]) for f,row in fields.items()}
    return compare(scores(ref),scores(arm),groups)


def effects(estimate):
    return dict(delta=estimate['delta'],relative=estimate['relative'],wins=estimate['wins'],
                regions={g:x['delta'] for g,x in estimate['regions'].items()})


def original(root,assignment,draw,name,release):
    """Rebuild the contrasts in the new direction from each arm's field counts."""
    reg = read(PUBLIC/slug(name)/'registration.json')
    d,v = reg['design'],release['results']
    depth,single = score_review.outcome(draw['trial'])
    base = single['results']
    groups = reg['inputs']
    if (d!=refinement_design.design(root,assignment,draw['trial']) or d['proposal']!=name
            or reg['parent']!=draw['registration'] or reg['outcome']!=draw['outcome']
            or digest(depth)!=reg['parent'] or single['result_digest']!=reg['outcome']
            or depth['inputs']!=groups or depth['encoder']!=reg['encoder']
            or set(v['fields'])!=set(base['fields']) or set(v['fits'])!=set(groups)
            or v['candidate']!='gate' or v['reference']!='middle'
            or set(v['comparisons'])!=set(d['recipe']['required']) or set(v['matched'])!=set(v['comparisons'])):
        raise ValueError('Unbound source draw or comparison')
    coords = {}
    for g,row in groups.items():
        receipt = row['receipt']
        coords[g] = receipt['coordinate_digest']
        arms = v['fits'][g]['arms']
        if (receipt['seed_offset']!=draw['draw'] or v['fits'][g]['percentiles']['coordinates']!=coords[g]
                or arms['middle']['fitted_state_hash']!=base['fits'][g]['middle']['fitted_state_hash']
                or any(arms[k]['coordinate_digest']!=coords[g] or arms[k]['target']!=arms['middle']['target']
                       or arms[k]['training']!=receipt['train_fields'] for k in d['arms'])):
            raise ValueError('Unpaired training coordinates or recall targets')
        for f in receipt['fields']:
            a,b = v['fields'][f],base['fields'][f]
            if (a['metrics']['middle']!=b['metrics']['middle'] or a['thresholds']!=a['applied']['thresholds']
                    or any(a['thresholds'][k]!=arms[k]['original']['threshold']
                           or a['applied']['matched'][k]!=arms[k]['matched']['threshold'] for k in d['arms'])):
                raise ValueError('Wrong native or training-recall cutoff')
    for k,row in v['comparisons'].items():
        if (fixed_board.paired(v['fields'],'gate',k,groups)!=row['estimate']
                or adjusted(v['fields'],'gate',k,groups)!=v['matched'][k]):
            raise ValueError('Original fusion summaries disagree with field counts')
    if fixed_board.paired(base['fields'],'middle','late',groups)!=base['comparisons']['late']['estimate']:
        raise ValueError('Invalid single-block contrast')
    values = {}
    for f,row in v['fields'].items():
        whole = {k:row['metrics'][k]['whole'] for k in ('gate','middle','adjacent')}
        whole['late'] = base['fields'][f]['metrics']['late']['whole']
        painted = {v['whole']['painted'] for v in row['metrics'].values()}
        painted.update(v['painted'] for v in row['matched'].values())
        if painted!={whole['late']['painted']}:
            raise ValueError('Unequal validation drawings')
        values[f] = {k:fixed_board.counts(x) for k,x in whole.items()}
    def scores(k):
        return {f:r[k] for f,r in values.items()}
    changes = {k:effects(compare(scores(k),scores('adjacent'),groups)) for k in ('gate','middle','late')}
    matched = {k:effects(adjusted(v['fields'],'adjacent',k,groups)) for k in ('gate','middle')}
    return dict(trial=name,source_trial=draw['trial'],draw=draw['draw'],registration=digest(reg),
                outcome=release['result_digest'],single=digest(depth),single_outcome=single['result_digest'],
                changes=changes,matched=matched,fields=values,coordinates=coords)


def question(root,parent):
    spec,identity = rules(root)
    folder = root/'refinements'/slug(parent)
    assignment,jobs,decision,item = (read(folder/(k+'.json'))
                                     for k in ('assignment','jobs','decision','interpretation'))
    q = assignment['question']
    if (q['parent']!=parent or q['recipe']['operator']!=spec['source']
            or q!=refinement_design.screen(root,parent) or jobs['assignment']!=digest(assignment)
            or len(jobs['order'])!=spec['admit']['draws'] or set(jobs['order'])!=set(jobs['jobs'])
            or decision['jobs']!=digest(jobs)):
        raise ValueError('Expected an assigned pair of fusion studies')
    values = refinement_cycle.released(jobs)
    if (not values or len(values)!=spec['admit']['draws']
            or decision['outcomes']!={k:v['result_digest'] for k,v in values.items()}
            or decision['eligible']!=all(v['results']['mask_gain'] for v in values.values())
            or decision['mechanism']!=all(v['results']['prediction_met'] for v in values.values())
            or item['decision']!=digest(decision) or item['response_digest']!=digest(item['hypotheses'])
            or item['packet']!=digest(refinement_cycle.packet(q,values))):
        raise ValueError('Incomplete or changed paired decision and interpretation')
    draws = [original(root,assignment,d,n,values[n]) for d,n in zip(q['draws'],jobs['order'],strict=True)]
    first,second = draws
    if (first['draw']==second['draw'] or set(first['fields'])!=set(second['fields'])
            or any(v==second['coordinates'][g] for g,v in first['coordinates'].items())):
        raise ValueError('The two draws must change the sampled coordinates on the same fields')
    failures = [f"offset {r['draw']} vs {k} ({policy})" for r in draws
                for policy,key in [('native','changes'),('matched','matched')] for k in spec['admit'][policy]
                if r[key][k]['delta']['dice']<=0]
    reason = ('Nonpositive Dice differences at '+', '.join(failures)+'.' if failures else
              'Gated 6 + 9 beat gated 6 + 12 and both single blocks twice. The gains over block 6 '
              'persisted at matched training recall. The paired uniform and shuffled controls are missing.')
    return dict(parent=parent,area=q['area'],search=q['search'],region=q['region'],fields=q['fields'],
                policy=identity,decision=digest(decision),interpretation=digest(item),prior=item['hypotheses'],
                draws=draws,eligible=not failures,reason=reason,fits=0 if failures else spec['max_fits'])


def validate_plan(v):
    queries = v['queries']
    if (len(queries)!=2 or len({' '.join(k.lower().split()) for k in queries})!=2
            or not all(matrix_research.public_query(k) for k in queries)
            or any(not v[k].strip() for k in ('question','explanation','alternative','risk'))):
        raise ValueError('Two distinct public searches and competing explanations required')


def validate(v,ids,abstracts):
    rows = v['screening']
    included = {r['id'] for r in rows if r['status']=='included'}
    if (len(rows)!=len(ids) or {r['id'] for r in rows}!=set(ids)
            or any(r['status'] not in ('included','background','excluded') or not r['reason'].strip() for r in rows)
            or not included<=set(abstracts)<=set(ids) or set(v['sources'])-included
            or len(set(v['sources']))!=len(v['sources']) or v['action'] not in ('compare','defer')
            or any(not v[k].strip() for k in ('finding','limitation','reason','prediction','control','reject_if'))):
        raise ValueError('Incomplete literature screening or unsupported citation')
    if v['action']=='compare' and (not ids or v['fit']!='exact' or v['data']!='available'):
        raise ValueError('An exact, available and screened comparison is required')


def search_receipts(folder,item,review,limit):
    """Check the requests, the two bibliography receipts and the exact proposal they served."""
    h = item['hypotheses']
    queries = read(folder/'queries.json')
    if len(queries)!=2 or len(queries)!=len(h['queries']):
        raise ValueError('Incomplete Valency search pair')
    records = [read(folder/(slug(x['id'])+'.json')) for x in queries]
    if review['searches']!=[digest(r) for r in records]:
        raise ValueError('Changed search receipts')
    ids = {}
    for i,(r,text,request) in enumerate(zip(records,h['queries'],queries,strict=True),1):
        args = dict(query=text,sources=['pubmed','arxiv','biorxiv'],limit=limit)
        if (request!=dict(id='search-'+str(i),tool='semantic_search_papers',arguments=args)
                or r['server']!='valency' or r['plan']!=digest(item) or r['query']!=request
                or len(r['papers'])>args['limit'] or not r['response_digest']):
            raise ValueError('Unbound public search')
        for p in r['papers']:
            if ids.setdefault(p['id'],p['source'])!=p['source']:
                raise ValueError('Ambiguous literature identifier')
    return ids


def authority(root,parent):
    q = question(root,parent)
    folder = root/LANE/slug(parent)
    screen,item,review = (read(folder/(k+'.json')) for k in ('screening','proposal','review'))
    v,h = review['review'],item['hypotheses']
    if (not q['eligible'] or screen['question']!=q or item['screening']!=digest(screen)
            or item['response_digest']!=digest(h) or review['proposal']!=digest(item)
            or review['response_digest']!=digest(v)):
        raise ValueError('Unbound paired control investigation')
    validate_plan(h)
    spec,_ = rules(root)
    ids = search_receipts(folder,item,review,spec['review']['hits_per_search'])
    validate(v,ids,review['abstracts'])
    return q,review


def design(root,parent,source_trial):
    policy,identity = rules(root)
    q,review = authority(root,parent)
    if review['review']['action']!='compare' or source_trial not in {r['trial'] for r in q['draws']}:
        raise ValueError('No authority for this control or draw')
    prior = read(PUBLIC/slug(source_trial)/'design.json')
    return dict(operator='secondary-fusion',proposal=slug('controls-'+source_trial),reviewed=parent,
                source_trial=source_trial,cycle=root.name,area=q['area'],search=q['search'],study=prior['study'],
                parent=prior['parent'],seed_offset=prior['seed_offset'],policy=identity,assignment=digest(review),
                primary=policy['primary'],reference=policy['reference'],control=policy['control'],arms=policy['arms'],
                required=policy['required'],matched=policy['matched'],region=q['region'],fields=q['fields'],
                limits=dict(policy['limits'],max_fits=q['fits']//len(q['draws'])))
