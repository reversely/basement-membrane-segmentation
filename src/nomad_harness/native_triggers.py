"""Phase 5 B and D eligibility from a single private development search."""
import gzip
import io
import json
from fractions import Fraction
from math import isfinite
from statistics import mean

import numpy as np

from . import controls as invariants
from . import losses as calibrated
from . import map_evidence, mechanisms as geometry
from .comparisons import compare
from .data import GROUPS, MANIFEST, MARKED
from .finalist import _fold
from .fixed_board import counts
from .ledger import canonical, digest_bytes
from .research import digest


AREAS = tuple(map(str, geometry.FRACTIONS))
NATIVE = {'W', 'W+E', 'L'}
WIDE = {'W', 'W+E'}
ENCODER = {'E', 'W+E'}
ROUTES = ('high_bend_P', 'low_overlap_P', 'shifted_P')


def _partition(search, reports, *extras):
    if search not in GROUPS:
        raise ValueError('Unknown private search')
    groups = {g: sorted(f for f, v in MARKED.items() if v['group'] == g) for g in GROUPS if g != search}
    for report in reports:
        if report['search'] != search or sorted(report['fields']) != sorted(groups):
            raise ValueError('Foreign search or incomplete development regions')
        if any(sorted(report['fields'][g]) != fields for g, fields in groups.items()):
            raise ValueError('Missing or foreign development field')
    for extra in extras:
        if extra and not set(extra) <= {f for fields in groups.values() for f in fields}:
            raise ValueError('Foreign diagnostic field')
    return groups


def audit_native(field, image, archives):
    """Check original pixels and the actual two raw maps supplied by the evaluator."""
    expected = tuple(MANIFEST['shape_yx'])
    identity = digest_bytes(image.tobytes())
    failures = []
    if (image.shape != expected or image.dtype != np.uint8
            or identity != MARKED[field]['image']['sha256_uint8_c_order']):
        failures.append('Original image provenance failed')
    scores = {}
    for method in ('L', 'W'):
        data = archives[method]
        with np.load(io.BytesIO(data), allow_pickle=False) as z:
            score = z[field]
        scores[method] = digest_bytes(data)
        if (score.shape != expected or score.dtype != np.float32
                or not np.isfinite(score).all() or np.ptp(score) == 0):
            failures.append(method + ' map is flat or invalid')
    return dict(field=field, image=identity, scores=scores, failures=failures)


def _site_rows(raw, details, methods):
    """Read only content-verified rank arrays. Preserve the original row and column IDs."""
    if digest_bytes(raw) != details:
        raise ValueError('Changed site evidence')
    if raw.startswith(b'\x1f\x8b'):
        record = json.loads(gzip.decompress(raw))
        data = {k: np.asarray(v) for k, v in record['annotations'].items()}
        for method in methods:
            data.update({method + '_' + k: np.asarray(v) for k, v in record['methods'][method]['ranks'].items()})
    else:
        with np.load(io.BytesIO(raw), allow_pickle=False) as z:
            data = {k: z[k] for k in z.files if not k.endswith('_mask')}
    centres = data['centres']
    strata = data['stratum']
    ids = [f'site:{i}:{j}' for i, j in centres]
    if len(set(ids)) != len(strata) or len(ids) != len(strata):
        raise ValueError('Inconsistent site identities')
    low, high = strata == 'low', strata == 'high'
    if low.sum() != len(ids) // 4 or high.sum() != low.sum():
        raise ValueError('Changed contrast strata')
    ranks = {}
    for method, values in methods.items():
        row = {k: data[method + '_' + k] for k in ('peak', 'extended', 'offset_nm', 'rank', 'reach', 'hit')}
        if (any(v.shape != (len(ids),) or not np.isfinite(v).all() for k, v in row.items() if k != 'reach')
                or np.any(np.abs(row['offset_nm']) > 250) or np.any(row['rank'] < 1)
                or np.any(row['extended'] < row['peak']) or row['reach'].shape != (len(AREAS), len(ids))):
            raise ValueError('Invalid site ranks or diagnostic corridors')
        for i, area in enumerate(AREAS):
            reach = row['peak'] > values[area]['cutoff']
            if (not np.array_equal(row['reach'][i], reach)
                    or (float(reach[low].mean()) if low.any() else None) != values[area]['F']):
                raise ValueError('Different faint-site reach')
        ranks[method] = row
    return dict(ids=ids, low=low, high=high, ranks=ranks, strata=strata, contrast=data['contrast'])


