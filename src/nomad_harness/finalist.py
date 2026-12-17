"""Pure Phase 5 selection for one private search, from evaluator receipts only."""
import json
from math import isfinite, prod
from statistics import mean, median

from .comparisons import effect, paired
from .confirmation import winner
from .data import GROUPS, MANIFEST, MARKED
from .fixed_board import counts
from .ledger import canonical
from .research import digest


SECOND = 10_000
EXCLUDED = {'reference_assisted', 'artificial_mismatch', 'negative_control', 'review_only', 'diagnostic'}
LOCAL = ('R', 'F', 'P', 'Err', 'Q10')


def _identity(value):
    if (not isinstance(value, str) or len(value) != 64
            or any(c not in '0123456789abcdef' for c in value)):
        raise ValueError('Expected a SHA-256 evidence identity')
    return value


def _timing(sample):
    if sample is None:
        return None
    times = sample['seconds']
    if (not isinstance(sample['protocol'], str) or not sample['protocol']
            or not isinstance(times, list) or not times
            or any(type(t) not in (int, float) or not isfinite(t) or t < 0 for t in times)):
        raise ValueError('Invalid inference timing')
    return dict(protocol=sample['protocol'], n=len(times), median_seconds=median(times))


def _rank(scores, timings):
    selected = winner(scores)
    leaders = sorted(m for m in scores if scores[m] == scores[selected])
    path = ['mean_dice']
    finalists = leaders
    if len(leaders) > 1:
        if selected == 'W':
            path.append('retain_W')
        else:
            if all(timings[m] for m in leaders) and len({timings[m]['protocol'] for m in leaders}) == 1:
                path.append('median_inference_seconds')
                fastest = min(timings[m]['median_seconds'] for m in leaders)
                finalists = [m for m in leaders if timings[m]['median_seconds'] == fastest]
            else:
                path.append('timing_unavailable_or_incomparable')
            if len(finalists) > 1:
                path.append('stable_method_id')
            selected = finalists[0]
    return dict(method=selected, leaders=leaders, path=path)


def _fold(row, search, fold, method, offset):
    training = sorted(f for f, v in MARKED.items() if v['group'] not in (search, fold))
    targets = sorted(f for f, v in MARKED.items() if v['group'] == fold)
    if (row['method'] != method or row['fold'] != fold or row.get('search', search) != search
            or type(row['seed_offset']) is not int or row['seed_offset'] != offset
            or sorted(row['train_fields']) != training or sorted(row['validation_fields']) != targets
            or sorted(row['fields']) != targets or type(row['threshold']) not in (float, int)
            or not isfinite(row['threshold'])):
        raise ValueError('Invalid development partition, seed or threshold')
    seeds = {f: int(f[1:]) + offset for f in training}
    if 'training_seeds' in row and row['training_seeds'] != seeds:
        raise ValueError('Changed field seeds')
    calibrated = row.get('calibration_fields')
    if calibrated is not None and sorted(calibrated) != training:
        raise ValueError('Calibration outside the training partition')
    for field, values in row['fields'].items():
        counts(values)
        if (values['painted'] != MARKED[field]['drawing']['painted_pixels']
                or values['painted'] + values['predicted'] - values['intersection'] > prod(MANIFEST['shape_yx'])):
            raise ValueError('Incorrect native overlap denominator')
    if 'training_coordinates' in row:
        if sorted(row['training_coordinates']) != training:
            raise ValueError('Foreign training coordinates')
        coordinates = digest(row['training_coordinates'])
        if row.get('coordinate_digest', coordinates) != coordinates:
            raise ValueError('Changed training coordinates')
    else:
        coordinates = _identity(row['coordinate_digest'])
    receipt = _identity(row['receipt_digest']) if 'receipt_digest' in row else digest(row)
    return dict(coordinates=coordinates, receipt_digest=receipt, training_seeds=row.get('training_seeds'),
                source_digest=row.get('source_digest'),
                runtime_digest=_identity(row['runtime_digest']), head=_identity(row['fitted_state_hash']),
                threshold=row['threshold'], training=training, calibration_fields=calibrated,
                fields=row['fields'])


