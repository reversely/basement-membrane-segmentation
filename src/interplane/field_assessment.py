"""Paired evaluation of complete, sealed field transforms at their training cutoffs."""
from math import isfinite
from pathlib import Path

import numpy as np

from nomad_harness import (comparisons, course_trial, fixed_board, frontier_measure, geometry,
                           map_evidence, paired_grids, trial_measure)
from nomad_harness.data import GROUPS, MANIFEST, MARKED, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, sha256

from . import field_centering, spatial_assessment
from .field_centering import AREAS, ARMS, CONTROLS, PRIMARY


REFERENCES = (*CONTROLS, 'archive')
ALL = (*ARMS, 'archive')
SENTINELS = {'T38': 'precision', 'T46': 'recall'}


def _hash(value):
    return isinstance(value, str) and len(value) == 64 and all(c in '0123456789abcdef' for c in value)


def _policies(calibration, prior, grid):
    """Calibration belongs to a whole training partition, never a held image."""
    if (grid not in GRIDS or set(calibration) != set(ARMS)
            or calibration['late']['threshold'] != prior['thresholds'][grid]
            or calibration['late']['training'] != prior['training'][grid]):
        raise ValueError('Different late calibration or missing field transformation')
    for policy in calibration.values():
        cutoff = policy['threshold']
        rates = policy['training']
        if (set(policy) != {'threshold', 'training', 'logits'} or not isfinite(cutoff)
                or float(np.float32(cutoff)) != cutoff or set(rates) != set(comparisons.METRICS)
                or any(not 0 <= rates[k] <= 1 for k in ('dice', 'recall'))
                or rates['precision'] is not None and not 0 <= rates['precision'] <= 1
                or set(policy['logits']) != set(prior['projection_errors'])
                or not all(_hash(h) for h in policy['logits'].values())):
            raise ValueError('Invalid operating point or different calibration fields')


def _load(data, fold, field, grid, directory, calibration):
    (source, record), _ = frontier_measure.control(data, fold, field, 'archive')
    maps = {key('archive', grid): (source, grid, record['thresholds'][grid])}
    products, scores = {}, {}
    for arm in ARMS:
        label = key(arm, grid)
        file, pool = directory/(label+'.npy'), directory/(label+'.proposals.json')
        if file.is_symlink() or pool.is_symlink():
            raise ValueError('Linked prediction or worklist')
        products[arm] = dict(map=sha256(file), proposals=sha256(pool))
        maps[label] = directory, label, calibration[arm]['threshold']
    for arm in ALL:
        path, name, _ = maps[key(arm, grid)]
        score = np.load(path/(name+'.npy'), allow_pickle=False, mmap_mode='r')
        if score.shape != tuple(MANIFEST['shape_yx']) or score.dtype != np.float32 or not np.isfinite(score).all():
            raise ValueError('Expected a complete finite native field')
        scores[arm] = score
    return maps, products, scores


def _ratios(counts):
    for item in counts.values():
        fixed_board.counts(item)
    return {a: item['predicted']/item['painted'] for a, item in counts.items()}


def evaluate(data, previous, field, grid, out, directory, calibration):
    """Called by the evaluation stage only after the controller has locked every prediction."""
    fold = MARKED[field]['group']
    prior = previous['calibration'][fold]['late']
    if (field not in data.folds[fold]['test'] or field in data.folds[fold]['train']
            or set(data.folds[fold]['train']) != set(prior['projection_errors'])):
        raise ValueError('Different held field or training split')
    _policies(calibration, prior, grid)
    maps, products, scores = _load(data, fold, field, grid, directory, calibration)
    old = previous['fields'][field]
    expected = {key(a, grid): old['metrics'][key(a, grid)]['whole'] for a in ('late', 'archive')}
    row = trial_measure.evaluate(data.config, field, out, maps, key(PRIMARY, grid), expected,
                                 course_trial.longest_missed)
    spatial_assessment._check_controls(trial_measure.field_report(row), old, grid)
    _, truth, _ = study_field(field, Path(data.config['data_root']))
    skeleton = geometry.thin(truth)
    audit = {a: field_centering.audit(scores['late'], a, scores[a], calibration[a]['threshold'],
                                      skeleton=skeleton) for a in ARMS}
    masks = {a: scores[a] >= row['thresholds'][key(a, grid)] for a in ALL}
    transitions = dict(
        vs_late={a: spatial_assessment._changes(masks['late'], masks[a], truth) for a in ARMS if a != 'late'},
        vs_controls={a: spatial_assessment._changes(masks[a], masks[PRIMARY], truth) for a in REFERENCES})
    ratios = _ratios({a: row['scores'][key(a, grid)]['whole'] for a in ALL})
    body = dict(row, field=field, fold=fold, grid=grid, products=products, policies=calibration,
                transitions=transitions, audit=audit, ratios=ratios)
    return dict(body, receipt=digest(body))