def _decompose(sites, methods, a, b, declared, recall):
    ranks, low = sites['ranks'], sites['low']
    before, after = ranks[b], ranks[a]
    ref = dict(ids=sites['ids'], strata=sites['strata'], contrast100=sites['contrast'])
    def observation(m):
        return (methods[m], ranks[m]['peak'], ranks[m]['extended'], ranks[m]['offset_nm'])
    if geometry.loss_counts(observation(b), observation(a), ref) != declared:
        raise ValueError('Different 2% loss identities or causes')
    results = {}
    lost_hit = before['hit'] & ~after['hit']
    for i, area in enumerate(AREAS):
        old, new = before['reach'][i], after['reach'][i]
        outside = (after['extended'] > methods[a][area]['cutoff']) & (np.abs(after['offset_nm']) > 100)
        persistent = lost_hit & old & ~new
        for name, mask in (('low', low), ('all', slice(None))):
            checks = dict(lost=lost_hit, recovered=lost_hit & new, neither=lost_hit & ~old & ~new,
                          displaced=persistent & outside, rank=persistent & ~outside)
            if {k: int(v[mask].sum()) for k, v in checks.items()} != recall['areas'][area][name]:
                raise ValueError('Calibrated and equal-area site records disagree')
        states = dict(gained=new & ~old, lost=old & ~new, shared=old & new, missed=~old & ~new)
        results[area] = {k: [sites['ids'][j] for j in np.flatnonzero(low & v)] for k, v in states.items()}
    return results


def _validate_field(field, row):
    for values in row['methods'].values():
        counts(values)
        if (values['painted'] != MARKED[field]['drawing']['painted_pixels']
                or (values['eligible'] == 0) != (values['P'] is None)):
            raise ValueError('Incorrect marked tissue or route denominator')
        for area in AREAS:
            v = values[area]
            if (not isfinite(v['cutoff']) or (row['low_sites'] == 0) != (v['F'] is None)
                    or any(x is not None and not 0 <= x <= 1 for x in (v['R'], v['F']))):
                raise ValueError('Invalid area measurement')
        for key in ('P', *ROUTES, 'chord_P'):
            if values[key] is not None and not 0 <= values[key] <= 1:
                raise ValueError('Invalid route measurement')
    for pair, change in row['recall'].items():
        a, b = (row['methods'][m] for m in pair.split(' vs '))
        lost = row['losses'][pair]
        if (any(change[k] != map_evidence.difference(a[k], b[k]) for k in ('dice', 'precision', 'recall'))
                or change['painted_gained'] - change['painted_lost'] != a['intersection'] - b['intersection']
                or lost['lost'] != lost['rank'] + lost['displaced']
                or lost['lost'] != len({s['id'] for s in lost['sites']})
                or lost['lost'] != len(lost['sites'])
                or lost['rank'] != sum(s['cause'] == 'rank' for s in lost['sites'])
                or lost['displaced'] != sum(s['cause'] == 'displacement' for s in lost['sites'])):
            raise ValueError('Different matched losses or mask effects')
        for area in AREAS:
            for name in ('all', 'low'):
                v = change['areas'][area][name]
                if (any(type(n) is not int or n < 0 for n in v.values())
                        or v['lost'] != sum(v[k] for k in ('rank', 'displaced', 'neither', 'recovered'))):
                    raise ValueError('Incomplete loss denominator')


def _routes(search, field, row, record):
    """Consume the evaluator's shared encoder_triggers.observe_routes receipt."""
    for item in (record, record['partition']):
        if digest({k: v for k, v in item.items() if k != 'receipt'}) != item['receipt']:
            raise ValueError('Changed route receipt')
    if ((record['search'], record['fold'], record['field']) != (search, row['fold'], field)
            or record['partition']['field'] != field or not set(record['arms']) <= set(row['methods'])):
        raise ValueError('Foreign route observations')
    groups = []
    for m, arm in record['arms'].items():
        metrics = row['methods'][m]
        if (arm['score'] != row['scores'][m] or arm['counts']['P'] != metrics['eligible']
                or any(arm['observed'][k] != metrics[k] for k in ('P', *ROUTES, 'chord_P'))
                or any(arm[k] is not None and not 0 <= arm[k] <= 1
                       for k in ('middle_recovery', 'chord_recovery'))):
            raise ValueError('Changed route maps or measured subsets')
        groups.append(arm['counts'])
    if not groups or any(v != groups[0] for v in groups):
        raise ValueError('Unmatched reference routes')
    return record


