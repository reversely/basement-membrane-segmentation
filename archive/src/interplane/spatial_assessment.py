"""Measure native masks, their changed pixels and placement after all six views are sealed."""
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np

from nomad_harness import (comparisons, course_trial, fixed_board, frontier_measure, metrics,
                           paired_grids, trial_measure)
from nomad_harness.data import GROUPS, MANIFEST, MARKED, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, sha256


ARMS = ('late', 'uniform', 'gaussian50', 'gaussian100', 'pointwise', 'spatial')
CONTROLS = ARMS[:-1]
PRIMARY = ARMS[-1]
REFERENCES = (*CONTROLS, 'archive')


def _policies(calibration, prior, grid):
    if (set(calibration) != set(ARMS) or calibration['late']['threshold'] != prior['thresholds'][grid]
            or calibration['late']['training'] != prior['training'][grid]):
        raise ValueError('Incomplete comparison or different late training operating point')
    target = prior['training'][grid]['recall']
    for arm, policy in calibration.items():
        match = policy['matched']
        if (not isfinite(policy['threshold']) or not isfinite(match['threshold'])
                or match['target'] != target or match['residual'] != match['actual']['recall'] - target
                or not 1 <= match['equidistant'] <= match['thresholds']
                or (arm == 'late' and match['threshold'] != policy['threshold'])
                or (match['threshold'] == policy['threshold'] and match['actual'] != policy['training'])):
            raise ValueError('Invalid training recall target or cutoff')


def _changes(before, after, truth):
    """Use the joint masks. A difference between two totals cannot identify recovered pixels."""
    added, removed = after & ~before, before & ~after
    recovered, lost = int((truth & added).sum()), int((truth & removed).sum())
    return dict(recovered=recovered, lost=lost, new_unmarked=int(added.sum()) - recovered,
                removed_unmarked=int(removed.sum()) - lost)


def _transitions(masks, truth):
    return dict(vs_late={a: _changes(masks['late'], masks[a], truth) for a in ARMS if a != 'late'},
                vs_controls={a: _changes(masks[a], masks[PRIMARY], truth) for a in masks if a != PRIMARY})


def evaluate(data, previous, field, grid, out, directory, calibration):
    fold = MARKED[field]['group']
    if grid not in GRIDS or field not in data.folds[fold]['test'] or field in data.folds[fold]['train']:
        raise ValueError('Unexpected spatial evaluation field')
    _policies(calibration, previous['calibration'][fold]['late'], grid)
    (source, record), _ = frontier_measure.control(data, fold, field, 'archive')
    maps = {key('archive', grid): (source, grid, record['thresholds'][grid])}
    products = {}
    for arm in ARMS:
        label = key(arm, grid)
        file, pool = directory/(label+'.npy'), directory/(label+'.proposals.json')
        if file.is_symlink() or pool.is_symlink():
            raise ValueError('Unexpected link in the sealed prediction')
        products[arm] = dict(map=sha256(file), proposals=sha256(pool))
        maps[label] = directory, label, calibration[arm]['threshold']
    scores = {}
    for arm in (*ARMS, 'archive'):
        path, name, _ = maps[key(arm, grid)]
        score = np.load(path/(name+'.npy'), mmap_mode='r', allow_pickle=False)
        if score.shape != tuple(MANIFEST['shape_yx']) or score.dtype != np.float32 or not np.isfinite(score).all():
            raise ValueError('Incomplete or invalid spatial prediction')
        scores[arm] = score
    old = previous['fields'][field]
    expected = {label: old['metrics'][label]['whole'] for label in (key('late', grid), key('archive', grid))}
    row = trial_measure.evaluate(data.config, field, out, maps, key(PRIMARY, grid), expected,
                                 course_trial.longest_missed)
    _, truth, pitch = study_field(field, Path(data.config['data_root']))
    deployed, matched_masks, matched = {}, {}, {}
    for arm, score in scores.items():
        label = key(arm, grid)
        mask = deployed[arm] = score >= row['thresholds'][label]
        if arm == 'archive':
            continue
        cutoff = calibration[arm]['matched']['threshold']
        selected = matched_masks[arm] = score >= cutoff
        omission = (row['extra'][label] if np.array_equal(selected, mask)
                    else course_trial.longest_missed(selected, truth, pitch))
        matched[arm] = dict(threshold=cutoff, whole=metrics.binary_metrics(selected, truth), omission_nm=omission)
    transitions = dict(deployed=_transitions(deployed, truth), matched=_transitions(matched_masks, truth))
    body = dict(row, field=field, fold=fold, grid=grid, products=products, policies=calibration,
                matched=matched, transitions=transitions)
    return dict(body, receipt=digest(body))


