"""Post-seal assessment of the directional treatment and both frozen controls.

All rates are fractions. All deltas subtract the named control. The separate
chain counts describe the original late mask on the drawing, without assuming
that a bounded omission represents an anatomical break.
"""
import gzip
import json
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np

from nomad_harness import (comparisons, course_trial, fixed_board, matrix_trial, metrics,
                           paired_grids, trial_measure)
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, digest, read, sha256

from . import internal_gaps


CANDIDATE = 'directional'
CONTROLS = ('late', 'intensity')
ARMS = ('late', CANDIDATE, 'intensity')
TOLERANCE = 1e-6
KINDS = ('internal', 'terminal', 'whole', 'coincident')


def _inventory(previous, field, grid):
    """Bind the exact signed, held span archive to this release and field."""
    fold = MARKED[field]['group']
    admission = read(PUBLIC.parent/'cycles'/'omission-check'/'registration.json')
    name = admission['name']
    if name != 'late-gap-inventory':
        raise ValueError('Different omission prerequisite')
    release = checked_result(name, admission['registration'])
    if not release:
        raise ValueError('A published omission inventory is required')
    inventory = release['results']
    routing = inventory['routing']
    late = previous['calibration'][fold]['late']
    if (not inventory['confirmed'] or inventory['missing'] or routing['trial'] != 'five-split-depth'
            or routing['outcome'] != digest(previous) or routing['folds'][fold]['calibration'] != digest(late)):
        raise ValueError('Unverified frozen late comparison or incomplete inventory')
    path, held = matrix_trial.committed(name, {'evaluate'})['evaluate',fold,field]
    if held != inventory['coverage'][fold]['evaluation'][field]:
        raise ValueError('Different held gap inventory')
    record = held[grid]
    product = path/(field+'-'+grid+'.json.gz')
    if (product.name != record['product'] or product.is_symlink() or sha256(product) != record['sha256']):
        raise ValueError('Changed held chain product')
    with gzip.open(product, 'rt', encoding='utf-8') as stream:
        report = json.load(stream)
    if (report['role'] != 'evaluation' or report['field'] != field or report['fold'] != fold
            or report['grid'] != grid or report['threshold'] != late['thresholds'][grid]
            or report['source']['state'] != late['fitted_state_hash']
            or report['source']['training_barrier'] != inventory['training_barrier']
            or any(report[k] != v for k,v in record.items() if k not in ('product','sha256'))
            or report['receipt'] != digest({k:v for k,v in report.items() if k != 'receipt'})):
        raise ValueError('Wrong late source, held chain identity or decision threshold')
    return report, release['result_digest']


def _strata(ref, report, late):
    """Partition unique marked chain pixels, counting shared junctions just once."""
    kinds = {k:set() for k in KINDS}
    for (coords,_), chain in zip(ref.paths,report['chains'],strict=True):
        for span in chain['spans']:
            section = coords[span['start']:span['stop']]
            kinds[span['kind']].update(np.ravel_multi_index(section.T, late.shape).tolist())
    union, ambiguous = set(), set()
    for indices in kinds.values():
        ambiguous.update(union.intersection(indices))
        union.update(indices)
    traced = ref.skeleton & ~ref.untraced
    if union != set(np.flatnonzero(traced & ~late)):
        raise ValueError('Original missed runs do not partition the marked chain sites')
    rows = {k:np.asarray(sorted(indices-ambiguous),dtype=np.intp) for k,indices in kinds.items()}
    rows['ambiguous'] = np.asarray(sorted(ambiguous),dtype=np.intp)
    rows['originally_recovered'] = np.flatnonzero(traced & late)
    rows['all'] = np.flatnonzero(traced)
    return rows


def _changes(strata, before, after, before_score, after_score, after_cutoff):
    """Ask which gains would vanish at the new cutoff without a higher logit."""
    rows = {}
    for name, indices in strata.items():
        old, new = before.ravel()[indices], after.ravel()[indices]
        gained = new & ~old
        prior = before_score.ravel()[indices]
        raised = gained & (after_score.ravel()[indices] > prior)
        required = gained & (prior < after_cutoff)
        rows[name] = dict(sites=len(indices), gained=int(gained.sum()), lost=int((old & ~new).sum()),
                          gained_at_raised_logit=int(raised.sum()), gain_requires_raise=int(required.sum()))
    return rows