def _causes(records):
    # Exact fractions keep a nonempty tie distinct from an unavailable stratum.
    parts = {f: Fraction(r['rank'], r['rank'] + r['displaced'])
             for f, r in records.items() if r['rank'] + r['displaced']}
    ratio = mean(parts.values()) if parts else None
    families = []
    if ratio is not None:
        if ratio >= Fraction(1, 2):
            families.append('B')
        if ratio <= Fraction(1, 2):
            families.append('D')
    return dict(fields=sorted(parts), rank_fraction=float(ratio) if parts else None,
                displaced_fraction=float(1 - ratio) if parts else None, families=families)


def _region(rows, a, b):
    pair = a + ' vs ' + b
    delta = geometry.regional({f: dict(r['methods'], losses=r['losses']) for f, r in rows.items()}, a, b)
    recall = {f: r['recall'][pair] for f, r in rows.items()}
    loss = calibrated.decide(recall)
    if any(loss[k] != delta[k] for k in ('dice', 'precision', 'recall')):
        raise ValueError('Mismatched calibrated effects')
    central = delta['areas']['0.02']
    improved = delta['dice'] > 0 or (central['R'] is not None and central['R'] > 0)
    rank = _causes({f: r['areas']['0.02']['low'] for f, r in recall.items()})
    faint = _causes({f: r['losses'][pair] for f, r in rows.items()})
    recovery = {}
    for f, row in rows.items():
        arms = row.get('routes', {}).get('arms', {})
        recovery[f] = {k: map_evidence.difference(arms.get(a, {}).get(k), arms.get(b, {}).get(k))
                       for k in ('middle_recovery', 'chord_recovery')}
    delta.update(map_evidence.aggregate(recovery.values()))
    triggers, pending = [], []

    def authorize(trigger, causes):
        for family in causes['families']:
            triggers.append((family, trigger + ('_rank' if family == 'B' else '_displacement')))

    if delta['dice'] > 0 and delta['recall'] < 0:
        authorize('recall', rank)
    route = 'No paired gain with route loss'
    if improved and delta['P'] is None:
        route = 'Unavailable primary routes'
    elif improved and delta['P'] < 0:
        if any(delta[k] is None for k in ROUTES):
            route = 'Missing route subset'
        elif not all(delta[k] < 0 for k in ROUTES):
            route = 'Geometry dependent'
        elif any(delta[k] is None for k in ('middle_recovery', 'chord_recovery', 'chord_P')):
            route = 'Persistent route loss awaiting middle-section and chord checks'
            pending.append('route_recovery')
        else:
            route = 'Persistent route loss'
            triggers.append(('D', 'route_loss'))
            triggers.append(('G', 'route_loss'))
    status = 'No paired gain with faint loss or tie'
    if improved and central['F'] is None:
        status = 'Unavailable faint sites'
    elif improved and central['F'] <= 0:
        areas = [delta['areas'][k]['F'] for k in AREAS]
        if any(pair not in r['areas'] for r in rows.values()):
            pending.append('area_decomposition')
        if None in areas:
            status = 'Missing area comparison'
        elif any(v > 0 for v in areas):
            status = 'Area trade-off'
        elif not faint['fields']:
            status = 'Plateau without lost sites'
        elif 'area_decomposition' in pending:
            status = 'Missing paired area decomposition'
        else:
            status = 'Persistent faint loss'
            authorize('faint', faint)
    return dict(fields=list(rows), delta=delta, recovery_by_field=recovery, route=route,
                recall=dict(finding=loss['finding'], **rank), faint=dict(finding=status, **faint),
                triggers=triggers, pending=pending)