def _check_audit(arm, row, whole):
    """Reconcile the independent numerical audit with all three native evidence measurements."""
    label = key(arm, row['grid'])
    method = row['assessment']['methods'][label]
    late, report = row['audit']['late'], row['audit'][arm]
    threshold = row['policies'][arm]['threshold']
    median = late['median']
    effective = {'late': threshold, 'centered': threshold + median,
                 'opposite': threshold - median, 'midrank': None}[arm]
    rounding, ties = report['rounding'], report['ties']
    if (report['arm'] != arm or not isfinite(median) or report['median'] != median
            or threshold != row['thresholds'][label] or threshold != rounding['cutoff']
            or threshold != rounding['stored_cutoff'] or effective != rounding['effective_raw']
            or rounding['changed'] != rounding['added'] + rounding['removed']
            or not 0 <= rounding['stored_ties'] <= whole['predicted']
            or ties['raw'] != late['ties']['raw']
            or ties['merged_levels'] != ties['raw']['levels'] - ties['transformed']['levels']
            or ties['merged_levels'] < 0 or set(report['areas']) != {str(v) for v in AREAS}):
        raise ValueError('Inconsistent score offset, ties or cutoff rounding')
    if arm in ('late', 'midrank') and (ties['raw'] != ties['transformed'] or rounding['changed']
                                      or rounding['exact_ties'] != rounding['stored_ties']):
        raise ValueError('Exact rank or identity control changed ties')
    for fraction in AREAS:
        name = str(fraction)
        area = report['areas'][name]
        raw, measured = area['raw'], area['transformed']
        if (raw != late['areas'][name]['raw'] or measured['cutoff'] != method[name]['cutoff']
                or measured['R'] != method[name]['R'] or area['delta_R'] != measured['R'] - raw['R']
                or not 0 <= area['changed_skeleton'] <= min(whole['skeleton'], area['changed_weights'])
                or (not area['changed_skeleton'] and area['delta_R'] != 0)
                or (not ties['merged_levels'] and area['changed_weights'])
                or (fraction == .02 and measured['R'] != whole['R'])):
            raise ValueError('Equal-area audit disagrees with the native measurement')
        if (not 0 < measured['tie_weight'] <= 1 or measured['tied'] < 1
                or not np.isclose(measured['above'] + measured['tied']*measured['tie_weight'],
                                  whole['pixels']*fraction, rtol=1e-14, atol=0)):
            raise ValueError('Changed equal-area denominator')


def _check_transitions(row, counts):
    moves = row['transitions']
    if (set(moves['vs_late']) != set(ARMS) - {'late'} or set(moves['vs_controls']) != set(REFERENCES)
            or moves['vs_controls']['late'] != moves['vs_late'][PRIMARY]):
        raise ValueError('Missing or inconsistent paired changes')

    def check(arm, other, change):
        spatial_assessment._check_change(change, counts[other], counts[arm])
        # Every transformed mask is an upper level set of the same raw scores.
        if (other != 'archive' and change['recovered'] + change['new_unmarked']
                and change['lost'] + change['removed_unmarked']):
            raise ValueError('Field-wide monotone transforms cannot both gain and lose pixels')

    for arm, change in moves['vs_late'].items():
        check(arm, 'late', change)
    for arm, change in moves['vs_controls'].items():
        check(PRIMARY, arm, change)
        other = key(arm, row['grid'])
        recall = row['assessment']['comparisons'][other]['recall']
        if change != dict(recovered=recall['painted_gained'], lost=recall['painted_lost'],
                          new_unmarked=recall['extra_added'], removed_unmarked=recall['extra_removed']):
            raise ValueError('Pixel transitions differ from the placement assessment')