def _check_calibration(calibration):
    if (set(calibration) != set(ARMS) or any(not isinstance(v,dict)
            or set(v) != {'threshold','training','matched'} for v in calibration.values())):
        raise ValueError('All three calibrated arms are required')
    target = calibration['late']['training']['recall']
    for row in calibration.values():
        match = row['matched']
        if (not isfinite(row['threshold']) or not isfinite(match['threshold'])
                or not 0 <= target <= 1 or not 0 <= match['actual']['recall'] <= 1
                or match['target'] != target or match['residual'] != match['actual']['recall']-target
                or not 1 <= match['equidistant'] <= match['thresholds']):
            raise ValueError('Inconsistent training recall target, residual or cutoff')


def evaluate(config, field, grid, out, prediction, calibrations, previous):
    """Measure a complete field-grid job after the controller has sealed all predictions."""
    if field not in MARKED or grid not in GRIDS:
        raise ValueError('Unknown registered field or grid')
    fold = MARKED[field]['group']
    _check_calibration(calibrations)
    calibration = {arm:calibrations[arm] for arm in ARMS}
    late = previous['calibration'][fold]['late']
    old = previous['fields'][field]
    base = key('late', grid)
    if (calibration['late']['threshold'] != old['thresholds'][base]
            or calibration['late']['threshold'] != late['thresholds'][grid]
            or calibration['late']['training'] != late['training'][grid]):
        raise ValueError('The original training operating point did not reproduce')

    inventory, release = _inventory(previous, field, grid)
    maps, products, scores = {}, {}, {}
    for arm, row in calibration.items():
        label = key(arm,grid)
        path, pool = prediction/(label+'.npy'), prediction/(label+'.proposals.json')
        score = np.load(path, mmap_mode='r', allow_pickle=False)
        if (path.is_symlink() or pool.is_symlink() or score.dtype != np.float32
                or score.shape != tuple(MANIFEST['shape_yx']) or not np.isfinite(score).all()
                or np.ptp(score) == 0):
            raise ValueError('Invalid native score or proposal product')
        scores[arm] = score
        products[arm] = dict(map=sha256(path), proposals=sha256(pool))
        maps[label] = prediction, label, row['threshold']
    if any(np.any(v < scores['late']) for v in scores.values()):
        raise ValueError('Interruption treatments may only raise the frozen logits')
    ref = internal_gaps.reference(field, Path(config['data_root']))
    reproduced = internal_gaps.measure(scores['late'], calibration['late']['threshold'], ref,
                                       fold=fold, grid=grid, role='evaluation', source=inventory['source'])
    if reproduced != inventory:
        raise ValueError('Frozen score bytes, drawings, signed masks or omission runs changed')
    baseline = {base:old['metrics'][base]['whole']}
    measured = trial_measure.evaluate(config,field,out,maps,key(CANDIDATE,grid),baseline,
                                      course_trial.longest_missed)
    if (measured['extra'][base] != old['extra'][base]
            or any(measured['scores'][base][k] != v for k,v in old['metrics'][base].items())):
        raise ValueError('Late parent failed the released whole, seam, interior or omission check')

    deployed, matched_masks, matched = {}, {}, {}
    for arm, score in scores.items():
        cutoff = calibration[arm]['matched']['threshold']
        deployed[arm] = score >= calibration[arm]['threshold']
        mask = matched_masks[arm] = score >= cutoff
        missed = (measured['extra'][key(arm,grid)] if np.array_equal(mask,deployed[arm])
                  else course_trial.longest_missed(mask,ref.truth,ref.pitch_nm))
        matched[arm] = dict(threshold=cutoff, whole=metrics.binary_metrics(mask,ref.truth), omission_nm=missed)
    strata = _strata(ref,inventory,deployed['late'])
    sites = {}
    for mode, masks in (('deployed',deployed), ('matched',matched_masks)):
        sites[mode] = {}
        for a,b in ((CANDIDATE,'late'), (CANDIDATE,'intensity'), ('intensity','late')):
            cutoff = (calibration if mode == 'deployed' else matched)[a]['threshold']
            sites[mode][a+'-minus-'+b] = _changes(strata,masks[b],masks[a],scores[b],scores[a],cutoff)
    body = dict(measured, field=field, fold=fold, grid=grid, calibration=calibration, matched=matched,
                products=products, sites=sites, inventory=dict(result=release, receipt=inventory['receipt'],
                distinct_bounded_spans=inventory['distinct_bounded_spans'],
                outside_chains=inventory['outside_chains']))
    return dict(body, receipt=digest(body))