def _check_change(change, before, after):
    if (any(type(v) is not int or v < 0 for v in change.values())
            or change['recovered'] > before['painted'] - before['intersection']
            or change['lost'] > before['intersection']
            or change['removed_unmarked'] > before['predicted'] - before['intersection']
            or change['new_unmarked'] > int(np.prod(MANIFEST['shape_yx'])) - before['painted']
            - before['predicted'] + before['intersection']
            or after['intersection'] - before['intersection'] != change['recovered'] - change['lost']
            or after['predicted'] - before['predicted'] != change['recovered'] - change['lost']
            + change['new_unmarked'] - change['removed_unmarked']):
        raise ValueError('Changed pixels disagree with native overlap counts')


def _check_controls(report, original, grid):
    for arm in ('late', 'archive'):
        label = key(arm, grid)
        if any(report[k][label] != original[k][label] for k in ('metrics', 'extra', 'thresholds')):
            raise ValueError('Frozen field or archive measurement changed')


def _verify(row, previous, field, grid):
    fold = MARKED[field]['group']
    primary = key(PRIMARY, grid)
    others = {key(a, grid) for a in REFERENCES}
    assessment = row['assessment']
    if (row['receipt'] != digest({k: v for k, v in row.items() if k != 'receipt'})
            or (row['field'], row['fold'], row['grid']) != (field, fold, grid)
            or any(set(row[k]) != set(ARMS) for k in ('products', 'matched'))
            or set(assessment['comparisons']) != others
            or set(assessment['losses']) != {primary+' vs '+k for k in others}
            or any(set(row[k]) != {primary, *others} for k in ('scores', 'thresholds', 'extra'))):
        raise ValueError('Incomplete spatial evaluation or changed receipt')
    _policies(row['policies'], previous['calibration'][fold]['late'], grid)
    _check_controls(trial_measure.field_report(row), previous['fields'][field], grid)
    deployed = {a: row['scores'][key(a, grid)]['whole'] for a in (*ARMS, 'archive')}
    matched = {a: row['matched'][a]['whole'] for a in ARMS}
    for arm, policy in row['policies'].items():
        label = key(arm, grid)
        fixed = row['matched'][arm]
        if (row['thresholds'][label] != policy['threshold'] or fixed['threshold'] != policy['matched']['threshold']
                or not all(isfinite(v) and v >= 0 for v in (fixed['omission_nm'], row['extra'][label]))):
            raise ValueError('Inconsistent thresholds or omission measurements')
        if fixed['threshold'] == policy['threshold'] and (
                fixed['omission_nm'] != row['extra'][label]
                or any(deployed[arm][k] != v for k, v in matched[arm].items())):
            raise ValueError('Equal cutoffs must select identical masks')
    for mode, counts in (('deployed', deployed), ('matched', matched)):
        for score in counts.values():
            fixed_board.counts(score)
            if (score['painted'] != MARKED[field]['drawing']['painted_pixels']
                    or score['painted'] + score['predicted'] - score['intersection'] > np.prod(MANIFEST['shape_yx'])):
                raise ValueError('Different drawing or invalid pixel totals')
        changes = row['transitions'][mode]
        for arm in ARMS[1:]:
            _check_change(changes['vs_late'][arm], counts['late'], counts[arm])
        for arm in set(counts) - {PRIMARY}:
            _check_change(changes['vs_controls'][arm], counts[arm], counts[PRIMARY])
        if changes['vs_controls']['late'] != changes['vs_late'][PRIMARY]:
            raise ValueError('Inconsistent primary pixel transition')


def _length(deltas):
    regions = {g: mean(v for f, v in deltas.items() if MARKED[f]['group'] == g) for g in GROUPS}
    return dict(fields=deltas, regions=regions, mean=mean(regions.values()))


def _contrast(before, after):
    estimate = comparisons.compare(before, after, GROUPS)
    without = {g: mean(row['delta']['dice'] for h, row in estimate['regions'].items() if g != h)
               for g in GROUPS}
    return dict(estimate=estimate, without=without,
                fields={f: comparisons.effect(before[f], after[f]) for f in MARKED})