def _zero(rows):
    values = [r['methods'][m]['0.02']['F'] for r in rows.values() for m in ('L', 'W')]
    ranks, missing, failed = {}, [], []
    for f, row in rows.items():
        audit = row.get('audit')
        if audit is None or not row['ranks']:
            missing.append(f)
        if audit is not None:
            if audit['field'] != f or audit['scores'] != {m: row['scores'][m] for m in ('L', 'W')}:
                raise ValueError('Native audit concerns other maps')
            if audit['image'] != MARKED[f]['image']['sha256_uint8_c_order'] or audit['failures']:
                failed.append(f)
        ranks[f] = row['ranks']
    if not failed and (None in values or any(values)):
        return dict(status='unavailable' if None in values else 'reached')
    status = 'repair' if failed else 'missing_checks' if missing else 'confirmed'
    return dict(status=status, fields=sorted(rows), ranks=ranks, missing=missing, failed=failed)


def _authorize(result, support):
    training = {}
    for (parent, pair, family, cause), regions in sorted(support.items()):
        proof = dict(parent=parent, comparison=pair, family=family, cause=cause, regions=sorted(regions))
        if ((family == 'D' and parent not in WIDE) or (family == 'B' and parent not in NATIVE)
                or (family == 'G' and parent not in ENCODER)):
            result['inapplicable'].append(proof)
            continue
        if len(regions) == 1 or family == 'G':
            probe = {'B': 'frozen_half_contrast', 'D': 'frozen_route_and_corridor', 'G': 'frozen_grid'}[family]
            result['probes'].append(dict(proof, stage=probe, fits=0))
            continue
        if cause == 'removal_tradeoff':
            stage, arms = 'orientations', ['along', 'transverse']
        elif family == 'D':
            stage, arms = 'remove_500', ['W-no500']
        else:
            stage, arms = 'brightness', ['B-local', 'B-global']
        if parent in ENCODER:
            arms = [m + '+E' for m in arms]
        item = training.setdefault((parent, stage), dict(parent=parent, family=family, stage=stage, arms=arms,
                                  fits=len(arms) * len(result['folds']), folds=result['folds'], support=[]))
        item['support'].append(proof)
    for job in training.values():
        job['id'] = digest(dict(search=result['search'], sources=result['sources'], job=job))
        if result['repair']:
            result['pending'].append(dict(job=job, required='implementation_review'))
        elif all(set(job['arms']) <= set(r['methods']) for r in result['fields'].values()):
            result['inapplicable'].append(dict(job=job, reason='Already measured matched arms'))
        else:
            result['training'].append(job)
    return json.loads(canonical(dict(result, digest=digest(result))))


def _decision(search, groups, rows, pairs, sources, *, raw=False, removal=False):
    result = dict(search=search, folds=sorted(groups), fields=rows, sources=sources, comparisons={},
                  training=[], probes=[], pending=[], repair=[], inapplicable=[], zero_faint={})
    support = {}
    for a, b, parent in pairs:
        pair = a + ' vs ' + b
        regions = {}
        for g, names in groups.items():
            r = regions[g] = _region({f: rows[f] for f in names}, a, b)
            if removal:
                delta = r['delta']
                p, recovery = delta['P'], delta['areas']['0.02']['R']
                observed = None if None in (p, recovery) else p > 0 and recovery < 0
                r['removal_tradeoff'] = observed
                r['removal_finding'] = ('Missing route preference or recovery' if observed is None else
                                        'No route preference gain' if p <= 0 else
                                        'No recovery loss' if recovery >= 0 else
                                        'Route preference rose and recovery fell')
                r['pending'] = ['removal_routes_and_recovery'] if observed is None else []
                r['triggers'] = [('D', 'removal_tradeoff')] if observed else []
            for check in r['pending']:
                result['pending'].append(dict(comparison=pair, region=g, required=check))
            for family, cause in r['triggers']:
                support.setdefault((parent, pair, family, cause), set()).add(g)
        means = {key: map_evidence.available_mean(r['delta'][key] for r in regions.values())
                 for key in ('dice', 'precision', 'recall', 'P')}
        means.update({key: map_evidence.available_mean(r['delta']['areas']['0.02'][key] for r in regions.values())
                      for key in ('R', 'F')})
        mask = compare({f: r['methods'][b] for f, r in rows.items()},
                       {f: r['methods'][a] for f, r in rows.items()}, groups)
        result['comparisons'][pair] = dict(parent=parent, regions=regions, mean=means, mask=mask)
    if raw:
        for g, names in groups.items():
            record = result['zero_faint'][g] = _zero({f: rows[f] for f in names})
            if record['status'] == 'confirmed':
                support.setdefault(('W', 'L and W', 'B', 'zero_faint'), set()).add(g)
            elif record['status'] == 'missing_checks':
                result['pending'].append(dict(region=g, required='native_map_provenance_and_ranks'))
            elif record['status'] == 'repair':
                result['repair'].append(dict(region=g, fields=record['failed'], cause='Invalid native inputs or maps'))
    return _authorize(result, support)