def _arms(search, rows, candidates, offset):
    arms = {m: {} for m in sorted(candidates)}
    origin = {}
    phases = {'confirmation'} if offset else {'inner', 'adaptive'}
    for key, row in sorted(rows.items()):
        phase, scope, fold, m, draw = key.split('/')
        if (phase not in phases or scope != search or m not in arms or draw != str(offset)
                or fold not in GROUPS or fold == search or fold in arms[m]
                or origin.setdefault(m, phase) != phase):
            raise ValueError('Foreign or duplicate development evidence')
        spec = candidates[m]
        if phase == 'adaptive' and spec['role'] == 'segmentation' and (
                m == 'W' or not spec.get('changes') or not spec.get('parent')):
            raise ValueError('Adaptive methods require a registered parent and changes')
        if 'source_digest' in row and row['source_digest'] != spec['source_digest']:
            raise ValueError('Different registered source')
        if 'measurement_version' in row and row['measurement_version'] != spec['measurement_version']:
            raise ValueError('Different registered evaluator')
        arms[m][fold] = _fold(row, search, fold, m, offset)
    for method, records in arms.items():
        for fold, row in records.items():
            ref = arms['W'].get(fold)
            if ref and row['coordinates'] != ref['coordinates']:
                raise ValueError(f'Unpaired coordinates for {method} in {fold}')
    return arms


def _local(spec, records):
    """Keep local outcomes bound to their scored development fields, including unavailable ones."""
    fields = {f: r['receipt_digest'] for r in records.values() for f in r['fields']}
    review = spec.get('local', {})
    if not set(review) <= set(fields):
        raise ValueError('Foreign field in review evidence')
    for f, values in review.items():
        if values['receipt_digest'] != fields[f]:
            raise ValueError('Different score receipt for review evidence')
        for key in LOCAL:
            v = values.get(key)
            if v is not None and (type(v) not in (float, int) or not isfinite(v) or v < 0
                                  or (key != 'Err' and v > 1)):
                raise ValueError('Invalid local measurement')
    return review


def _comparison(arms, search, method, offset, local=None):
    data = {}
    for m in ('W', method):
        data[search, m, offset] = dict(
            samples={g: r['coordinates'] for g, r in arms[m].items()},
            fields={f: v for r in arms[m].values() for f, v in r['fields'].items()})
    result = paired(data, search, 'W', method, offset)
    a, b = (data[search, m, offset]['fields'] for m in ('W', method))
    result['field_deltas'] = {}
    result['tradeoffs'] = {}
    result['unmatched_profiles'] = []
    for f in sorted(a):
        delta = effect(a[f], b[f])
        delta['painted_hits'] = b[f]['intersection'] - a[f]['intersection']
        before, after = [(local or {}).get(m, {}).get(f, {}) for m in ('W', method)]
        for key in LOCAL:
            delta[key] = None if None in (before.get(key), after.get(key)) else after[key] - before[key]
        if delta['Err'] is not None:
            sites = before.get('profile_sites_digest')
            if not sites or sites != after.get('profile_sites_digest'):
                result['unmatched_profiles'].append(f)
                delta['Err'] = None
            else:
                _identity(sites)
        result['field_deltas'][f] = delta
        worse = [k for k, v in delta.items() if v is not None and (v > 0 if k == 'Err' else v < 0)]
        if result['delta']['dice'] > 0 and worse:
            result['tradeoffs'][f] = worse
    result['fields_per_region'] = {g: len(r['fields']) for g, r in arms[method].items()}
    result['mean_dice_gain'] = mean(v['delta']['dice'] for v in result['regions'].values())
    return result


