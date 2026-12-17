"""Authorize independent paired training draws from a signed completed site control."""
from statistics import mean

import numpy as np
from scipy.stats import t

from . import comparisons, specificity_cycle, specificity_design, specificity_trial
from .data import GROUPS, MARKED
from .five_trial import key
from .trial_control import PUBLIC, digest, read, slug, source


KIND = 'paired-objective-replication'


def rules(root):
    plan = read(root/'plan.json')
    p = plan['policy']
    if (root.name != plan['id'] or len(plan['seeds']) != 1 or p['kind'] != KIND
            or p['scope'] != 'fixed-exploratory' or p['request'] != 'specificity'
            or p['primary'] != 'longest_omission_nm' or p['primary_grid'] != 'overlap'
            or p['grids'] != ['original', 'overlap'] or p['stream'] != 'PCG64'
            or p['candidate'] != 'centerline' or p['control'] != 'foreground'
            or p['untreated'] != 'unchanged' or p['reference'] != 'ordinary'
            or type(p['draws']) is not int or p['draws'] < 3 or not 0 < p['confidence'] < 1
            or not 0 < p['max_parallel_draws'] <= plan['limits']['active_trials']
            or p['draws'] * len(GROUPS) * 4 > plan['limits']['additional_fits']):
        raise ValueError('Invalid paired-draw design or insufficient complete fit reservation')
    return plan, digest(dict(plan=plan, protocol=source(root/'protocol.md')))


def draws(plan, registration):
    """Spawn independent sample, initialization and support streams before any new outcome."""
    policy = plan['policy']
    entropy = digest(dict(namespace=policy['seed_namespace'], registration=registration, policy=policy))
    streams = np.random.SeedSequence(int(entropy, 16)).spawn(3)
    values = {}
    for label, stream in zip(('offset','initialization','foreground'), streams, strict=True):
        generator = np.random.Generator(np.random.PCG64(stream))
        values[label] = generator.integers(1, np.iinfo(np.int32).max-max(int(f[1:]) for f in MARKED),
                                            size=policy['draws']).tolist()
    schedule = [dict(zip(values, row, strict=True)) for row in zip(*values.values(), strict=True)]
    seeds = [offset+int(f[1:]) for d in schedule for offset in (d['offset'],d['foreground']) for f in MARKED]
    seeds.extend(d['initialization'] for d in schedule)
    excluded = {a+b for a in (0,10000) for b in (0,*(int(f[1:]) for f in MARKED))}
    if len(set(seeds)) != len(seeds) or set(seeds) & excluded:
        raise ValueError('Overlapping training random streams')
    return schedule


def contrast(fields, grid, comparator):
    names = [key(arm,grid) for arm in (comparator,'centerline')]
    scores = [{f:v['metrics'][name]['whole'] for f,v in fields.items()} for name in names]
    return comparisons.compare(*scores, GROUPS)


def screen(root):
    plan, policy = rules(root)
    parent = slug(plan['seeds'][0])
    reg, result = (read(PUBLIC/parent/(n+'.json')) for n in ('registration','results'))
    original = reg['design']
    implementation = slug(original['implementation'])
    predecessor = root.parent/slug(plan['policy']['predecessor'])
    report = read(predecessor/'specificity'/implementation/'report.json')
    outcome, review = result['results'], report['review']
    if (original['cycle'] != predecessor.name or original['operator'] != 'site-control'
            or original['factor'] != 'head' or original['proposal'] != parent
            or original['recipe']['activation'] != 'tanh' or original['search'] != 'all'
            or reg['protocol'] != source(PUBLIC/parent/'protocol.md')
            or reg['design'] != read(PUBLIC/parent/'design.json')
            or report['registration'] != result['registration'] or result['registration'] != digest(reg)
            or report['outcome'] != result['result_digest'] or result['result_digest'] != digest(outcome)
            or digest(review) != report['response_digest']
            or report['packet'] != digest(specificity_cycle.evidence(reg, outcome))
            or set(outcome['fields']) != set(MARKED)):
        raise ValueError('Unbound site result, recorded proposal or investigator')
    proof = {}
    for grid in plan['policy']['grids']:
        scores = contrast(outcome['fields'], grid, 'foreground')
        lengths = specificity_trial.omissions(outcome['fields'], grid)
        original_scores = outcome['comparisons' if grid == 'overlap' else 'original_grid'][key('centerline',grid)]
        if (lengths != outcome['omissions'][grid] or original_scores['estimate']['delta']['dice'] != -scores['delta']['dice']
                or scores['candidate'] != original_scores['estimate']['parent']):
            raise ValueError('Changed field pairing, omission direction or region weights')
        proof[grid] = dict(scores=scores, omissions=lengths)
    favorable = proof['overlap']['scores']['delta']['dice'] > 0 and proof['overlap']['omissions']['region_mean'] < 0
    eligible = favorable and review['action'] == 'propose'
    return dict(parent=parent, implementation=implementation, registration=digest(reg), outcome=digest(outcome),
                report=digest(report), policy=policy, eligible=eligible, favorable=favorable,
                findings=proof, request=review, schedule=draws(plan,digest(reg)),
                fits=plan['policy']['draws']*len(GROUPS)*4)