def _verify(row, previous, field, grid):
    fold = MARKED[field]['group']
    labels = {key(a, grid) for a in ALL}
    primary = key(PRIMARY, grid)
    assessment = row['assessment']
    if (row['receipt'] != digest({k: v for k, v in row.items() if k != 'receipt'})
            or (row['field'], row['grid'], row['fold']) != (field, grid, fold)
            or any(set(row[k]) != labels for k in ('scores', 'thresholds', 'extra'))
            or any(set(row[k]) != set(ARMS) for k in ('audit', 'products'))
            or set(assessment['methods']) != labels or set(assessment['comparisons']) != labels - {primary}
            or set(assessment['losses']) != {primary+' vs '+k for k in labels - {primary}}):
        raise ValueError('Changed receipt or incomplete field measurement')
    _policies(row['policies'], previous['calibration'][fold]['late'], grid)
    spatial_assessment._check_controls(trial_measure.field_report(row), previous['fields'][field], grid)
    counts = {arm: row['scores'][key(arm, grid)]['whole'] for arm in ALL}
    if _ratios(counts) != row['ratios']:
        raise ValueError('Selected-to-painted ratio changed')
    for arm, whole in counts.items():
        label = key(arm, grid)
        omission = row['extra'][label]
        if (whole['painted'] != MARKED[field]['drawing']['painted_pixels']
                or whole['pixels'] != np.prod(MANIFEST['shape_yx'])
                or whole['painted'] + whole['predicted'] - whole['intersection'] > whole['pixels']
                or not isfinite(omission) or omission < 0):
            raise ValueError('Invalid native field counts or longest missed length')
        if arm != 'archive':
            _check_audit(arm, row, whole)
    _check_transitions(row, counts)


def _sentinel(fields, grid, field, metric, arms, candidate, control):
    """Report the two prespecified failure modes regardless of the overall decision."""
    values = {a: fields[field]['metrics'][key(a, grid)]['whole'][metric] for a in arms}
    return dict(metric=metric, values=values, delta=map_evidence.difference(values[candidate], values[control]))


def _equal_area(rows, grid, arm):
    """Preserve field, regional and equal-region estimates, including missing faint sites."""
    label = key(arm, grid)
    areas = {}
    for fraction in AREAS:
        name = str(fraction)
        observations = {f: row['assessment']['methods'][label][name] for f, row in rows.items()}
        fields = {f: dict(R=v['R'], F=v['F']) for f, v in observations.items()}
        regions = {g: map_evidence.aggregate(v for f, v in fields.items() if MARKED[f]['group'] == g)
                   for g in GROUPS}
        areas[name] = dict(fields=fields, regions=regions, mean=map_evidence.aggregate(regions.values()))
    return areas


def _effect(parent, delta, omission_nm):
    """Express the paired rate difference in points, with the unrounded comparator as denominator."""
    return dict(points={k: None if v is None else 100*v for k, v in delta.items()},
                relative_dice=delta['dice']/parent['dice'] if parent['dice'] else None,
                omission_nm=omission_nm)


def _grid(rows, grid, fields):
    stats = paired_grids.summarize(rows, grid, PRIMARY, REFERENCES, fields)
    held, omissions, without, lengths, training, vs_late, equal_area = {}, {}, {}, {}, {}, {}, {}
    for f, row in rows.items():
        for name in ('policies', 'transitions', 'audit', 'ratios'):
            fields[f].setdefault(name, {})[grid] = row[name]
    for arm in ALL:
        label = key(arm, grid)
        held[arm] = {f: fixed_board.counts(row['scores'][label]['whole']) for f, row in rows.items()}
        lengths[arm] = {f: row['extra'][label] for f, row in rows.items()}
        equal_area[arm] = _equal_area(rows, grid, arm)
        if arm != 'archive':
            # A fold's one training aggregate is repeated only within that held region.
            train = {f: row['policies'][arm]['training'] for f, row in rows.items()}
            training[arm] = comparisons.compare(train, held[arm], GROUPS)

    def contrast(a, b):
        omission = spatial_assessment._length({f: lengths[a][f] - lengths[b][f] for f in rows})
        return dict(spatial_assessment._contrast(held[b], held[a]), omission=omission)

    for arm in ARMS:
        if arm != 'late':
            vs_late[arm] = contrast(arm, 'late')
    effects = {}
    for arm in REFERENCES:
        label = key(arm, grid)
        result = contrast(PRIMARY, arm)
        if (result['estimate'] != stats[label]['estimate']
                or fixed_board.paired(fields, key(PRIMARY, grid), label) != result['estimate']):
            raise ValueError('Reported effects disagree with the native pixel counts')
        omissions[arm] = result['omission']
        without[arm] = result['without']
        estimate = result['estimate']
        effects[arm] = dict(
            mean=_effect(estimate['parent'], estimate['delta'], omissions[arm]['mean']),
            regions={g: _effect(v['parent'], v['delta'], omissions[arm]['regions'][g])
                     for g, v in estimate['regions'].items()},
            fields={f: _effect(held[arm][f], delta, omissions[arm]['fields'][f])
                    for f, delta in result['fields'].items()})
    sentinels = {f: _sentinel(fields, grid, f, k, ALL, PRIMARY, 'late') for f, k in SENTINELS.items()}
    return dict(comparisons=stats, omissions=omissions, without=without, training=training, vs_late=vs_late,
                sentinels=sentinels, equal_area=equal_area, effects=effects)


