"""Independent, post-seal measurement for the five paired depth draws.

Scores are fractions. All effects subtract the second operand from the first.
The cross-depth cells are scored separately, never blended into one map here.
Regions are equally weighted and the five schedule pairs are the uncertainty
units. The training-only timing pilot cannot contribute an assessment row.
"""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import time

import numpy as np

from nomad_harness import (evidence, fixed_board, map_evidence, metrics, replication_design,
                           review, smoothing)
from nomad_harness.data import GROUPS, MANIFEST, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.ledger import canonical
from nomad_harness.trial_control import digest, read

from . import paired_scoring as scoring


PAIRS = tuple(f'p{i}' for i in range(1, 6))
CELLS = dict(c=('cross-ab', 'cross-ba'), balanced=('u', 'v'), shared=('shared-a', 'shared-b'),
             m=('ma', 'mb'), f=('fa', 'fb'))
CONTRASTS = {a+'-minus-'+b: (a, b) for a, b in (
    ('c', 'balanced'), ('c', 'u'), ('c', 'v'), ('c', 'm'), ('c', 'f'), ('c', 'shared'),
    ('u', 'm'), ('v', 'f'), ('shared', 'm'), ('shared', 'f'), ('shared', 'balanced'),
    ('cross-ab', 'balanced'), ('cross-ba', 'balanced'))}
PRIMARY = 'c-minus-balanced'
PROFILE = ('Err', 'displacement_nm')
DIAGNOSTICS = ('R', 'F', 'P', *PROFILE, 'Q5', 'Q10', 'Q20')
BINDING = ('pair', 'role', 'seeds', 'fold', 'field', 'calibration', 'heads', 'features')


def _members(name):
    return CELLS.get(name, (name,))


def _chains(ref):
    """Precompute the same per-vertex arc lengths as course_trial.longest_missed."""
    paths = []
    for path in ref['paths']:
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1)*ref['pitch']
        weights = (np.r_[0, steps] + np.r_[steps, 0])/2
        paths.append((tuple(path.astype(int).T), weights))
    return paths


def _omission(mask, paths):
    maxima = []
    for indices, weights in paths:
        run = longest = 0.
        for missing, distance in zip(~mask[indices], weights, strict=True):
            run = run + distance if missing else 0.
            longest = max(longest, run)
        maxima.append(float(longest))
    return map_evidence.available_mean(maxima), maxima


def _measure(score, truth, ref, paths, targets, pool, threshold, matched_threshold):
    """Keep the two operating points separate from the fixed 2% area probes."""
    stats, sites = smoothing.measure(score, truth, ref, threshold)
    result = review.assign(pool['worklists']['contrast'], targets[0], ref['pitch'], targets[3])
    ordinary = score >= threshold
    whole = metrics.binary_metrics(ordinary, truth)
    if any(stats[k] != v for k, v in whole.items()):
        raise ValueError('Held overlap does not match the deployed mask')
    omission, lengths = _omission(ordinary, paths)
    faint = [r for r in sites if r['stratum'] == 'low']
    diag = {k:stats[k] for k in ('area_cutoff', 'R', 'F', 'P', 'routes', 'sites', 'reached', *PROFILE)}
    diag.update(skeleton=int(ref['skeleton'].sum()), faint=len(faint),
                reached_faint=sum(r['reached'] for r in faint), chains=len(paths),
                worklist=result['summary'], **{k:v['value'] for k,v in result['summary'].items()})
    mask = score >= matched_threshold
    missed, other = _omission(mask, paths)
    matched = dict(whole=metrics.binary_metrics(mask, truth), omission_nm=missed)
    values = dict(threshold=threshold, whole=whole, omission_nm=omission, matched=matched, diagnostics=diag)
    detail = dict(profiles=sites, review=result, omission_nm=lengths, matched_omission_nm=other)
    return values, detail