def _grid(rows, grid, fields):
    stats = paired_grids.summarize(rows, grid, PRIMARY, REFERENCES, fields)
    matched, omissions, training, without, vs_late = {}, {}, {}, {}, {}
    for f, row in rows.items():
        for name in ('matched', 'transitions', 'policies'):
            fields[f].setdefault(name, {})[grid] = row[name]
    for mode in ('deployed', 'matched'):
        held, lengths = {}, {}
        for arm in ((*ARMS, 'archive') if mode == 'deployed' else ARMS):
            label = key(arm, grid)
            if mode == 'deployed':
                held[arm] = {f: fixed_board.counts(row['scores'][label]['whole']) for f, row in rows.items()}
                lengths[arm] = {f: row['extra'][label] for f, row in rows.items()}
            else:
                held[arm] = {f: fixed_board.counts(row['matched'][arm]['whole']) for f, row in rows.items()}
                lengths[arm] = {f: row['matched'][arm]['omission_nm'] for f, row in rows.items()}
            if arm != 'archive':
                policies = {f: row['policies'][arm] for f, row in rows.items()}
                train = {f: (p['training'] if mode == 'deployed' else p['matched']['actual'])
                         for f, p in policies.items()}
                # One equal-region training mean per fold, repeated only within that held region.
                training.setdefault(arm, {})[mode] = comparisons.compare(train, held[arm], GROUPS)

        def contrast(a, b):
            omission = _length({f: lengths[a][f] - lengths[b][f] for f in rows})
            return dict(_contrast(held[b], held[a]), omission=omission)

        for arm in ARMS[1:]:
            vs_late.setdefault(arm, {})[mode] = contrast(arm, 'late')
        for arm in (REFERENCES if mode == 'deployed' else CONTROLS):
            result = contrast(PRIMARY, arm)
            if mode == 'matched':
                matched[arm] = result
                continue
            label = key(arm, grid)
            if (stats[label]['estimate'] != result['estimate']
                    or fixed_board.paired(fields, key(PRIMARY, grid), label) != result['estimate']):
                raise ValueError('Different reported and reconstructed comparisons')
            omissions[arm] = result['omission']
            without[arm] = result['without']
    return dict(comparisons=stats, matched=matched, omissions=omissions, without=without,
                vs_late=vs_late, training=training)


def _decision(grids):
    overlap = grids['overlap']
    estimate = overlap['comparisons']['overlap-late']['estimate']
    delta = estimate['delta']
    checks = {'better_'+a: overlap['comparisons'][key(a, 'overlap')]['estimate']['delta']['dice'] > 0
              for a in REFERENCES}
    checks.update(majority=estimate['wins'] > len(GROUPS)//2,
                  every_exclusion=min(overlap['without']['late'].values()) > 0,
                  original=grids['original']['comparisons']['original-late']['estimate']['delta']['dice'] > 0,
                  matched=overlap['matched']['late']['estimate']['delta']['dice'] > 0,
                  omission=overlap['omissions']['late']['mean'] < 0,
                  precision=delta['precision'] is not None and delta['precision'] >= 0,
                  recall=delta['recall'] >= 0)
    failed = [k for k, ok in checks.items() if not ok]
    return dict(checks=checks, failed=failed, prediction_met=not failed, mask_gain=checks['better_archive'])


def summarize(evaluations, previous):
    if set(evaluations) != set(MARKED) or any(set(v) != set(GRIDS) for v in evaluations.values()):
        raise ValueError('Require all nine fields on each grid')
    fields, grids = {}, {}
    for grid in GRIDS:
        rows = {f: evaluations[f][grid] for f in sorted(MARKED)}
        policies = {}
        for field, row in rows.items():
            _verify(row, previous, field, grid)
            if policies.setdefault(row['fold'], row['policies']) != row['policies']:
                raise ValueError('Calibration changed across fields in one held region')
        grids[grid] = _grid(rows, grid, fields)
    return dict(candidate='overlap-spatial', control='overlap-late', reference='overlap-archive',
                fields=fields, grids=grids, comparisons=grids['overlap']['comparisons'], **_decision(grids))


def evidence(summary):
    """Give the reviewer the control effects, counterexamples and potential overfit on both grids."""
    grids = {}
    for grid, report in summary['grids'].items():
        controls = {}
        for arm in REFERENCES:
            stats = report['comparisons'][key(arm, grid)]
            estimate = stats['estimate']
            result = dict(delta=estimate['delta'], relative_dice=estimate['relative'],
                          omission_nm=report['omissions'][arm]['mean'])
            if arm != 'archive':
                result['matched'] = report['matched'][arm]['estimate']['delta']
            controls[arm] = result
        late = report['comparisons'][key('late', grid)]
        effects = report['vs_late'][PRIMARY]
        regions = {g: dict(delta=row['delta'], matched=effects['matched']['estimate']['regions'][g]['delta'],
                           omission_nm=report['omissions']['late']['regions'][g],
                           without=report['without']['late'][g])
                   for g, row in late['estimate']['regions'].items()}
        changes = [row['transitions'][grid]['deployed']['vs_late'][PRIMARY] for row in summary['fields'].values()]
        grids[grid] = dict(controls=controls, regions=regions, primary=late['estimate']['candidate'],
                           placement=late['metrics'], matched_omission_nm=effects['matched']['omission']['mean'],
                           held_minus_training={a: report['training'][a]['deployed']['delta'] for a in ARMS},
                           changes={k: sum(row[k] for row in changes) for k in changes[0]})
    return dict(grids=grids, checks=summary['checks'], failed=summary['failed'],
                prediction_met=summary['prediction_met'])