def _decision(grids):
    """The archive is for the fixed ranking. Test the centered arm against its three controls."""
    overlap = grids['overlap']
    stats = overlap['comparisons']
    delta = stats['overlap-late']['estimate']['delta']
    checks = {'better_'+a: stats[key(a, 'overlap')]['estimate']['delta']['dice'] > 0 for a in CONTROLS}
    checks.update(every_exclusion=min(overlap['without']['late'].values()) > 0,
                  original=grids['original']['comparisons']['original-late']['estimate']['delta']['dice'] > 0,
                  precision=delta['precision'] is not None and delta['precision'] >= 0,
                  recall=delta['recall'] >= 0, omission=overlap['omissions']['late']['mean'] <= 0)
    failed = [name for name, ok in checks.items() if not ok]
    return dict(checks=checks, failed=failed, prediction_met=not failed,
                mask_gain=stats['overlap-archive']['estimate']['delta']['dice'] > 0)


def summarize(evaluations, previous):
    """Rebuild both grids from the nine locked evaluations per grid."""
    if set(evaluations) != set(MARKED) or any(set(v) != set(GRIDS) for v in evaluations.values()):
        raise ValueError('Require every marked field on both grids')
    fields, grids = {}, {}
    for grid in GRIDS:
        policies = {}
        rows = {f: evaluations[f][grid] for f in sorted(MARKED)}
        for f, row in rows.items():
            _verify(row, previous, f, grid)
            if policies.setdefault(row['fold'], row['policies']) != row['policies']:
                raise ValueError('Different calibration within one held region')
        grids[grid] = _grid(rows, grid, fields)
    return dict(candidate=key(PRIMARY, 'overlap'), control='overlap-late', reference='overlap-archive',
                fields=fields, grids=grids, comparisons=grids['overlap']['comparisons'], **_decision(grids))


def evidence(result):
    """Compact public review packet with prespecified counterexamples and cutoff diagnostics."""
    grids = {}
    for grid, report in result['grids'].items():
        controls = {}
        for arm in REFERENCES:
            effect = report['comparisons'][key(arm, grid)]['estimate']
            controls[arm] = dict(delta=effect['delta'], relative_dice=effect['relative'],
                                 omission_nm=report['omissions'][arm]['mean'])
        late = report['comparisons'][key('late', grid)]
        regions = {g: dict(delta=row['delta'], without=report['without']['late'][g],
                           omission_nm=report['omissions']['late']['regions'][g])
                   for g, row in late['estimate']['regions'].items()}
        fields = {}
        for f, row in result['fields'].items():
            audit = row['audit'][grid][PRIMARY]
            fields[f] = dict(ratios=row['ratios'][grid], changes=row['transitions'][grid]['vs_late'][PRIMARY],
                             median=audit['median'], effective_raw=audit['rounding']['effective_raw'],
                             rounding_changes=audit['rounding']['changed'], merged_levels=audit['ties']['merged_levels'],
                             changed_skeleton={k: v['changed_skeleton'] for k, v in audit['areas'].items()})
        grids[grid] = dict(primary=late['estimate']['candidate'], controls=controls, regions=regions,
                           fields=fields, sentinels=report['sentinels'], placement=late['metrics'],
                           held_minus_training={a: report['training'][a]['delta'] for a in ARMS},
                           equal_area={a: {k: v['mean'] for k, v in report['equal_area'][a].items()} for a in ALL})
    return dict(grids=grids, checks=result['checks'], failed=result['failed'], prediction_met=result['prediction_met'])