def _shared(details, operands):
    """Contrast medians on the intersection of sites reached by every operand."""
    names = tuple(dict.fromkeys(a for cell in operands for a in ((cell,) if cell in details else _members(cell))))
    profiles = {a:details[a]['profiles'] for a in names}
    sites = [(v['id'], v['reference_contrast']) for v in profiles[names[0]]]
    if any([(v['id'], v['reference_contrast']) for v in p] != sites for p in profiles.values()):
        raise ValueError('Unpaired profile identities or reference contrasts')
    keep = [i for i in range(len(sites)) if all(p[i]['reached'] for p in profiles.values())]
    values = {}
    for name, rows in profiles.items():
        errors = [abs(rows[i]['placed_contrast']-rows[i]['reference_contrast']) for i in keep]
        offsets = [abs(rows[i]['displacement_nm']) for i in keep]
        values[name] = dict(Err=float(np.median(errors)) if keep else None,
                            displacement_nm=float(np.median(offsets)) if keep else None)
    return dict(eligible=len(sites), shared=len(keep), values=values)


def _measure_grid(image, truth, pitch, scores, pools, arms, grid, archive, *, pilot=False):
    ref = evidence.reference(image, truth, pitch)
    targets = review.targets(image, truth, pitch)
    paths = _chains(ref)
    measurements, details = {}, {}
    for arm, record in arms.items():
        match = record['matched'][grid]
        row, details[arm] = _measure(scores[arm], truth, ref, paths, targets, pools[arm],
                                     record['thresholds'][grid], match['threshold'])
        row.update(fitted_state_hash=record['fitted_state_hash'], map=record['maps'][grid],
                   proposals=record['proposals'][grid])
        row['matched'].update(match)
        row['training'] = record['training'][grid]
        measurements[arm] = row
    contrasts = {'late-minus-m':('late','m'), 'late-minus-f':('late','f')} if pilot else CONTRASTS
    shared = {k:_shared(details, names) for k,names in contrasts.items()}
    trace = dict(arms=details, excluded=targets[1], boundary_tie=targets[2],
                 intervals=[dict(id=r['id'], low=r['low']) for r in targets[0]])
    return dict(arms=measurements, shared=shared, details=map_evidence.save_details(archive, trace))


def _pools(path, grid, names):
    return {a:read(path/(grid+'-'+a+'.proposals.json')) for a in names}


def evaluate(data, fold, field, grid, path, prediction, out):
    """The controller first seals every fit, calibration, map and proposal globally."""
    if (field not in MARKED or grid not in GRIDS or fold != MARKED[field]['group']
            or field not in data.folds[fold]['test'] or field in data.folds[fold]['train']
            or prediction.get('role') != 'evaluation' or prediction['pair'] not in PAIRS
            or prediction['field'] != field or prediction['fold'] != fold
            or set(prediction['arms']) != set(scoring.ARMS)):
        raise ValueError('Expected a registered held field and all ten evaluation arms')
    scores = scoring.read_maps(prediction, grid, path)
    pools = _pools(path, grid, scores)
    image, truth, pitch = study_field(field, Path(data.config['data_root']))
    measured = _measure_grid(image, truth, pitch, scores, pools, prediction['arms'], grid,
                             out/'details.json.gz')
    row = {k:prediction[k] for k in BINDING}
    row.update(grid=grid, prediction=prediction['receipt'], **measured)
    return dict(row, receipt=digest(row))


def _size(value):
    return len(canonical(value).encode('utf-8'))


def measure_pilot(data, fold, path, measurement, out):
    """Time six actual training maps. Count the files and canonical JSON payloads separately."""
    wall, cpu = time.monotonic(), time.process_time()
    field = measurement['field']
    if (measurement.get('role') != 'training' or fold != measurement['fold'] or field not in MARKED
            or MARKED[field]['group'] == fold or field not in data.folds[fold]['train']
            or field in data.folds[fold]['test'] or set(measurement['arms']) != {'m', 'f', 'late'}):
        raise ValueError('Only the registered training field and original M, F and late maps may be timed')
    maps = {grid:scoring.read_pilot(measurement, grid, path) for grid in GRIDS}
    image, truth, pitch = study_field(field, Path(data.config['data_root']))
    grids, files = {}, {}
    for grid, scores in maps.items():
        archive = out/(grid+'.details.json.gz')
        grids[grid] = _measure_grid(image, truth, pitch, scores, _pools(path, grid, scores),
                                    measurement['arms'], grid, archive, pilot=True)
        def size_of(suffix):
            return sum((path/(grid+'-'+a+suffix)).stat().st_size for a in scores)
        files[grid] = dict(maps=size_of('.npy'), proposals=size_of('.proposals.json'),
                           details=archive.stat().st_size, measurement=_size(grids[grid]))
    sizes = {k:sum(f[k] for f in files.values()) for k in ('maps','proposals','details','measurement')}
    sizes['prediction'] = _size(measurement)
    pilot = dict(role='training', fold=fold, field=field, prediction=measurement['receipt'], grids=grids,
                 sizes=sizes, grid_bytes=files, product_bytes=sizes['details'],
                 cpu_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-wall)
    return dict(pilot, receipt=digest(pilot))


