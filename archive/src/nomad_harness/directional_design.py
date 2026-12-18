"""Qualify one signed localization hypothesis using both original coordinate draws."""
from . import directional_filter, directional_sources, fusion_cycle, fusion_design
from .data import MARKED
from .trial_control import PUBLIC, digest, read, slug, source


KIND = 'directional-continuity'


def rules(root):
    plan = read(root/'plan.json')
    policy, budget = plan['policy'], plan['comparison']
    if (plan['id'] != root.name or policy['kind'] != KIND or policy['scope'] != 'development'
            or len(plan['seeds']) != 2 or len(set(plan['seeds'])) != 2
            or policy['admit'] != 'signed-proposal-after-failed-fusion-controls'
            or (policy['reference'], policy['secondary']) != directional_sources.ARMS
            or [policy['primary'], *policy['controls']] != list(directional_filter.ARMS)
            or policy['radii_nm'] != list(directional_filter.SCALES_NM)
            or policy['threshold'] != 'frozen-middle' or policy['target'] != 1/2
            or policy['strengths'] != [1/2, 1] or budget['max_fits'] != 0
            or any(type(n) is not int or n < 1 for k,n in budget.items() if k != 'max_fits')):
        raise ValueError('The complete directional test and both original references must be registered')
    return plan


def screen(root):
    """Reconstruct prior decisions rather than considering any new spatial output."""
    plan = rules(root)
    p = plan['policy']
    prior, parent = root.parent/slug(p['predecessor']), slug(p['request'])
    paired, _ = fusion_design.authority(prior, parent)
    assignment = prior/'refinements'/parent
    folder = assignment/'followup'
    investigation = read(assignment/'interpretation.json')
    signed = read(folder/'review.json')
    proposal = signed['review']
    limits = read(prior/'refinements.json')['review']
    papers = fusion_design.search_receipts(folder, investigation, signed, limits['hits_per_search'])
    included = {r['id'] for r in proposal['screening'] if r['status'] == 'included'}
    if (signed['response_digest'] != digest(proposal) or signed['interpretation'] != paired['interpretation']
            or set(papers) != {r['id'] for r in proposal['screening']}
            or len(papers) != len(proposal['screening']) or set(proposal['sources'])-included
            or proposal['action'] == 'propose' and not proposal['sources']
            or [d['trial'] for d in paired['draws']] != plan['seeds']
            or paired['region'] != p['guard_region']):
        raise ValueError('Unbound or incomplete follow-up proposal')
    control = prior/fusion_design.LANE/parent
    jobs, decision, report = (read(control/(k+'.json')) for k in ('jobs','decision','report'))
    results = fusion_cycle.released(prior, parent, jobs)
    scores = fusion_cycle.verdict(jobs, results)
    data = fusion_cycle.evidence(paired, results, decision)
    if (decision != dict(scores,completed=decision['completed']) or report['decision'] != digest(decision)
            or report['response_digest'] != digest(report['review']) or report['packet'] != digest(data)
            or report['evidence'] != fusion_cycle.citations(report['review'], data)):
        raise ValueError('Changed control evidence or signed review')
    guard = sorted(f for f,m in MARKED.items() if m['group'] == p['guard_region'])
    if not guard or p['guard_region'] == paired['search']:
        raise ValueError('No matched guard region')
    return dict(eligible=proposal['action']=='propose' and not scores['eligible'],
                plan=digest(plan), protocol=source(root/'protocol.md'), request=digest(signed),
                parent=parent, proposal=proposal, area=paired['area'], search=paired['search'],
                guard=guard, controls=scores, report=digest(report), interpretation=report['review'],
                draws=[{k:d[k] for k in ('trial','draw','registration','outcome')} for d in paired['draws']])


def validate(v):
    if (any(not t.strip() for t in v.values() if isinstance(t,str))
            or v['action'] not in ('compare','defer')
            or v['action'] == 'compare' and (v['fit'] != 'exact' or v['data'] != 'available')):
        raise ValueError('Admission requires the original question and every frozen input')


def authority(root):
    q = screen(root)
    original, decision = (read(root/(k+'.json')) for k in ('screening','assignment'))
    validate(decision['review'])
    if (not q['eligible'] or original['question'] != q or digest(original) != decision['screening']
            or digest(decision['review']) != decision['response_digest']):
        raise ValueError('Missing signed assessment of directional comparison')
    return q, decision


def design(root):
    q, assignment = authority(root)
    return bind(root,q,assignment)


def bind(root,q,assignment):
    """Project an already-verified public assignment into one zero-fit registration."""
    plan = rules(root)
    p = plan['policy']
    if assignment['review']['action'] != 'compare':
        raise ValueError('The assigned investigator deferred this comparison')
    seeds = plan['seeds']
    original = read(PUBLIC/slug(seeds[0])/'design.json')
    return dict(proposal=slug(p['trial']), area=q['area'], cycle=root.name, operator=KIND,
                study=original['study'], search=q['search'], seed_offset=original['seed_offset'],
                source_trial=seeds[0], draws=q['draws'], assignment=digest(assignment),
                policy=p, arms=[*directional_sources.ARMS,*directional_filter.ARMS],
                primary=p['primary'], reference=p['reference'], guard=q['guard'], limits=plan['comparison'])