def _omissions(changes):
    """Retain every omission, including terminal and whole-chain misses."""
    if set(changes) != set(MARKED) or not all(isfinite(x) for x in changes.values()):
        raise ValueError('A measured omission difference is required for every field')
    regions = {g:mean(x for f,x in changes.items() if MARKED[f]['group'] == g) for g in GROUPS}
    without = {g:mean(x for h,x in regions.items() if g != h) for g in GROUPS}
    return dict(fields=changes, regions=regions, field_mean=mean(changes.values()),
                region_mean=mean(regions.values()), without=without)


def _verify(row, field, grid):
    if (row['field'] != field or row['fold'] != MARKED[field]['group'] or row['grid'] != grid
            or row['receipt'] != digest({k:v for k,v in row.items() if k != 'receipt'})
            or set(row['matched']) != set(ARMS) or set(row['products']) != set(ARMS)):
        raise ValueError('Different grid, assessment or field')
    _check_calibration(row['calibration'])
    for arm, calibration in row['calibration'].items():
        label = key(arm,grid)
        whole = row['scores'][label]['whole']
        matched = row['matched'][arm]
        if (calibration['threshold'] != row['thresholds'][label]
                or calibration['matched']['threshold'] != matched['threshold']
                or whole['painted'] != MARKED[field]['drawing']['painted_pixels']
                or matched['whole']['painted'] != whole['painted']
                or min(row['extra'][label], matched['omission_nm']) < 0):
            raise ValueError('Inconsistent cutoff, drawing or missed length')
        fixed_board.counts(whole)
        fixed_board.counts(matched['whole'])
        if (matched['threshold'] == calibration['threshold']
                and (any(whole[k] != v for k,v in matched['whole'].items())
                     or matched['omission_nm'] != row['extra'][label])):
            raise ValueError('The same cutoff must reproduce the same decision')
    for mode in row['sites'].values():
        for kinds in mode.values():
            for metric, total in kinds['all'].items():
                if sum(x[metric] for k,x in kinds.items() if k != 'all') != total:
                    raise ValueError('Chain strata do not partition the observed sites')


def _sum_sites(rows):
    """Descriptive counts on unique pixels. Scientific endpoints are region weighted."""
    first = next(iter(rows.values()))['sites']
    output = {}
    for mode, contrasts in first.items():
        output[mode] = {}
        for contrast, groups in contrasts.items():
            output[mode][contrast] = {
                name:{k:sum(row['sites'][mode][contrast][name][k] for row in rows.values()) for k in values}
                for name,values in groups.items()}
    return output


def _omission_checks(omission):
    passed = dict(region_mean_nm=omission['region_mean'] < 0, T28_nm=omission['regions']['T28'] < 0)
    passed.update({'without_'+g:v < 0 for g,v in omission['without'].items()})
    return passed


def _checks(grid, compare, matched, omission):
    """All signs are evaluated before rounding. A tie fails an omission test."""
    passed = _omission_checks(omission)
    passed['matched_recall'] = matched['delta']['recall'] >= 0
    if grid == 'overlap':
        passed['dice'] = compare['delta']['dice'] >= 0
    return passed