def _prediction(pair, field, rows):
    """Reconstruct the original two-grid prediction, including all trained operating points."""
    for grid, row in rows.items():
        if (row.get('role') != 'evaluation' or row['pair'] != pair or row['field'] != field
                or row['fold'] != MARKED[field]['group'] or row['grid'] != grid
                or set(row['arms']) != set(scoring.ARMS) or set(row['shared']) != set(CONTRASTS)
                or row['receipt'] != digest({k:v for k,v in row.items() if k != 'receipt'})):
            raise ValueError('Changed assessment, field or pair identity')
    first = rows['original']
    body = {k:first[k] for k in BINDING}
    seeds = body['seeds']
    if (any(any(row[k] != v for k,v in body.items()) for row in rows.values())
            or set(body['heads']) != set(scoring.SINGLES) or set(body['features']) != set(scoring.SINGLES)
            or set(seeds) != {'a','b'} or any(type(s) is not int or not 0 < s < 2**32 for s in seeds.values())
            or seeds['a'] == seeds['b']):
        raise ValueError('Mismatched paired heads, seeds or grids')
    hashes = {a:first['arms'][a]['fitted_state_hash'] for a in scoring.SINGLES}
    if len(set(hashes.values())) != len(hashes):
        raise ValueError('Duplicated paired state')
    arms = {}
    for arm in scoring.ARMS:
        states = {a:hashes[a] for a in scoring.BLENDS.get(arm, (arm,))}
        state = digest(states) if arm in scoring.BLENDS else hashes[arm]
        record = dict(states=states, fitted_state_hash=state, thresholds={}, training={}, matched={},
                      maps={}, proposals={})
        for grid, row in rows.items():
            values = row['arms'][arm]
            match = values['matched']
            if (values['fitted_state_hash'] != state
                    or match['target'] != row['arms']['u']['training']['recall']
                    or match['residual'] != match['actual']['recall'] - match['target']):
                raise ValueError('Different fitted classifier or recall target')
            record['thresholds'][grid] = values['threshold']
            record['training'][grid] = values['training']
            record['matched'][grid] = {k:v for k,v in match.items() if k not in ('whole','omission_nm')}
            record['maps'][grid] = values['map']
            record['proposals'][grid] = values['proposals']
        arms[arm] = record
    if any(row['prediction'] != digest(dict(body, arms=arms)) for row in rows.values()):
        raise ValueError('Assessment does not reproduce the sealed prediction')
    # Only feature, score and proposal hashes can vary across fields within a fold.
    return digest(dict(heads=body['heads'], calibration=body['calibration'],
                       arms={a:{k:v for k,v in r.items() if k not in ('maps','proposals')} for a,r in arms.items()}))


def _scores(arm, field):
    def deployed(record):
        whole = record['whole']
        values = fixed_board.counts(whole)
        if (whole['painted'] != MARKED[field]['drawing']['painted_pixels']
                or whole['predicted'] + whole['painted'] - whole['intersection'] > np.prod(MANIFEST['shape_yx'])):
            raise ValueError('Different native drawing or invalid area')
        return dict(values, omission_nm=record['omission_nm'])

    matched = arm['matched']
    rates = deployed(arm)
    rates.update({'matched_'+k:v for k,v in deployed(matched).items()})
    if (arm['threshold'] == matched['threshold']
            and any(arm[k] != matched[k] for k in ('whole', 'omission_nm'))):
        raise ValueError('Identical thresholds produced different masks')
    diag = arm['diagnostics']
    if (diag['reached_faint'] > diag['faint'] or diag['reached'] > diag['sites']
            or diag['F'] != (diag['reached_faint']/diag['faint'] if diag['faint'] else None)
            or bool(diag['routes']) != (diag['P'] is not None)
            or any(bool(diag['chains']) != (v['omission_nm'] is not None) for v in (arm,matched))):
        raise ValueError('Inconsistent morphology denominators')
    for key, counts in diag['worklist'].items():
        target, hits = counts['targets'], counts['hits']
        if not 0 <= hits <= min(target, counts['returned']) or diag[key] != (hits/target if target else None):
            raise ValueError('Review counts disagree with retrieval')
    rates.update({k:diag[k] for k in DIAGNOSTICS}, training_residual=matched['residual'])
    return rates