def _eligibility(candidates, arms, folds):
    excluded = {}
    evaluator = candidates['W'].get('measurement_version')
    for m, spec in candidates.items():
        role = spec['role']
        if role in EXCLUDED:
            excluded[m] = role
            continue
        if role != 'segmentation':
            raise ValueError('Unknown selection role')
        if spec.get('blocked'):
            if not isinstance(spec['blocked'], str) or not spec['blocked'].strip():
                raise ValueError('Missing terminal failure reason')
            excluded[m] = spec['blocked']
            continue
        missing = sorted(set(folds) - set(arms[m]))
        if missing:
            excluded[m] = 'Missing folds ' + ', '.join(missing)
            continue
        _identity(spec['source_digest'])
        if (not all(spec[k] for k in ('training_recipe', 'ranking_mode', 'measurement_version', 'evidence'))
                or not isinstance(spec['concerns'], list)):
            raise ValueError('Missing method identity or evidence')
        if ((evaluator is not None and spec['measurement_version'] != evaluator)
                or len({r['runtime_digest'] for r in arms[m].values()}) != 1):
            raise ValueError('Inconsistent measurement version or runtime')
        controls = set(spec.get('controls', []))
        if spec.get('parent'):
            controls.add(spec['parent'])
        missing = sorted(k for k in controls if k not in arms or candidates[k].get('blocked')
                         or set(arms[k]) != set(folds))
        if missing:
            excluded[m] = 'Missing matched controls ' + ', '.join(missing)
            continue
        changes = spec.get('changes', [])
        if (not isinstance(changes, list) or len(changes) > 2 or len(set(changes)) != len(changes)
                or m in controls):
            raise ValueError('Invalid adaptive change count')
        if len(changes) == 2:
            singles = {tuple(candidates[c].get('changes', [])) for c in controls}
            if not spec.get('parent') or any((change,) not in singles for change in changes):
                excluded[m] = 'Missing parent or single-change comparison'
    return excluded


def plan(search, first, candidates, *, budget_limited=False):
    """Freeze a closed search's authorized roster and first draw before any second draw."""
    if (search not in GROUPS or 'W' not in candidates or candidates['W']['role'] != 'segmentation'
            or type(budget_limited) is not bool):
        raise ValueError('Expected a private search and registered W comparator')
    if candidates['W'].get('parent') or candidates['W'].get('controls') or candidates['W'].get('changes'):
        raise ValueError('W must remain the original benchmark')
    folds = sorted(set(GROUPS) - {search})
    arms = _arms(search, first, candidates, 0)
    excluded = _eligibility(candidates, arms, folds)
    local = {m: _local(spec, arms[m]) for m, spec in candidates.items() if m not in excluded}
    timings = {m: _timing(spec.get('timing')) for m, spec in candidates.items()}
    comparisons = {}
    ranking = None
    request = None
    if 'W' not in excluded:
        comparisons = {m: _comparison(arms, search, m, 0, local) for m in arms if m not in excluded}
        ranking = _rank({m: v['candidate']['dice'] for m, v in comparisons.items()}, timings)
        m = ranking['method']
        if m != 'W':
            sample = arms[m][folds[0]]
            request = dict(methods=['W', m], folds=folds, seed_offset=SECOND, fits=2 * len(folds),
                           training_seeds={f: int(f[1:]) + SECOND for f in comparisons[m]['field_deltas']},
                           calibration_fields={g: v['training'] for g, v in arms[m].items()},
                           replay=dict(search=search, method=m, field=min(sample['fields']),
                                       head=sample['head'], receipt_digest=sample['receipt_digest']))
    record = dict(search=search, folds=folds, budget_limited=budget_limited, first_digest=digest(first),
                  candidates=candidates, arms=arms, excluded=excluded, timings=timings,
                  comparisons=comparisons, ranking=ranking, request=request)
    return json.loads(canonical(dict(record, digest=digest(record))))