def authority(root):
    question = screen(root)
    folder = root/'review'
    record, proposal, decision = (read(folder/(k+'.json')) for k in ('screening','proposal','review'))
    if (not question['eligible'] or record['question'] != question or proposal['screening'] != digest(record)
            or digest(proposal['hypotheses']) != proposal['response_digest']
            or decision['proposal'] != digest(proposal) or decision['response_digest'] != digest(decision['review'])):
        raise ValueError('Changed paired-draw review')
    queries = read(folder/'queries.json')
    searches = [read(folder/(slug(q['id'])+'.json')) for q in queries]
    if (len(searches) != 2 or [v['query'] for v in searches] != queries
            or [q['arguments']['query'] for q in queries] != proposal['hypotheses']['queries']
            or [digest(v) for v in searches] != decision['searches']
            or any(v['server'] != 'valency' or v['plan'] != digest(proposal) for v in searches)):
        raise ValueError('Unbound articles')
    rows = {p['id']:p for search in searches for p in search['papers']}
    v = decision['review']
    if (len(v['screening']) != len(rows) or {x['id'] for x in v['screening']} != set(rows)
            or set(v['sources']) - {x['id'] for x in v['screening'] if x['status'] == 'included'}
            or v['action'] == 'compare' and (v['fit'] != 'exact' or v['data'] != 'available')):
        raise ValueError('Unscreened evidence or different study question')
    return question, decision


def design(root, index):
    plan, _ = rules(root)
    question, decision = authority(root)
    if decision['review']['action'] != 'compare' or not 1 <= index <= len(question['schedule']):
        raise ValueError('Unapproved paired draw')
    parent = read(PUBLIC/question['parent']/'design.json')
    draw = question['schedule'][index-1]
    return dict(operator='paired-draw', proposal=slug(f"{root.name}-{index}"), cycle=root.name,
                source_trial=question['parent'], policy=question['policy'], report=question['report'],
                assignment=digest(decision), area=parent['area'], study=parent['study'], search='all',
                parent=parent['parent'], implementation=parent['implementation'], factor=parent['factor'],
                draw=draw, index=index, schedule=digest(question['schedule']), seed_offset=draw['offset'],
                recipe=parent['recipe'], revision=parent['revision'], primary='centerline', control='foreground',
                required=['archive','unchanged','foreground'], arms=['unchanged','centerline','foreground'],
                reference='ordinary', grids=plan['policy']['grids'],
                limits=dict(plan['per_draw'],max_fits=4*len(GROUPS)))


def interval(values, confidence, *, lower_better=False):
    """Conditional on these images. The unit of uncertainty is the paired training draw."""
    values = list(values)
    if len(values) < 3 or not all(x is not None and np.isfinite(x) for x in values):
        raise ValueError('Incomplete or nonfinite draw effects')
    estimate = mean(values)
    radius = float(t.ppf((1+confidence)/2,len(values)-1)*np.std(values,ddof=1)/np.sqrt(len(values)))
    low, high = estimate-radius, estimate+radius
    adverse = estimate >= 0 if lower_better else estimate <= 0
    supported = high < 0 if lower_better else low > 0
    return dict(draws=values, mean=estimate, confidence=confidence, low=low, high=high,
                conclusion='reject' if adverse else 'supported' if supported else 'inconclusive')


def summarize(root):
    plan, _ = rules(root)
    n, confidence = plan['policy']['draws'], plan['policy']['confidence']
    rows, receipts = [], []
    for i in range(1, n+1):
        d = design(root,i)
        folder = PUBLIC/d['proposal']
        reg, release = (read(folder/(k+'.json')) for k in ('registration','results'))
        r = release['results']
        if (reg['design'] != d or digest(reg) != release['registration'] or digest(r) != release['result_digest']
                or reg['protocol'] != source(folder/'protocol.md') or r['draw'] != d['draw']
                or set(r['pairs']) != set(GROUPS) or set(r['fields']) != set(MARKED)
                or any(pair['draw'] != d['draw'] for pair in r['pairs'].values())):
            raise ValueError('Incomplete or changed paired draw')
        receipts.append(dict(trial=d['proposal'], registration=digest(reg), outcome=digest(r)))
        row = {}
        for grid in d['grids']:
            effects = contrast(r['fields'],grid,'foreground')
            comparison = r['comparisons' if grid == 'overlap' else 'original_grid'][key('foreground',grid)]
            omissions = specificity_trial.omissions(r['fields'],grid)
            if comparison['estimate'] != effects or r['omissions'][grid] != omissions:
                raise ValueError('Draw summary differs from paired native field records')
            row[grid] = dict(omissions=omissions, dice=effects['delta']['dice'], relative=effects['relative'],
                             metrics=comparison['metrics'], regions={k:v['delta'] for k,v in effects['regions'].items()},
                             untreated=contrast(r['fields'],grid,'unchanged')['delta'],
                             archive=contrast(r['fields'],grid,'archive')['delta'])
        rows.append(row)
    results = {}
    for grid in plan['policy']['grids']:
        g = [v[grid] for v in rows]
        lengths = [x['omissions'] for x in g]
        results[grid] = dict(
            omission=interval((x['region_mean'] for x in lengths), confidence, lower_better=True),
            field_mean=mean(x['field_mean'] for x in lengths),
            dice=interval((x['dice'] for x in g),confidence),
            relative_dice=mean(x['relative'] for x in g),
            regions={region:dict(omission_nm=[x['regions'][region] for x in lengths],
                        without_nm=[x['without'][region] for x in lengths],
                        dice=[x['regions'][region]['dice'] for x in g],
                        recall=[x['regions'][region]['recall'] for x in g]) for region in GROUPS})
    interaction = [v['overlap']['omissions']['region_mean']-v['original']['omissions']['region_mean'] for v in rows]
    return dict(receipts=receipts, draws=rows, estimates=results,
                overlap_minus_original_nm=interval(interaction,confidence,lower_better=True),
                flag_t40=any(all(v > 0 for v in results[grid]['regions']['T40']['omission_nm']) or
                             all(v < 0 for v in results[grid]['regions']['T40']['dice']) for grid in results))
