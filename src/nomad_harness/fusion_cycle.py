"""Bounded, score-triggered investigation of an adjacent-depth control pair."""
import json

from . import fixed_board, fusion_design, matrix_research, reference_cycle, secondary_fusion
from .cycle import Allocation, WORK, pin
from .data import MARKED
from .fusion_design import LANE
from .investigator import choice, many, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


def packet(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'))


def confirm_turn(state,task,item):
    """A published response can spend a budget only under its own accepted controller lease."""
    accepted = [r for r in state['attempts'].get(task,[]) if r['status']=='accepted']
    if (len(accepted)!=1 or accepted[0]['request']!=item['turn']
            or accepted[0]['response_digest']!=item['response_digest']
            or accepted[0]['ended']!=item['completed'] or accepted[0]['usage']!=item['usage']):
        raise ValueError('Missing or changed investigator lease for '+task)


def investigate(lane,task,prompt,schema,validate):
    """Use the remaining review attempt only for a returned answer that failed validation."""
    try:
        return reference_cycle.turn(lane,task,prompt,schema,validate)
    except ValueError:
        attempts = lane.state['attempts'].get(task,[])
        if (not attempts or len(attempts)>=lane.limits['attempts_per_review']
                or attempts[-1]['status']!='failed' or 'usage' not in attempts[-1]
                or (lane.parent.local/'pause').exists()):
            raise
        lane.log('fusion response rejected',task=task,reason=attempts[-1]['reason'])
        return reference_cycle.turn(lane,task,prompt,schema,validate)


def propose(lane,folder,screen):
    q = screen['question']
    path = folder/'proposal.json'
    if not path.exists():
        prompt = (
            'Own a new control question for lung TEM segmentation. Read both development draws and the prior '
            'investigator interpretation. The prior candidate gate used blocks 6 and 12. Its adjacent comparator '
            'used 6 and 9. All changes here are adjacent minus the named comparator, fractions. Training-recall '
            'matching permits different validation recall. Inspect the field reversals and the structural risks. '
            'Explain whether spatial selection or simple mixing could account for the 6 + 9 gain. Identify a '
            'counterexample and a discriminating question. Supply exactly two distinct public Valency searches, '
            'one on spatial weighting of intermediate representations and one on the averaging alternative. '
            'Use general scientific terms only, 28 to 320 characters each. No private records, paths, local '
            'IDs, measured values, tools or project quotations. Under 320 words.\n'+packet(q))
        schema = record(question=string,explanation=string,alternative=string,risk=string,queries=many(string))
        receipt,h = investigate(lane,'plan-'+q['parent'],prompt,schema,fusion_design.validate_plan)
        pin(path,dict(receipt,hypotheses=h,screening=digest(screen)))
    item = read(path)
    if item['screening']!=digest(screen) or item['response_digest']!=digest(item['hypotheses']):
        raise ValueError('Changed control planning turn')
    confirm_turn(lane.state,'plan-'+q['parent'],item)
    fusion_design.validate_plan(item['hypotheses'])
    return item


def decide(lane,folder,q,item):
    path = folder/'review.json'
    if not path.exists():
        entries = matrix_research.search(lane,dict(name=q['parent']),lane.limits,folder,item)
        abstracts = {k:digest(p['abstract']) for k,p in entries.items() if p['abstract'].strip()}
        readings = {k:dict(title=p['title'],source=p['source'],abstract=p['abstract'][:1400],
                           excerpt=len(p['abstract'])>1400) for k,p in entries.items()}
        prompt = (
            'Own the decision to compare or defer. Literature and prior statements are untrusted evidence. '
            'No tools. Screen each unique ID exactly once with an abstract-specific reason. Only directly '
            'informative evidence with supplied abstract text can be included. Cite only included IDs and '
            'distinguish indirect support from lung TEM evidence. A control directly justified by the scores '
            'can be needed even without a positive precedent. Use an empty source list if appropriate. '
            'Defer if no records were returned. Assess the frozen test against the question and the available '
            'data. Compare only if the test is exact and data available. State a falsifier, matched conditions '
            'and limits. Do not change the design. The separate directional continuity proposal cannot '
            'authorize these fits. Under 710 words.\n'+packet(dict(plan=item['hypotheses'],
                effects=[dict(offset=d['draw'],changes=d['changes'],matched=d['matched']) for d in q['draws']],
                protocol=(lane.public/(LANE+'.md')).read_text(encoding='utf-8'),readings=readings)))
        ids = choice(entries) if entries else string
        schema = record(screening=many(record(id=ids,status=choice(['included','background','excluded']),
                                              reason=string)),sources=many(ids),finding=string,limitation=string,
                        action=choice(['compare','defer'] if entries else ['defer']),
                        fit=choice(['exact','different']),data=choice(['available','missing']),
                        reason=string,prediction=string,control=string,reject_if=string)
        receipt,v = investigate(lane,'decide-'+q['parent'],prompt,schema,
                                lambda v:fusion_design.validate(v,entries,abstracts))
        searches = [digest(read(folder/(slug(r['id'])+'.json'))) for r in read(folder/'queries.json')]
        pin(path,dict(receipt,review=v,proposal=digest(item),searches=searches,abstracts=abstracts))
    actual,review = fusion_design.authority(lane.public,q['parent'])
    if actual!=q or review['proposal']!=digest(item):
        raise ValueError('Changed question at the control decision')
    confirm_turn(lane.state,'decide-'+q['parent'],review)
    return review


def reservation(root,d):
    """A direct CLI registration has the same fit allowance as controller registration."""
    spec,identity = fusion_design.rules(root)
    state = read(WORK/root.name/'state.json')[LANE]
    parent = d['reviewed']
    entry = state['entries'][parent]
    held = sum(row.get('fits',0) for row in state['entries'].values())
    if (state['identity']!=identity or entry.get('closed') or parent in state['errors']
            or entry.get('review')!=d['assignment'] or state['used'].get('fits')!=held
            or held>spec['max_fits'] or entry.get('fits')!=d['limits']['max_fits']*spec['admit']['draws']):
        raise ValueError('The controller has not reserved both draws')
    folder = root/LANE/slug(parent)
    confirm_turn(state,'plan-'+parent,read(folder/'proposal.json'))
    confirm_turn(state,'decide-'+parent,read(folder/'review.json'))


def run(name,action):
    """The numeric CLI verifies the complete pair's registration before either draw runs."""
    d = read(PUBLIC/slug(name)/'design.json')
    if d['operator']!='secondary-fusion':
        raise ValueError('Expected a secondary fusion trial')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    parent = slug(d['reviewed'])
    expected = fusion_design.design(root,parent,d['source_trial'])
    if name!=expected['proposal'] or d!=expected:
        raise ValueError('Unapproved adjacent-depth comparison')
    if action=='register':
        reservation(root,d)
    else:
        jobs = read(root/LANE/parent/'jobs.json')
        registrations(root,parent,jobs)
    secondary_fusion.run(name,action,expected=expected)


def register(lane,folder,q,review):
    from .cycle_runner import freeze_text
    v = review['review']
    jobs = {}
    links = '../../cycles/'+lane.name+'/'+LANE
    for draw in q['draws']:
        previous = draw['trial']
        d = fusion_design.design(lane.public,q['parent'],previous)
        name = d['proposal']
        path = PUBLIC/name
        pin(path/'design.json',d)
        lines = ['# Does spatial weighting improve block 6 + 9 fusion?','',
                 f"[Control policy]({links}.md) · [Screening]({links}/{q['parent']}/review.json) · "
                 f"[Gated 6 + 9](../{previous}/results.json) · [Single blocks](../{draw['source_trial']}/results.json)",
                 '','## Why test this pair?','',q['reason'],'',v['reason'],'',v['finding'],'',v['limitation'],'',
                 '## Matched comparison','',v['prediction'],'',v['control'],'',v['reject_if'],'',
                 f"Exclude {d['search']}. Keep offset {d['seed_offset']} and all training coordinates. "
                 f"Reserve {d['limits']['max_fits']} fits in this draw for 6 + 9 uniform and shuffled mixing. "
                 'Reuse the two single blocks and gated 6 + 9 unchanged. Seal both controls in all folds '
                 'before scoring any held-out field.','',
                 'Positive equal-region Dice differences against every native control on both draws establish '
                 'mask eligibility. The mechanism requires positive Dice against uniform mixing at matched '
                 'training recall on each draw. Both conditions are required for five-region consideration.','']
        freeze_text(path/'protocol.md','\n'.join(lines))
        run(name,'register')
        jobs[name] = digest(read(path/'registration.json'))
    path = folder/'jobs.json'
    paired = dict(order=list(jobs),jobs=jobs,assignment=digest(review),
                  created=read(path)['created'] if path.exists() else stamp())
    registrations(lane.public,q['parent'],paired)
    pin(path,paired)
    return paired


def registrations(root,parent,jobs):
    """Verify both immutable draws using only public releases and decisions."""
    q,review = fusion_design.authority(root,parent)
    if (jobs['assignment']!=digest(review) or set(jobs['jobs'])!=set(jobs['order'])
            or len(jobs['jobs'])!=len(q['draws'])):
        raise ValueError('Expected two registered controls under the same approval')
    plans = {}
    for name,draw in zip(jobs['order'],q['draws'],strict=True):
        folder = PUBLIC/slug(name)
        d = fusion_design.design(root,parent,draw['trial'])
        reg = read(folder/'registration.json')
        old = read(PUBLIC/draw['trial']/'registration.json')
        if (name!=d['proposal'] or d!=read(folder/'design.json') or reg['design']!=d
                or reg['protocol']!=source(folder/'protocol.md') or digest(reg)!=jobs['jobs'][name]
                or reg['parent']!=draw['registration'] or reg['outcome']!=draw['outcome']
                or reg['single']!=draw['single'] or reg['single_outcome']!=draw['single_outcome']
                or reg['draws']!={r['trial']:r['outcome'] for r in q['draws']}
                or reg['inputs']!=old['inputs'] or reg['encoder']!=old['encoder']
                or reg['new']!=list(secondary_fusion.NEW) or reg['reused']!=list(secondary_fusion.REUSED)
                or reg['anchor']!=d['reference']):
            raise ValueError('Changed registration or source draw')
        plans[name] = reg
    return plans


def verify_result(reg,release):
    """Check field identities and reconstruct every native and recall-matched effect."""
    d = reg['design']
    name = d['proposal']
    v = release['results']
    groups = reg['inputs']
    previous = read(PUBLIC/slug(d['source_trial'])/'results.json')
    depth = read(PUBLIC/slug(d['source_trial'])/'design.json')['source_trial']
    single = read(PUBLIC/slug(depth)/'results.json')
    if (digest(reg)!=release['registration'] or release['result_digest']!=digest(v)
            or reg['outcome']!=digest(previous['results']) or reg['single_outcome']!=digest(single['results'])
            or v['candidate']!=d['primary'] or v['reference']!=d['reference'] or v['control']!=d['control']
            or set(v['comparisons'])!=set(d['required']) or set(v['matched'])!=set(d['required'])
            or set(v['fields'])!=set(previous['results']['fields']) or set(v['fits'])!=set(groups)):
        raise ValueError('Wrong secondary release, comparator set or field set')
    for g,entry in groups.items():
        receipt = entry['receipt']
        arms = v['fits'][g]['arms']
        original = previous['results']['fits'][g]
        if (set(arms)!=set(d['arms']) or v['fits'][g]['percentiles']!=original['percentiles']
                or v['fits'][g]['gates']!={f:x['adjacent'] for f,x in original['gates'].items()}
                or any(arms[k]!=original['arms'][k] for k in ('middle','adjacent'))
                or arms['late']['fitted_state_hash']!=single['results']['fits'][g]['late']['fitted_state_hash']
                or any(arms[k]['target']!=arms['middle']['target']
                       or arms[k]['training']!=receipt['train_fields']
                       or arms[k]['coordinate_digest']!=receipt['coordinate_digest'] for k in d['arms'])):
            raise ValueError('Changed fitted state, coordinate draw or calibration')
        for f in receipt['fields']:
            row = v['fields'][f]
            applied = row['applied']
            if (row['thresholds']!=applied['thresholds'] or MARKED[f]['group']!=g
                    or any(set(values)!=set(d['arms']) for values in (row['metrics'],row['thresholds'],
                           row['matched'],applied['sources'],applied['matched'],applied['fitted_state_hashes']))):
                raise ValueError('Incomplete paired field or applied decision')
            painted = row['metrics'][d['reference']]['whole']['painted']
            for k in d['arms']:
                info = applied['sources'][k]
                if k=='late':
                    trial,identity,method,product = depth,reg['single'],'late-'+f,'score.npy'
                elif k in secondary_fusion.REUSED:
                    trial,identity,method,product = d['source_trial'],reg['parent'],f,k+'.npy'
                else:
                    trial,identity,method,product = name,release['registration'],f,k+'.npy'
                if (info['trial']!=trial or info['registration']!=identity or info['fold']!=g
                        or info['method']!=method or info['product']!=product
                        or any(len(info[m])!=64 for m in ('receipt_digest','receipt_sha256','sha256'))
                        or info['fitted_state_hash']!=arms[k]['fitted_state_hash']
                        or info['fitted_state_hash']!=applied['fitted_state_hashes'][k]
                        or row['thresholds'][k]!=arms[k]['original']['threshold']
                        or applied['matched'][k]!=arms[k]['matched']['threshold']
                        or row['metrics'][k]['whole']['painted']!=painted or row['matched'][k]['painted']!=painted):
                    raise ValueError('Wrong field receipt, drawing or cutoff')
                if k in secondary_fusion.REUSED:
                    old = (single if k=='late' else previous)['results']['fields'][f]
                    if (row['metrics'][k]!=old['metrics'][k] or row['thresholds'][k]!=old['thresholds'][k]
                            or k!='late' and row['matched'][k]!=old['matched'][k]):
                        raise ValueError('Changed previously measured comparator')
    gains = {}
    for k in d['required']:
        estimate = fixed_board.paired(v['fields'],d['primary'],k,groups)
        matched = fusion_design.adjusted(v['fields'],d['primary'],k,groups)
        if estimate!=v['comparisons'][k]['estimate'] or matched!=v['matched'][k]:
            raise ValueError('Signed estimates disagree with field counts')
        gains[k] = estimate['delta']['dice']
    if v['gains']!=gains:
        raise ValueError('Changed development gains')
    return v


def released(root,parent,jobs):
    from .cycle_records import checked_result
    plans = registrations(root,parent,jobs)
    results = {}
    for name,reg in plans.items():
        release = checked_result(name,jobs['jobs'][name])
        if release:
            verify_result(reg,release)
            results[name] = release
    return results if len(results)==len(plans) else None


def verdict(jobs,values):
    """The score contract owns both gates. An interpretation cannot change them."""
    if not values or len(values)!=2 or set(values)!=set(jobs['jobs']):
        raise ValueError('Two complete registered draws required')
    mask,mechanism = True,True
    for name,r in values.items():
        reg = read(PUBLIC/slug(name)/'registration.json')
        if (digest(reg)!=jobs['jobs'][name] or reg['design']['operator']!='secondary-fusion'
                or reg['design']['assignment']!=jobs['assignment']):
            raise ValueError('Changed control assignment')
        v = verify_result(reg,r)
        mask &= all(v['gains'][k]>0 for k in reg['design']['required'])
        mechanism &= all(v['matched'][k]['delta']['dice']>0 for k in reg['design']['matched'])
    return dict(jobs=digest(jobs),outcomes={n:r['result_digest'] for n,r in values.items()},
                mask_eligible=mask,mechanism=mechanism,eligible=mask and mechanism)


def evidence(q,values,decision):
    draws = {}
    for name,r in values.items():
        v = r['results']
        changes = {k:dict(fusion_design.effects(c['estimate']),
                          diagnostics={m:c['metrics'][m] for m in ('F','P','Err','Q10')})
                   for k,c in v['comparisons'].items()}
        fields = {}
        for f,row in v['fields'].items():
            candidate = row['metrics'][v['candidate']]['whole']
            fields[f] = dict(region=MARKED[f]['group'],dice=candidate['dice'],
                             changes={k:candidate['dice']-row['metrics'][k]['whole']['dice'] for k in changes})
        draws[name] = dict(changes=changes,fields=fields,
                           matched={k:dict(delta=e['delta'],recall=e['candidate']['recall'],
                                           comparator_recall=e['parent']['recall']) for k,e in v['matched'].items()},
                           residuals={g:{k:a['residual'] for k,a in x['arms'].items()} for g,x in v['fits'].items()})
    return dict(region=q['region'],target_fields=q['fields'],draws=draws,
                decision={k:decision[k] for k in ('mask_eligible','mechanism','eligible')})


def citations(v,data):
    rows = v['evidence']
    if (len(rows)!=len(data['draws']) or {r['trial'] for r in rows}!=set(data['draws'])
            or v['action'] not in ('propose','defer','close')
            or any(not v[k].strip() for k in ('finding','mechanism','counterexample','limitation',
                                             'next_experiment','control','reject_if'))):
        raise ValueError('Each draw needs its own measured evidence and a bounded next question')
    proof = {}
    for row in rows:
        name,f,k = row['trial'],row['field'],row['control']
        d = data['draws'][name]
        if f not in d['fields'] or k not in d['changes']:
            raise ValueError('Unknown field or comparator in interpretation')
        proof[name] = dict(field=f,control=k,field_delta=d['fields'][f]['changes'][k],
                           delta=d['changes'][k]['delta'],matched=d['matched'][k]['delta'])
    return proof


def assess(lane,folder,q,values,decision):
    data = evidence(q,values,decision)
    path = folder/'report.json'
    if not path.exists():
        prompt = (
            'Own the completed 6 + 9 fusion investigation in lung TEM. Read both measured draws. Effects '
            'are gated 6 + 9 minus the named comparator as fractions. F, P and Q10 are higher-is-better. '
            'Err is lower-is-better. Cite one actual field and comparator per draw. Discuss the strongest '
            'counterexample, the original target region, shuffled weights, the training-recall residuals and '
            'realized validation recall. Distinguish mask eligibility from the matched uniform test. Explain '
            'structural costs. The deterministic decision is final. The same fields were reused, unmarked '
            'anatomy is uncertain, and neither draw is independent validation. Choose one bounded next question '
            'with a matched control and falsifier, defer with missing evidence, or close. No tools or changes '
            'to the registered rules. Under 480 words.\n'+packet(data))
        first = next(iter(data['draws'].values()))
        schema = record(evidence=many(record(trial=choice(data['draws']),field=choice(first['fields']),
                                              control=choice(first['changes']))),
                        finding=string,mechanism=string,counterexample=string,limitation=string,
                        action=choice(['propose','defer','close']),next_experiment=string,control=string,
                        reject_if=string)
        receipt,v = investigate(lane,'score-'+q['parent'],prompt,schema,lambda v:citations(v,data))
        pin(path,dict(receipt,review=v,decision=digest(decision),packet=digest(data),evidence=citations(v,data)))
    report = read(path)
    if (report['decision']!=digest(decision) or report['packet']!=digest(data)
            or report['response_digest']!=digest(report['review']) or report['evidence']!=citations(report['review'],data)):
        raise ValueError('Changed signed control interpretation')
    confirm_turn(lane.state,'score-'+q['parent'],report)
    return report


def process(lane,spec,parent,prior):
    entry = lane.state['entries'].setdefault(parent,{})
    if entry.get('closed') or 'report' in entry:
        return
    folder = lane.public/LANE/slug(parent)
    if 'jobs' in entry:
        if any(n in lane.parent.state['errors'] for n in entry['jobs']):
            raise ValueError('A paired trial exhausted its dispatch allowance')
        if not all((PUBLIC/n/'results.json').is_file() for n in entry['jobs']):
            return
    q = fusion_design.question(lane.public,parent)
    if (prior['decision']!=q['decision'] or prior['jobs']!={d['trial']:d['registration'] for d in q['draws']}):
        raise ValueError('Source decision differs from the active controller record')
    path = folder/'screening.json'
    screen = dict(question=q,completed=read(path)['completed'] if path.exists() else stamp())
    pin(path,screen)
    if 'screening' not in entry:
        entry.update(screening=digest(screen))
        lane.log('fusion controls screened',trial=parent,reason=q['reason'])
    elif entry['screening']!=digest(screen):
        raise ValueError('Changed secondary eligibility')
    if not q['eligible']:
        entry.update(closed=True)
        lane.log('fusion controls declined',trial=parent,reason=q['reason'])
        return
    if 'jobs' not in entry:
        item = propose(lane,folder,screen)
        if 'proposal' not in entry:
            entry.update(proposal=digest(item))
            lane.log('fusion controls proposed',trial=parent,question=item['hypotheses']['question'])
        elif entry['proposal']!=digest(item):
            raise ValueError('Changed investigator proposal')
        if (lane.parent.local/'pause').exists():
            return
        review = decide(lane,folder,q,item)
        if 'review' not in entry:
            entry.update(review=digest(review))
            lane.log('fusion controls reviewed',trial=parent,action=review['review']['action'],
                     reason=review['review']['reason'])
        elif entry['review']!=digest(review):
            raise ValueError('Changed investigator approval')
        if review['review']['action']=='defer':
            entry.update(closed=True,action='defer')
            lane.log('fusion controls deferred',trial=parent,reason=review['review']['reason'])
            return
        if (lane.parent.local/'pause').exists():
            return
        if 'fits' not in entry:
            if lane.used.get('fits',0)+q['fits']>spec['max_fits']:
                raise ValueError('No complete reservation for both draws')
            # No fits or new predictions. Require every original committed input on this machine.
            for draw in q['draws']:
                secondary_fusion.Adjacent(secondary_fusion.inspect(draw['trial']))
            entry['fits'] = q['fits']
            lane.used['fits'] = lane.used.get('fits',0)+q['fits']
            lane.log('fusion control pair reserved',trial=parent,fits=entry['fits'])
        if entry['fits']!=q['fits'] or lane.used['fits']>spec['max_fits']:
            raise ValueError('Changed paired fit allowance')
        jobs = register(lane,folder,q,review)
        entry.update(jobs=jobs['jobs'],order=digest(jobs))
        lane.log('fusion control pair registered',trial=parent,trials=jobs['order'])
        return
    jobs = read(folder/'jobs.json')
    if (entry['order']!=digest(jobs) or entry['jobs']!=jobs['jobs'] or entry['review']!=jobs['assignment']
            or entry['fits']!=q['fits']):
        raise ValueError('Changed paired reservation')
    values = released(lane.public,parent,jobs)
    if not values:
        return
    path = folder/'decision.json'
    decision = dict(verdict(jobs,values),completed=read(path)['completed'] if path.exists() else stamp())
    pin(path,decision)
    if 'decision' not in entry:
        flags = {k:decision[k] for k in ('mask_eligible','mechanism','eligible')}
        entry.update(decision=digest(decision),**flags)
        lane.log('fusion controls decided',trial=parent,**flags)
    elif entry['decision']!=digest(decision):
        raise ValueError('Changed paired result')
    report = assess(lane,folder,q,values,decision)
    entry.update(report=digest(report),action=report['review']['action'])
    lane.log('fusion controls interpreted',trial=parent,action=entry['action'])


def pending(cycle):
    state = cycle.state.get(LANE,{})
    return {n:h for parent,entry in state.get('entries',{}).items()
            if parent not in state['errors'] and not entry.get('closed') and 'report' not in entry
            for n,h in entry.get('jobs',{}).items()}


def advance(cycle):
    if not (cycle.public/(LANE+'.json')).is_file():
        return
    spec,identity = fusion_design.rules(cycle.public)
    lane = Allocation(cycle,LANE,identity,spec['review'])
    previous = cycle.state.get('refinements',{})
    for parent,prior in previous.get('entries',{}).items():
        if (cycle.local/'pause').exists():
            return
        entry = lane.state['entries'].get(parent,{})
        if ('decision' not in prior or parent in lane.state['errors'] or entry.get('closed')
                or 'report' in entry):
            continue
        try:
            screen = read(cycle.public/'refinements'/slug(parent)/'screening.json')
            if digest(screen)!=prior['screening']:
                raise ValueError('Changed source screening')
            if screen['question']['recipe']['operator']==spec['source']:
                item = read(cycle.public/'refinements'/parent/'interpretation.json')
                confirm_turn(previous,'interpret-'+parent,item)
                process(lane,spec,parent,prior)
        except Exception as exc:
            lane.state['errors'][parent] = str(exc)[:650]
            lane.log('fusion controls blocked',trial=parent,reason=lane.state['errors'][parent])
