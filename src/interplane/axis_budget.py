"""Fixed native-pixel budgets on the two published orientations and their frozen logit mean."""
from fractions import Fraction
from hashlib import sha256
from math import isfinite
from statistics import mean

import numpy as np

from nomad_harness import course_trial, fixed_board, geometry, metrics
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest
from . import directional_gaps as seals, internal_gaps


ARMS = ('acquired', 'transpose', 'mean')
CONTROLS = ARMS[:-1]
PRIMARY = ARMS[-1]
BUDGETS = ('0.8', '1.0', '1.2')
SHAPE = tuple(MANIFEST['shape_yx'])
PIXELS = int(np.prod(SHAPE))


def _hash(array):
    return sha256(np.ascontiguousarray(array)).hexdigest()


def budgets(count):
    """Nearest integer at four, five and six fifths. Fifths cannot land on a half pixel."""
    if type(count) is not int or not 0 < count <= PIXELS:
        raise ValueError('Missing acquired prediction area')
    sizes = {b: min(PIXELS, (count*n + 2)//5) for b, n in zip(BUDGETS, (4, 5, 6), strict=True)}
    if not 0 < sizes['0.8'] < sizes['1.0'] < sizes['1.2'] < PIXELS:
        raise ValueError('Equal, empty or exhaustive budgets cannot test spatial ranking')
    return sizes


def _rank(score):
    """Independent nonlinear witness. Cubing every finite binary32 value fits in binary64."""
    raw = score.ravel(order='C')
    z = raw.astype(np.float64)
    cube = z*z*z
    del z
    order = np.argsort(-cube, kind='stable')
    ordered = cube[order]
    del cube
    original = raw[order]
    equal = original[1:] == original[:-1]
    if (not np.isfinite(ordered).all() or np.any(original[1:] > original[:-1])
            or np.any(ordered[1:] > ordered[:-1])
            or not np.array_equal(equal, ordered[1:] == ordered[:-1])
            or np.any(equal & (order[1:] <= order[:-1]))):
        raise ValueError('Nonlinear transform changed the strict ordering or coordinate ties')
    return order, int(raw.size - equal.sum())


def _select(score, sizes):
    raw = score.ravel(order='C')
    order, levels = _rank(score)
    positions = [raw.size - k for k in sizes.values()]
    cutoffs = np.partition(raw, positions)[positions]
    masks, records = {}, {}
    for (budget, k), cutoff in zip(sizes.items(), cutoffs, strict=True):
        chosen = raw > cutoff
        above = int(chosen.sum())
        ties = np.flatnonzero(raw == cutoff)
        take = k - above
        if not 1 <= take <= len(ties):
            raise ValueError('Inconsistent native order statistic')
        chosen[ties[:take]] = True
        if int(chosen.sum()) != k or not chosen[order[:k]].all():
            raise ValueError('Different selection under the strictly increasing transform')
        masks[budget] = chosen.reshape(SHAPE)
        records[budget] = dict(cutoff=float(cutoff), above=above, tied=len(ties), taken=take,
                               last_tie=list(map(int, divmod(int(ties[take-1]), SHAPE[1]))),
                               mask_sha256=_hash(chosen), monotone=True)
    return masks, records, levels


def propose(field, grid, maps, threshold):
    """Use the full common support of the signed reflected W filters and complete grid projections."""
    if (field not in MARKED or grid not in GRIDS or set(maps) != set(ARMS)
            or not isfinite(threshold) or float(np.float32(threshold)) != threshold):
        raise ValueError('Expected a native field, grid and locked float32 cutoff')
    for score in maps.values():
        if (score.shape != SHAPE or score.dtype != np.float32 or not np.isfinite(score).all()
                or score.min() == score.max()):
            raise ValueError('Expected full finite native score support for every view')
    a, t = (maps[arm] for arm in CONTROLS)
    if not np.array_equal(maps[PRIMARY], (a + t)/2):
        raise ValueError('Frozen orientation mean changed')
    acquired = a >= threshold
    count = int(acquired.sum())
    sizes = budgets(count)
    predictions = {b: dict(k=k, arms={}) for b, k in sizes.items()}
    selections = {b: {} for b in sizes}
    scores = {}
    for arm in ARMS:
        masks, records, levels = _select(maps[arm], sizes)
        scores[arm] = dict(sha256=_hash(maps[arm]), levels=levels)
        for b in sizes:
            predictions[b]['arms'][arm] = records[b]
            selections[b][arm] = masks[b]
    if not np.array_equal(acquired, selections['1.0']['acquired']):
        raise ValueError('Acquired count did not restore the original cutoff mask')
    body = dict(field=field, fold=MARKED[field]['group'], grid=grid, threshold=float(threshold),
                acquired_count=count, valid_pixels=PIXELS, scores=scores, budgets=predictions)
    return seals._seal(body), selections


def _geometry(field, truth, reference, pitch):
    meta = MARKED[field]
    if (reference.field != field or truth.dtype != bool or truth.shape != SHAPE
            or not isfinite(pitch) or not pitch == reference.pitch_nm == meta['image']['axis_i_step_nm']
            == meta['image']['axis_j_step_nm'] > 0 or not reference.paths
            or int(truth.sum()) != meta['drawing']['painted_pixels'] or not np.array_equal(truth, reference.truth)):
        raise ValueError('Missing or different native drawing, chains or physical calibration')
    skeleton = geometry.thin(truth)
    if not np.array_equal(skeleton, reference.skeleton):
        raise ValueError('Different skeleton')
    chain_ids = []
    for path, (coords, weights) in zip(geometry.chains(skeleton), reference.paths, strict=True):
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1)*pitch
        expected = (np.r_[0, steps] + np.r_[steps, 0])/2
        if not np.array_equal(coords, path) or not np.array_equal(weights, expected):
            raise ValueError('Changed chain order or physical weights')
        chain_ids.append([_hash(coords), _hash(weights)])
    return dict(pitch_nm=pitch, truth_sha256=_hash(truth), chains=len(chain_ids), ordered=digest(chain_ids))


def _measure(mask, truth, reference, drawing):
    lengths = [internal_gaps._chain(i, coords, weights, mask, drawing)['longest_nm']
               for i, (coords, weights) in enumerate(reference.paths)]
    omission = mean(lengths)
    if omission != course_trial.longest_missed(mask, truth, reference.pitch_nm):
        raise ValueError('Chain omissions differ from the original Phase 4 implementation')
    return dict(whole=metrics.binary_metrics(mask, truth), omission_nm=omission, longest_nm=max(lengths),
                per_chain_nm=lengths, mask_sha256=_hash(mask))


def evaluate(prediction, selections, truth, reference, pitch):
    """Evaluate only the committed native masks. Reference is internal_gaps.reference(field, root)."""
    seals._verify(prediction)
    field, fold, grid = (prediction[k] for k in ('field', 'fold', 'grid'))
    sizes = budgets(prediction['acquired_count'])
    if (fold != MARKED[field]['group'] or grid not in GRIDS or prediction['valid_pixels'] != PIXELS
            or set(prediction['budgets']) != set(sizes) or set(selections) != set(sizes)):
        raise ValueError('Changed budget panel')
    previous = {}
    for b, k in sizes.items():
        row, masks = prediction['budgets'][b], selections[b]
        if row['k'] != k or set(masks) != set(ARMS) or set(row['arms']) != set(ARMS):
            raise ValueError('Incomplete matched selection')
        for arm, mask in masks.items():
            item = row['arms'][arm]
            if (mask.dtype != bool or mask.shape != SHAPE or int(mask.sum()) != k
                    or item['mask_sha256'] != _hash(mask) or item['monotone'] is not True
                    or item['above'] + item['taken'] != k or not 1 <= item['taken'] <= item['tied']
                    or arm in previous and np.any(previous[arm] & ~mask)):
                raise ValueError('Different selected pixels or tie budget')
        previous = masks
    physical = _geometry(field, truth, reference, pitch)
    drawing = MARKED[field]['drawing']['sha256_uint8_c_order']
    measured = {}
    for b, k in sizes.items():
        masks = selections[b]
        arms = {a: _measure(masks[a], truth, reference, drawing) for a in ARMS}
        changes = {}
        for control in CONTROLS:
            added = masks[PRIMARY] & ~masks[control]
            removed = masks[control] & ~masks[PRIMARY]
            changes[control] = dict(exchanged=int(added.sum()), gained=int((added & truth).sum()),
                                    lost=int((removed & truth).sum()))
        measured[b] = dict(k=k, arms=arms, changes=changes)
    return seals._seal(dict(field=field, fold=fold, grid=grid, prediction=prediction['receipt'],
                            geometry=physical, budgets=measured))


def _verify(field, grid, evaluation):
    seals._verify(evaluation)
    ref = evaluation['geometry']
    rows = evaluation['budgets']
    if ((evaluation['field'], evaluation['fold'], evaluation['grid']) != (field, MARKED[field]['group'], grid)
            or ref['pitch_nm'] != MARKED[field]['image']['axis_i_step_nm'] or ref['chains'] < 1
            or set(rows) != set(BUDGETS)):
        raise ValueError('Changed field, grid, pitch or chains')
    for b, size in budgets(rows['1.0']['k']).items():
        row = rows[b]
        if row['k'] != size or set(row['arms']) != set(ARMS) or set(row['changes']) != set(CONTROLS):
            raise ValueError('Different budget or missing arm')
        for item in row['arms'].values():
            whole, lengths = item['whole'], item['per_chain_nm']
            fixed_board.counts(whole)
            if (whole['predicted'] != size or whole['painted'] != MARKED[field]['drawing']['painted_pixels']
                    or len(lengths) != ref['chains'] or not all(isfinite(x) and x >= 0 for x in lengths)
                    or mean(lengths) != item['omission_nm'] or max(lengths) != item['longest_nm']):
                raise ValueError('Inconsistent marked counts or longest omissions')
        for control, change in row['changes'].items():
            a, c = (row['arms'][k]['whole'] for k in (PRIMARY, control))
            exchanged, gained, lost = (change[k] for k in ('exchanged', 'gained', 'lost'))
            if (any(type(v) is not int or v < 0 for v in change.values())
                    or not max(gained, lost) <= exchanged <= min(size, PIXELS-size)
                    or gained > c['painted'] - c['intersection'] or lost > c['intersection']
                    or exchanged-lost > size-c['intersection']
                    or exchanged-gained > PIXELS-size-c['painted']+c['intersection']
                    or gained-lost != a['intersection']-c['intersection']):
                raise ValueError('Inconsistent gained or lost marks')


def _difference(row, control):
    a, c = (row['arms'][k] for k in (PRIMARY, control))
    return dict(recall=Fraction(a['whole']['intersection']-c['whole']['intersection'], a['whole']['painted']),
                omission_nm=Fraction(a['omission_nm'])-Fraction(c['omission_nm']),
                longest_nm=Fraction(a['longest_nm'])-Fraction(c['longest_nm']))


def _average(rows):
    items = tuple(rows)
    return {k: mean(v[k] for v in items) for k in items[0]}


def _display(row):
    return dict(recall_pp=float(100*row['recall']), **{k: float(v) for k, v in row.items()})


def _favorable(delta):
    return delta['recall'] > 0 and delta['omission_nm'] < 0


def _contrast(rows, control):
    fields = {f: _difference(row, control) for f, row in rows.items()}
    regions = {g: _average(v for f, v in fields.items() if MARKED[f]['group'] == g) for g in GROUPS}
    without = {g: _average(v for h, v in regions.items() if h != g) for g in GROUPS}
    changes = {k: sum(row['changes'][control][k] for row in rows.values()) for k in ('gained', 'lost', 'exchanged')}
    return dict(fields={f: _display(v) for f, v in fields.items()}, changes=changes,
                regions={g: _display(v) for g, v in regions.items()}, delta=_display(_average(regions.values())),
                without={g: _display(v) for g, v in without.items()})


def _decision(controls):
    joint = [g for g in GROUPS if all(_favorable(controls[c]['regions'][g]) for c in CONTROLS)]
    checks = dict(four_regions=len(joint) >= 4)
    for arm in CONTROLS:
        checks[arm+'_recall'] = all(controls[arm]['without'][g]['recall'] > 0 for g in GROUPS)
        checks[arm+'_omission'] = all(controls[arm]['without'][g]['omission_nm'] < 0 for g in GROUPS)
    return dict(controls=controls, joint_regions=joint, checks=checks, passed=all(checks.values()))


def summarize(evaluations):
    if set(evaluations) != set(MARKED) or any(set(v) != set(GRIDS) for v in evaluations.values()):
        raise ValueError('Every marked field and both grids are required')
    for f, rows in evaluations.items():
        for grid, row in rows.items():
            _verify(f, grid, row)
        if rows['original']['geometry'] != rows['overlap']['geometry']:
            raise ValueError('Different chain geometry across grids')
    grids, checks = {}, {}
    for grid in GRIDS:
        grids[grid] = {}
        for b in BUDGETS:
            rows = {f: v[grid]['budgets'][b] for f, v in evaluations.items()}
            block = grids[grid][b] = _decision({c: _contrast(rows, c) for c in CONTROLS})
            checks[grid+'/'+b] = block['passed']
    passed = all(checks.values())
    summary = dict(grids=grids, inputs=digest(evaluations), checks=checks, prediction_met=passed,
                   status='supported' if passed else 'rejected',
                   scope='Exploratory ranking on reused drawings. No independent tissue or boundary evidence.')
    return dict(summary=summary, prediction_met=passed, checks=checks, status=summary['status'])


def evidence(summary):
    """Report the weakest exclusion for each control, including negative and tied contrasts."""
    summary = summary.get('summary', summary)
    grids = {}
    for grid, blocks in summary['grids'].items():
        grids[grid] = {}
        for b, block in blocks.items():
            controls = {}
            for arm, row in block['controls'].items():
                without = row['without']
                controls[arm] = dict(delta=row['delta'], changes=row['changes'],
                                     min_recall_pp=min(v['recall_pp'] for v in without.values()),
                                     max_omission_nm=max(v['omission_nm'] for v in without.values()))
            grids[grid][b] = dict(controls=controls, joint_regions=block['joint_regions'], checks=block['checks'])
    return dict(summary, grids=grids)