def _field(row, missing):
    arms = {}
    location = '/'.join(row[k] for k in ('pair','field','grid'))
    for name, record in row['arms'].items():
        arms[name] = _scores(record, row['field'])
        for key, value in arms[name].items():
            if value is None:
                missing[key].append(location+'/'+name)
    for name, members in CELLS.items():
        arms[name] = map_evidence.aggregate(arms[a] for a in members)
    contrasts = {}
    for name, (a, b) in CONTRASTS.items():
        delta = {k:map_evidence.difference(v, arms[b][k]) for k,v in arms[a].items()}
        sites = row['shared'][name]
        required = set(_members(a)+_members(b))
        if (set(sites['values']) != required or not 0 <= sites['shared'] <= sites['eligible']
                or any(sites['eligible'] != row['arms'][m]['diagnostics']['sites']
                       or sites['shared'] > row['arms'][m]['diagnostics']['reached'] for m in required)):
            raise ValueError('Inconsistent shared profile denominator')
        for key in PROFILE:
            def common(cell):
                return map_evidence.available_mean(sites['values'][m][key] for m in _members(cell))
            delta[key] = map_evidence.difference(common(a), common(b))
            if bool(sites['shared']) != (delta[key] is not None):
                raise ValueError('Shared profile error requires a common reached site')
        if not sites['shared']:
            missing['shared_profiles'].append(location+'/'+name)
        contrasts[name] = delta
    return dict(arms=arms, comparisons=contrasts)


def _average(rows):
    """Equal weights at one nesting level. Missing values always propagate."""
    rows = tuple(rows)
    return {part:{key:map_evidence.aggregate(row[part][key] for row in rows)
                  for key in rows[0][part]} for part in ('arms', 'comparisons')}


def _regions(fields):
    if set(fields) != set(MARKED):
        raise ValueError('Require every marked field exactly once')
    return {g:_average(v for f,v in fields.items() if MARKED[f]['group'] == g) for g in GROUPS}


def _grid(fields):
    regions = _regions(fields)
    without = {g:mean(v['comparisons'][PRIMARY]['dice'] for h,v in regions.items() if g != h) for g in GROUPS}
    return dict(**_average(regions.values()), regions=regions, fields=fields, leave_one_out=without)


def _across_pairs(rows):
    """Average paired effects last, including each full leave-one-region-out estimate."""
    return dict(**_average(rows),
                fields={f:_average(row['fields'][f] for row in rows) for f in MARKED},
                regions={g:_average(row['regions'][g] for row in rows) for g in GROUPS},
                leave_one_out={g:mean(row['leave_one_out'][g] for row in rows) for g in GROUPS})