def _attach(search, field, row, sites, routes):
    _validate_field(field, row)
    row['areas'], row['ranks'] = {}, {}
    if routes and field in routes:
        row['routes'] = _routes(search, field, row, routes[field])
    if sites and field in sites:
        data = _site_rows(sites[field], row['details'], row['methods'])
        if row['low_sites'] != int(data['low'].sum()):
            raise ValueError('Different low-quarter denominator')
        for method, records in data['ranks'].items():
            row['ranks'][method] = {
                name: dict(n=int(data[key].sum()), mean_rank=map_evidence.available_mean(
                    int(n) for n in records['rank'][data[key]]))
                for key, name in (('low', 'faint'), ('high', 'strong'))}
        for pair, recall in row['recall'].items():
            a, b = pair.split(' vs ')
            row['areas'][pair] = _decompose(data, row['methods'], a, b, row['losses'][pair], recall)


def diagnose(search, mechanisms, losses, controls, *, native, sites=None, routes=None, audit=None):
    """Recompute all raw benchmark contrasts without consulting historical action labels."""
    groups = _partition(search, (mechanisms, losses, controls), sites, routes, audit)
    if (controls['source'] != digest(mechanisms) or
            invariants.alignment(mechanisms['fields'], controls['fields']) != controls['alignment']):
        raise ValueError('Unmatched control report')
    pairs = [(a, b, a) for a, b in geometry.PAIRS]
    names = ('L', 'W', 'E', 'W+E')
    if set(native) != {f'inner/{search}/{g}/{m}/0' for g in groups for m in names}:
        raise ValueError('Incomplete or foreign inner fit receipts')
    rows = {}
    for g, fields in groups.items():
        fits = {m: _fold(native[f'inner/{search}/{g}/{m}/0'], search, g, m, 0) for m in names}
        if len({(r['coordinates'], r['runtime_digest']) for r in fits.values()}) != 1:
            raise ValueError('Unpaired inner fits')
        for field in fields:
            measured = mechanisms['fields'][g][field]
            record = losses['fields'][g][field]
            constant = controls['fields'][g][field]['constant']
            methods = {m: measured[m] for m in names}
            scores = {m: v['score_hash'] for m, v in methods.items()}
            if scores != record['sources'] or any(
                    [fits[m]['threshold'], *(v[area]['cutoff'] for area in AREAS)] != record['thresholds'][m]
                    or any(v[k] != value for k, value in fits[m]['fields'][field].items())
                    for m, v in methods.items()):
                raise ValueError('Different maps or operating points')
            low = record['sites'] // 4
            if (constant['low_sites'] != low or constant['F'] != (0 if low else None)
                    or not np.isclose(constant['R'], .02)
                    or constant['P'] != (.5 if constant['routes'] else None)
                    or any(v['eligible'] != constant['routes'] for v in methods.values())):
                raise ValueError('Constant control or reference geometry failed')
            row = rows[field] = dict(fold=g, methods=methods, scores=scores, low_sites=low, constant=constant,
                                     details=record['details'], losses=measured['losses'],
                                     coordinates=fits['W']['coordinates'],
                                     fits={m: fit['receipt_digest'] for m, fit in fits.items()},
                                     recall={a+' vs '+b: record['comparisons'][a+' vs '+b] for a, b, _ in pairs},
                                     audit=(audit or {}).get(field))
            _attach(search, field, row, sites, routes)
    sources = dict(mechanisms=digest(mechanisms), losses=digest(losses), controls=digest(controls),
                   native=digest(native), sites=sorted(sites or {}), routes=digest(routes), audit=digest(audit))
    return _decision(search, groups, rows, pairs, sources, raw=True)