def decide(plan, second=None, *, replay=None, blocked=None):
    """Evaluate exactly the frozen pair. Missing work remains pending until explicitly blocked."""
    if digest({k: v for k, v in plan.items() if k != 'digest'}) != plan['digest']:
        raise ValueError('Changed confirmation plan')
    search, request = plan['search'], plan['request']
    pair = request['methods'] if request else []
    failures = {} if blocked is None else blocked
    if (not set(failures) <= set(pair)
            or any(not isinstance(reason, str) or not reason.strip() for reason in failures.values())):
        raise ValueError('Invalid confirmation block')
    rows = {} if second is None else second
    arms = _arms(search, rows, {m: plan['candidates'][m] for m in pair}, SECOND)
    for m, folds in arms.items():
        for g, row in folds.items():
            before = plan['arms'][m][g]
            if row['coordinates'] == before['coordinates']:
                raise ValueError('Second draw reused the original coordinates')
            if row['runtime_digest'] != before['runtime_digest']:
                raise ValueError('Changed runtime between draws')
    if replay is not None:
        if (not request or any(replay.get(k) != v for k, v in request['replay'].items())
                or replay.get('status') not in ('matched', 'failed')):
            raise ValueError('Unexpected saved-build replay')
        _identity(replay['evidence'])
    missing = {m: sorted(set(plan['folds']) - set(folds)) for m, folds in arms.items()}
    receipt = dict(plan=plan, second_digest=digest(rows), arms=arms, replay=replay,
                   blocked=failures, missing=missing, comparison=None, lock=None)

    def outcome(state, reason, selected=None):
        if selected is not None:
            spec = plan['candidates'][selected]
            lock = {k: spec[k] for k in ('source_digest', 'training_recipe', 'ranking_mode',
                                         'measurement_version', 'evidence', 'concerns')}
            seeds = {f: int(f[1:]) for f, v in MARKED.items() if v['group'] != search}
            lock.update(method=selected, comparator='W', seed_offset=0, training_seeds=seeds,
                        budget_limited_fallback=selected == 'W' and plan['budget_limited'])
            receipt['lock'] = lock
        return json.loads(canonical(dict(search=search, state=state, selected=selected,
                                         reason=reason, receipt=receipt)))

    if 'W' in plan['excluded'] or 'W' in failures:
        return outcome('blocked', failures.get('W') or plan['excluded']['W'])
    if request is None:
        reason = 'W led initial comparison' if len(plan['comparisons']) > 1 else 'No eligible challenger'
        if 'retain_W' in plan['ranking']['path']:
            reason = 'W tied for highest Dice'
        return outcome('locked', reason, 'W')
    challenger = pair[1]
    if challenger in failures:
        return outcome('locked', 'Challenger blocked. ' + failures[challenger], 'W')
    if replay is not None and replay['status'] == 'failed':
        return outcome('implementation_review', 'Saved build did not reproduce the fixed development image')
    if any(missing.values()):
        return outcome('pending', 'Incomplete paired confirmation')
    if replay is None:
        return outcome('pending', 'Awaiting saved-build replay')
    comparison = _comparison(arms, search, challenger, SECOND)
    receipt['comparison'] = comparison
    if comparison['mean_dice_gain'] > 0:
        return outcome('locked', 'Positive second draw', challenger)
    return outcome('locked', 'Sampling sensitivity', 'W')


def replay(record, first, second=None):
    """Recreate the full decision using its recorded timings, replay proof and block reasons."""
    receipt = record['receipt']
    prior = receipt['plan']
    rebuilt = plan(record['search'], first, prior['candidates'], budget_limited=prior['budget_limited'])
    actual = decide(rebuilt, second, replay=receipt['replay'], blocked=receipt['blocked'])
    if canonical(actual) != canonical(record):
        raise ValueError('Finalist decision replay mismatch')
    return actual