def _decision(grids, attribution):
    practical, morphology, positive = {}, {}, {}
    failed, missing = [], []
    for grid, report in grids.items():
        delta = report['comparisons']
        practical[grid] = all(delta[k]['dice'] > 0 for k in ('c-minus-u', 'c-minus-v'))
        positive[grid] = [g for g,v in report['regions'].items() if v['comparisons'][PRIMARY]['dice'] > 0]
        if delta[PRIMARY]['dice'] <= 0:
            failed.append(grid+'/mean')
        for omitted, effect in report['leave_one_out'].items():
            if effect <= 0:
                failed.append(grid+'/without/'+omitted)
        checks = {'matched_recall_vs_u':delta['c-minus-u']['matched_recall']}
        for rival in ('u', 'm'):
            contrast = 'c-minus-'+rival
            checks['omission_nm_vs_'+rival] = delta[contrast]['omission_nm']
            checks['T28_omission_nm_vs_'+rival] = report['regions']['T28']['comparisons'][contrast]['omission_nm']
        morphology[grid] = checks
        for name, value in checks.items():
            if value is None:
                missing.append(grid+'/'+name)
    common = sorted(set.intersection(*(set(v) for v in positive.values())))
    if len(common) < 3:
        failed.append('common_regions')
    stable = not failed
    if not practical['overlap']:
        failed.append('overlap/same_depth_rivals')
    for grid, checks in morphology.items():
        for name, value in checks.items():
            if value is not None and (value < 0 if name == 'matched_recall_vs_u' else value > 0):
                failed.append(grid+'/'+name)
    score = attribution['interval'][0] > 0
    supported = score and not failed and not missing
    if not score:
        failed.append('overlap/paired_interval')
    disposition = ('advance' if supported else 'score-only' if score else attribution['conclusion'])
    return dict(supported=supported, score_supported=score, disposition=disposition, practical=practical,
                stable=stable, positive_regions=positive, common_regions=common, morphology=morphology,
                failed=failed, unresolved=missing)


def aggregate(pairs):
    """Seal one equal-region effect per independent schedule block. No partial results."""
    if set(pairs) != set(PAIRS):
        raise ValueError('Require exactly five registered schedule pairs')
    estimates, missing, seeds = {}, defaultdict(list), set()
    for pair in PAIRS:
        fields = pairs[pair]
        if set(fields) != set(MARKED) or any(set(rows) != set(GRIDS) for rows in fields.values()):
            raise ValueError('Every pair requires the nine registered fields on both grids')
        folds, schedule = {}, None
        for field, rows in fields.items():
            binding = _prediction(pair, field, rows)
            fold = MARKED[field]['group']
            current = rows['original']['seeds']
            if schedule is None:
                schedule = current
            if current != schedule or folds.setdefault(fold, binding) != binding:
                raise ValueError('Changed schedule, calibration or trained states across fields')
        if seeds.intersection(schedule.values()):
            raise ValueError('A training draw occurs in more than one pair')
        seeds.update(schedule.values())
        estimates[pair] = dict(seeds=schedule)
        for grid in GRIDS:
            estimates[pair][grid] = _grid({f:_field(v[grid], missing) for f,v in fields.items()})
    grids = {g:_across_pairs([estimates[p][g] for p in PAIRS]) for g in GRIDS}
    draws = {p:estimates[p]['overlap']['comparisons'][PRIMARY]['dice'] for p in PAIRS}
    interval = replication_design.interval(draws.values(), .95)
    effect = interval['mean']
    base = grids['overlap']['arms']['balanced']['dice']
    attribution = dict(grid='overlap', contrast=PRIMARY, metric='dice', effects=draws,
                       effect=effect, relative=effect/base if base else None, df=len(draws)-1,
                       confidence=interval['confidence'], interval=[interval['low'], interval['high']],
                       conclusion=interval['conclusion'])
    unresolved = {k:dict(count=len(v), locations=sorted(v)) for k,v in missing.items()}
    result = dict(inputs=digest(pairs), pairs=estimates, grids=grids, attribution=attribution,
                  decision=_decision(grids, attribution), unresolved=unresolved)
    return dict(result, receipt=digest(result))


def validate(pairs, summary):
    """Replay all endpoints and independently reconstruct primary effects from hit counts."""
    if aggregate(pairs) != summary:
        raise ValueError('Recorded paired assessment differs from the sealed observations')
    for pair, fields in pairs.items():
        for grid in GRIDS:
            def change(field):
                def dice(arm):
                    raw = fields[field][grid]['arms'][arm]['whole']
                    return 2*raw['intersection']/(raw['painted']+raw['predicted'])
                return (dice('cross-ab') + dice('cross-ba'))/2 - (dice('u') + dice('v'))/2
            by_region = [mean(change(f) for f in fields if MARKED[f]['group'] == g) for g in GROUPS]
            observed = summary['pairs'][pair][grid]['comparisons'][PRIMARY]['dice']
            if observed != mean(by_region):
                raise ValueError('Raw field counts disagree with the paired effect')
    return True