def _assessed(search, report, native, sites, routes):
    plan = report['plan']
    scope = dict(search=plan['search'], fields=report['fields'])
    groups = _partition(search, (scope,), sites, routes)
    candidate, parent = plan['candidate'], plan['parent']
    comparators = plan['comparators']
    methods = {candidate, *comparators}
    if (parent not in comparators or len(methods) != len(comparators) + 1
            or groups != plan['folds'] or parent not in NATIVE | ENCODER):
        raise ValueError('Invalid assessment parent, comparator or partition')
    rows, fits = {}, {}
    for g, fields in groups.items():
        for field in fields:
            record = report['fields'][g][field]
            data, inputs = record['assessment'], record['inputs']
            if (record['field'] != field or set(inputs) != methods or set(data['methods']) != methods
                    or set(data['comparisons']) != set(comparators)):
                raise ValueError('Incomplete or unmatched field assessment')
            for m, source in inputs.items():
                phase, scope, fold, name, draw = source['job'].split('/')
                if (phase not in ('inner', 'adaptive') or (scope, fold, name, draw) != (search, g, m, '0')
                        or data['methods'][m]['threshold'] != source['threshold']):
                    raise ValueError('Changed assessment split, method or threshold')
                key = source['job']
                if key not in native:
                    raise ValueError('Missing assessment fit receipt')
                if key not in fits:
                    fits[key] = _fold(native[key], search, g, m, 0)
                fit = fits[key]
                if (fit['threshold'] != source['threshold']
                        or any(data['methods'][m][k] != v for k, v in fit['fields'][field].items())):
                    raise ValueError('Mismatched assessment mask')
            paired = {m: fits[source['job']] for m, source in inputs.items()}
            if len({r['coordinates'] for r in paired.values()}) != 1:
                raise ValueError('Changed assessment coordinates')
            row = rows[field] = dict(fold=g, methods=data['methods'], losses=data['losses'],
                                     details=data['details'], low_sites=data['methods'][candidate]['sites'] // 4,
                                     coordinates=paired[parent]['coordinates'],
                                     fits={m: r['receipt_digest'] for m, r in paired.items()},
                                     scores={m: v['score'] for m, v in inputs.items()},
                                     recall={candidate+' vs '+m: data['comparisons'][m]['recall']
                                             for m in comparators})
            _attach(search, field, row, sites, routes)
    if set(fits) != set(native) or len(fits) != len(groups) * len(methods):
        raise ValueError('Duplicate or foreign assessment fit')
    return groups, rows


def assess(search, report, *, native, sites=None, routes=None):
    """Diagnose a complete map_evidence assessment against its registered controls."""
    plan = report['plan']
    if plan['candidate'] in ('W-no500', 'W-no500+E'):
        raise ValueError('A removal result requires its prior authorization')
    groups, rows = _assessed(search, report, native, sites, routes)
    pairs = [(plan['candidate'], b, plan['parent']) for b in plan['comparators']]
    return _decision(search, groups, rows, pairs, dict(assessment=digest(report), routes=digest(routes),
                                                       native=digest(native), sites=sorted(sites or {})))


def removal(decision, assessment, *, native):
    """Only an authorized, matched removal can open the paired orientation trial."""
    if digest({k: v for k, v in decision.items() if k != 'digest'}) != decision['digest']:
        raise ValueError('Changed native trigger record')
    search, plan = decision['search'], assessment['plan']
    candidate, parent = plan['candidate'], plan['parent']
    jobs = [j for j in decision['training'] if j['stage'] == 'remove_500' and j['parent'] == parent
            and j['arms'] == [candidate] and j['id'] == plan.get('authorization')]
    if len(jobs) != 1:
        raise ValueError('Missing recurring direction authorization')
    groups, rows = _assessed(search, assessment, native, None, None)
    for f, row in rows.items():
        if (row['scores'][parent] != decision['fields'][f]['scores'][parent]
                or row['fits'][parent] != decision['fields'][f]['fits'][parent]
                or row['coordinates'] != decision['fields'][f]['coordinates']):
            raise ValueError('Changed removal parent or training coordinates')
    return _decision(search, groups, rows, [(candidate, parent, parent)],
                     dict(assessment=digest(assessment), decision=decision['digest'], native=digest(native)),
                     removal=True)