def summarize(evaluations, fields):
    """Rebuild signed dual-grid contrasts in the controller's benchmark field order."""
    order = tuple(fields)
    if (set(order) != set(MARKED) or len(order) != len(MARKED) or set(evaluations) != set(MARKED)
            or any(set(v) != set(GRIDS) for v in evaluations.values())):
        raise ValueError('Require the nine marked fields once each, with both grids')
    failed, grids, reports = [], {}, {}
    inventories = set()
    for grid in GRIDS:
        rows = {f:evaluations[f][grid] for f in order}
        calibration = {}
        for f, row in rows.items():
            _verify(row,f,grid)
            inventories.add(row['inventory']['result'])
            if calibration.setdefault(row['fold'],row['calibration']) != row['calibration']:
                raise ValueError('Fields in a single fold have different calibrations')
        residuals = {g:{a:r['matched']['residual'] for a,r in c.items()} for g,c in calibration.items()}
        for g in GROUPS:
            failed.extend(f'{grid}/{g}/{a}/training_recall' for a in ARMS
                          if abs(residuals[g][a]) > TOLERANCE)

        estimates = paired_grids.summarize(rows,grid,CANDIDATE,CONTROLS,reports)
        for f,row in rows.items():
            reports[f].setdefault('matched',{})[grid] = row['matched']
            reports[f].setdefault('sites',{})[grid] = row['sites']
            reports[f].setdefault('inventory',{})[grid] = row['inventory']
            reports[f].setdefault('measurements',{})[grid] = row['receipt']
        primary = key(CANDIDATE,grid)
        matched, omissions, checks = {}, {}, {}
        for arm in CONTROLS:
            control = key(arm,grid)
            estimate = estimates[control]['estimate']
            if fixed_board.paired(reports,primary,control) != estimate:
                raise ValueError('Native counts disagree with the registered paired comparison')
            omissions[control] = _omissions({f:r['extra'][primary]-r['extra'][control]
                                             for f,r in rows.items()})
            rates = [{f:fixed_board.counts(r['matched'][name]['whole']) for f,r in rows.items()}
                     for name in (arm,CANDIDATE)]
            result = comparisons.compare(*rates, GROUPS)
            delta = {f:r['matched'][CANDIDATE]['omission_nm']-r['matched'][arm]['omission_nm']
                     for f,r in rows.items()}
            actual = {g:c[CANDIDATE]['matched']['actual']['recall']-c[arm]['matched']['actual']['recall']
                      for g,c in calibration.items()}
            matched[control] = dict(estimate=result, omissions=_omissions(delta), training_delta=actual)
            checks[control] = _checks(grid, estimate, result, omissions[control])
            failed.extend(f'{grid}/{arm}/{test}' for test,value in checks[control].items() if not value)
        grids[grid] = dict(comparisons=estimates, matched=matched, omissions=omissions,
                           sites=_sum_sites(rows), calibration=calibration, residuals=residuals, checks=checks)
    if len(inventories) != 1:
        raise ValueError('Different original inventories across fields or grids')
    summary = dict(candidate=key(CANDIDATE,'overlap'), control=key('late','overlap'),
                   controls=[key(a,'overlap') for a in CONTROLS], fields=reports, grids=grids,
                   inventory=inventories.pop(), tolerance=TOLERANCE, failed=failed, prediction_met=not failed)
    return dict(summary, receipt=digest(summary))


def evidence(summary):
    """Small investigator packet. Numeric rates are fractions and display lines use pp."""
    if summary['receipt'] != digest({k:v for k,v in summary.items() if k != 'receipt'}):
        raise ValueError('Changed interruption decision')
    grids = {}
    for grid, row in summary['grids'].items():
        controls = {}
        for rival in CONTROLS:
            label = key(rival, grid)
            compare = row['comparisons'][label]
            deployed = compare['estimate']
            matched = row['matched'][label]['estimate']
            omission = row['omissions'][label]
            sites = row['sites']['deployed'][CANDIDATE+'-minus-'+rival]
            line = (f"Dice {100*deployed['delta']['dice']:+.5f} pp, "
                    f"matched held recall {100*matched['delta']['recall']:+.5f} pp, "
                    f"omission {omission['region_mean']:+.5f} nm, "
                    f"T28 {omission['regions']['T28']:+.5f} nm")
            controls[rival] = dict(display=line, delta=deployed['delta'], matched_delta=matched['delta'],
                                   relative_dice=deployed['relative'], omission_nm=omission['region_mean'],
                                   regions_nm=omission['regions'], without_nm=omission['without'],
                                   regional_dice={g:x['delta']['dice'] for g,x in deployed['regions'].items()},
                                   route=compare['metrics']['P'], faint=compare['metrics']['F'],
                                   chain_sites={k:sites[k] for k in ('all','internal','terminal','whole')})
        maximum = {a:max(abs(v[a]) for v in row['residuals'].values()) for a in ARMS}
        grids[grid] = dict(controls=controls, max_abs_training_residual=maximum,
                           candidate=row['comparisons'][key('late',grid)]['estimate']['candidate'])
    return dict(candidate=CANDIDATE, grids=grids, failed=summary['failed'],
                prediction_met=summary['prediction_met'], training_tolerance=summary['tolerance'],
                scope='Nine reused drawings. Chain strata follow the original late mask. '
                      'A bounded marked omission cannot establish anatomical continuity.')
