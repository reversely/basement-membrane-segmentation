"""Join frozen, common path scores to authenticated missed-site counts after the prediction barrier."""
from collections import Counter
from fractions import Fraction
from math import isfinite, lcm
from statistics import mean, pstdev

import numpy as np

from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from . import directional_gaps as seals, route_denominators
from .route_features import REPS


WIDTH = REPS + 2
LIMITS = (
    'Retrospective ranking on reused drawings and frozen contests only. '
    'Stratified shuffling also changes spatial coherence and gives no exact permutation p-value. '
    'No mask changed. Omission and independent native image error at matched recall remain unresolved. '
    'No anatomical continuity or false-bridge determination is available.'
)


def _bind(pool, measurement, coverage, prediction, counts):
    for packet in (pool, measurement, coverage, prediction):
        seals._verify(packet)
    f, g, grid = pool['field'], pool['fold'], pool['grid']
    if (f not in MARKED or MARKED[f]['group'] != g or grid not in GRIDS
            or any((v['field'], v['fold'], v['grid']) != (f, g, grid)
                   for v in (measurement, coverage, prediction))
            or any(v['role'] != 'evaluation' for v in (pool, measurement, coverage))
            or any(v['geometry'] != pool['receipt'] for v in (prediction, measurement, coverage, counts))
            or counts['fold'] != g or counts['measurement'] != measurement['receipt']
            or counts['coverage_sha256'] != coverage['sha256'] or counts['inventory'] != coverage['inventory']
            or counts['competing'] != pool['competing']
            or counts['represented_fields'] != int(counts['unequal'] > 0)):
        raise ValueError('Different field, geometry, measurement or denominator source')
    actual = route_denominators._counts(pool, measurement, coverage)
    if any(type(counts[k]) is not int or counts[k] != v for k, v in actual.items()):
        raise ValueError('Different published route counts')


def _predictions(pool, prediction):
    accepted = {}
    for pair in pool['pairs']:
        for trial in pair['trials']:
            if trial['reason']:
                continue
            a, b = trial['counts']
            accepted[(*pair['ends'], trial['sag_pixels'])] = a == b and a > trial['shared']
    seen = set()
    for row in prediction['rows']:
        ends, sag = row['ends'], row['sag_pixels']
        key = (*ends, sag)
        if (set(row) != {'ends', 'sag_pixels', 'reason', 'differences'}
                or not isinstance(ends, list) or len(ends) != 2 or any(type(k) is not int for k in key)
                or key in seen or key not in accepted):
            raise ValueError('Unexpected or repeated frozen contest')
        seen.add(key)
        reason, values = row['reason'], row['differences']
        if reason is not None:
            if not isinstance(reason, str) or not reason.strip() or values != []:
                raise ValueError('An exclusion requires a reason and no arm scores')
        elif (not isinstance(values, list) or len(values) != WIDTH
              or not all(type(v) is float and isfinite(v) for v in values)):
            raise ValueError('Incomplete common contrast, native or shuffled scores')
        yield key, accepted[key], reason, values
    if seen != set(accepted):
        raise ValueError('Missing accepted geometry in frozen prediction')


def _rates(rows, endpoint=False):
    """Pool within a region. Endpoint weighting averages the bends sharing a tip pair first."""
    n = sum(r['totals']['common_endpoints' if endpoint else 'common'] for r in rows)
    if not n:
        return None
    if endpoint:
        return [sum(Fraction(r['scores']['endpoint_units'][i], r['scores']['scale']) for r in rows)/(2*n)
                for i in range(WIDTH)]
    return [Fraction(sum(r['scores']['twice_credit'][i] for r in rows), 2*n) for i in range(WIDTH)]


def _report(rates, *, repetitions=False):
    if rates is None:
        return None
    contrast, native, *reps = rates
    shuffled = mean(reps)
    # Subtract exact rational credits before converting effects and decisions to floats.
    values = list(map(float, reps))
    result = dict(native=float(native), contrast=float(contrast), shuffled=float(shuffled),
                  points=dict(contrast=float(100*(native-contrast)), shuffled=float(100*(native-shuffled))),
                  shuffle_sd=pstdev(values), shuffle_min=min(values), shuffle_max=max(values))
    if repetitions:
        result['repetitions'] = values
    return result


def _describe(rows):
    totals = {k: sum(r['totals'][k] for r in rows) for k in rows[0]['totals']}
    ties = [sum(r['scores']['ties'][i] for r in rows) for i in range(WIDTH)]
    def collect(name):
        reasons = Counter()
        for row in rows:
            reasons.update(row[name])
        return dict(sorted(reasons.items()))
    return dict(totals=totals, exclusions=collect('exclusions'), abstentions=collect('abstentions'),
                ties=dict(contrast=ties[0], native=ties[1], shuffled=mean(ties[2:]),
                          shuffle_min=min(ties[2:]), shuffle_max=max(ties[2:])),
                preference=_report(_rates(rows)), endpoint_weighted=_report(_rates(rows, True)))


def evaluate(pool, measurement, coverage, prediction, counts):
    """All-arm exclusions count on every accepted contest. Abstentions count on unequal contests only."""
    _bind(pool, measurement, coverage, prediction, counts)
    hits = {(*v['ends'], v['sag_pixels']): v['hits'] for v in measurement['contacts']}
    exclusions, abstentions, endpoints = Counter(), Counter(), {}
    credits, ties = np.zeros(WIDTH, dtype=np.int64), np.zeros(WIDTH, dtype=np.int64)
    for key, valid, reason, differences in _predictions(pool, prediction):
        if reason is not None:
            exclusions[reason] += 1
        left, right = hits.get(key, (0, 0))
        if not valid or left == right:
            continue
        if reason is not None:
            abstentions[reason] += 1
            continue
        # Each stored difference is first bend minus second. Preserve ten-decimal score ties.
        rounded = np.round(np.asarray(differences, dtype=np.float64), 10)
        if not np.isfinite(rounded).all():
            raise ValueError('Invalid rounded route difference')
        sign = np.sign(rounded).astype(np.int64)
        value = 1 + sign * (1 if left > right else -1)
        credits += value
        ties += sign == 0
        if key[:2] not in endpoints:
            endpoints[key[:2]] = [0, np.zeros_like(value)]
        endpoints[key[:2]][0] += 1
        endpoints[key[:2]][1] += value
    common = sum(n for n, _ in endpoints.values())
    if common + sum(abstentions.values()) != counts['unequal']:
        raise ValueError('Common support does not account for the unequal contests')
    # Retain sufficient statistics without emitting endpoint IDs or per-bend supervision.
    scale = lcm(*(n for n, _ in endpoints.values()))
    units = [sum(int(v[i])*(scale//n) for n, v in endpoints.values()) for i in range(WIDTH)]
    scores = dict(twice_credit=credits.tolist(), ties=ties.tolist(), endpoint_units=units, scale=scale)
    totals = dict(fields=1, represented_fields=int(common > 0), competing=counts['competing'],
                  common=common, common_endpoints=len(endpoints), excluded=sum(exclusions.values()),
                  abstained=sum(abstentions.values()), **{k: counts[k] for k in route_denominators.COUNTS})
    row = dict(field=pool['field'], fold=pool['fold'], grid=pool['grid'], geometry=pool['receipt'],
               measurement=measurement['receipt'], coverage=coverage['receipt'], prediction=prediction['receipt'],
               counts=counts, scores=scores, totals=totals, exclusions=dict(exclusions), abstentions=dict(abstentions))
    return seals._seal(dict(row, **_describe([row])))


def _verify(row, field, grid):
    seals._verify(row)
    totals, scores, counts = row['totals'], row['scores'], row['counts']
    n, endpoints = totals['common'], totals['common_endpoints']
    if ((row['field'], row['fold'], row['grid']) != (field, MARKED[field]['group'], grid)
            or any(row[k] != counts[k] for k in ('fold', 'geometry', 'measurement'))
            or any(totals[k] != counts[k] for k in (*route_denominators.COUNTS, 'competing'))
            or any(type(v) is not int or v < 0 for v in totals.values())
            or totals['fields'] != 1 or totals['represented_fields'] != int(n > 0)
            or sum(totals[k] for k in route_denominators.CLASSES) != totals['competing']
            or totals['unequal'] != n + totals['abstained']
            or not int(n > 0) <= endpoints <= min(n, totals['endpoint_pairs'])
            or totals['excluded'] != sum(row['exclusions'].values())
            or totals['abstained'] != sum(row['abstentions'].values())
            or not Counter(row['abstentions']) <= Counter(row['exclusions'])
            or totals['excluded'] > totals['competing'] - n):
        raise ValueError('Incomplete or changed common route denominator')
    scale = scores['scale']
    if (type(scale) is not int or scale < 1
            or any(len(scores[k]) != WIDTH for k in ('twice_credit', 'ties', 'endpoint_units'))):
        raise ValueError('Missing route credit columns')
    for v, t, e in zip(scores['twice_credit'], scores['ties'], scores['endpoint_units'], strict=True):
        if (any(type(x) is not int for x in (v, t, e)) or not 0 <= t <= v <= 2*n-t
                or (v-t) % 2 or not 0 <= e <= 2*endpoints*scale):
            raise ValueError('Invalid tie, contest credit or endpoint credit')
    if any(row[k] != v for k, v in _describe([row]).items()):
        raise ValueError('Published field preference differs from the sealed credits')


def _balanced(by_region, *, repetitions=False):
    if any(v is None for v in by_region.values()):
        return None
    rates = [mean(column) for column in zip(*by_region.values(), strict=True)]
    return _report(rates, repetitions=repetitions)


def _grid(rows):
    groups = {g: [row for row in rows if row['fold'] == g] for g in GROUPS}
    rates = {g: _rates(records) for g, records in groups.items()}
    endpoint = {g: _rates(records, True) for g, records in groups.items()}
    # A region without common support has no primary contribution. Never silently drop it.
    excluded = {g: _balanced({k: v for k, v in rates.items() if k != g}) for g in GROUPS}
    report = _describe(rows)
    report.update(regions={g: _describe(records) for g, records in groups.items()},
                  fields={row['field']: _describe([row]) for row in rows},
                  preference=_balanced(rates, repetitions=True),
                  endpoint_weighted=_balanced(endpoint, repetitions=True), without=excluded)
    return report


def summarize(evaluations, specific):
    if (type(specific) is not bool or set(evaluations) != set(MARKED)
            or any(set(v) != set(GRIDS) for v in evaluations.values())):
        raise ValueError('Require the complete two-grid preference panel and specificity decision')
    grids, checks, missing = {}, dict(specific=specific), []
    for grid in GRIDS:
        rows = []
        for field in sorted(MARKED):
            row = evaluations[field][grid]
            _verify(row, field, grid)
            rows.append(row)
        report = grids[grid] = _grid(rows)
        missing.extend(dict(grid=grid, fold=g) for g, v in report['regions'].items() if not v['totals']['common'])
        preference = report['preference']
        for control in ('contrast', 'shuffled'):
            checks[grid+'_'+control] = None if preference is None else preference['points'][control] > 0
    status = 'unresolved' if missing or not specific else 'supported' if all(checks.values()) else 'rejected'
    summary = dict(grids=grids, specific=specific, missing=missing, limits=LIMITS,
                   secondary='unresolved', checks=checks, status=status)
    return dict(summary=summary, prediction_met=status == 'supported', checks=checks, status=status)


def evidence(summary):
    """Remove repetition arrays and retain the denominators, sensitivities and scope of the conclusion."""
    if 'summary' in summary:
        summary = summary['summary']

    def compact(p):
        return None if p is None else {k: v for k, v in p.items() if k != 'repetitions'}

    grids = {}
    for grid, report in summary['grids'].items():
        grids[grid] = dict(totals=report['totals'], preference=compact(report['preference']),
                           endpoint_weighted=compact(report['endpoint_weighted']), ties=report['ties'],
                           abstentions=report['abstentions'], exclusions=report['exclusions'],
                           without={g: v and v['points'] for g, v in report['without'].items()},
                           regions={g: dict(common=v['totals']['common'], unequal=v['totals']['unequal'],
                                            points=v['preference'] and v['preference']['points'])
                                    for g, v in report['regions'].items()})
    return dict(summary, grids=grids, prediction_met=summary['status'] == 'supported')
