"""Train-fold selection and clean-image propagation for the registered continuity comparison."""
import math
from pathlib import Path

import numpy as np

from . import directional_filter as guidance, directional_sources, trial_measure
from .data import GROUPS, MARKED
from .trial_control import digest, sha256, slug


_METRICS = ('dice', 'precision', 'recall', 'Err', 'displacement_nm', 'reach')


def _partition(search, g, training, held):
    """Check the full training partition before any image, target or score read."""
    if search not in GROUPS or g not in GROUPS or g == search:
        raise ValueError('Expected an original development fold')
    expected = sorted(f for f,row in MARKED.items() if row['group'] not in (search, g))
    validation = sorted(f for f,row in MARKED.items() if row['group'] == g)
    if list(training) != expected or list(held) != validation:
        raise ValueError('Changed training or validation field membership')
    return {region:[f for f in expected if MARKED[f]['group'] == region]
            for region in sorted(set(GROUPS)-{search, g})}


def _field(config, f, score, target, strengths):
    """One clean geometry and one set of drawn training profiles across all settings."""
    from . import directional_measure, evidence
    from .data import study_field

    image, truth, pitch = study_field(f, Path(config['data_root']))
    geometry = guidance.prepare(image, pitch, seed=int(f[1:]))
    ref = evidence.reference(image, truth, pitch)
    rows = {}
    for radius in guidance.SCALES_NM:
        votes = guidance.propagate(geometry, score, radius, arms=('aligned',))
        for strength in strengths:
            value = votes.mix('aligned', strength)
            rows[radius,strength] = directional_measure.matched(value, truth, ref, target)[0]
        del votes
    return rows


def _mean(rows):
    if not rows or any(not math.isfinite(r[k]) for r in rows for k in _METRICS):
        raise ValueError('Incomplete matched measurements')
    return {k:math.fsum(r[k] for r in rows)/len(rows) for k in _METRICS}


def _candidate(radius, strength, groups, fields):
    if set(fields) != {f for names in groups.values() for f in names}:
        raise ValueError('Missing training field in continuity selection')
    missing = sorted(f for f,row in fields.items() if not row['available'])
    regions = {}
    for group, names in groups.items():
        regions[group] = (None if any(f in missing for f in names)
                          else _mean([fields[f]['metrics'] for f in names]))
    return dict(radius_nm=radius, strength=strength, fields=fields, regions=regions,
                metrics=None if missing else _mean(list(regions.values())),
                available=not missing, missing=missing)


def _settings(row):
    return {key:row[key] for key in ('radius_nm', 'strength')}


def calibrate(draw, g, target, strengths):
    """Select by equal-region training profile error using only complete aligned comparisons."""
    strengths = tuple(strengths)
    if (type(target) not in (int, float) or not 0 < target <= 1 or not strengths
            or any(type(v) not in (int, float) or not 0 < v <= 1 for v in strengths)
            or len(set(strengths)) != len(strengths)):
        raise ValueError('Expected an admissible recall target and unique propagation strengths')
    training = draw.training.get(g, [])
    groups = _partition(draw.search, g, training, draw.folds.get(g, []))
    scores = {f:draw.predict(g, f) for f in training}
    anchor = draw.calibration(g, scores)
    records = {(radius,s):{} for radius in guidance.SCALES_NM for s in strengths}
    config = draw.config
    for f in training:
        # The sealed sweep needs all training scores together. Release one plane per field thereafter.
        for key, row in _field(config, f, scores.pop(f), target, strengths).items():
            records[key][f] = row
    candidates = [_candidate(radius, s, groups, rows) for (radius,s), rows in records.items()]

    def rank(row):
        return row['metrics']['Err'], -row['metrics']['dice'], row['strength'], row['radius_nm']

    best = min((row for row in candidates if row['available']), key=rank, default=None)
    return dict(selection=_settings(best) if best is not None else None, candidates=candidates, anchor=anchor)


def _locked(draw, g, f, lock):
    """Check the source and settings of a committed training receipt without rescoring."""
    record, anchor, settings = draw.record, lock['anchor'], lock['selection']
    if (g not in record['folds'] or f not in record['folds'][g] or MARKED[f]['group'] != g
            or f in anchor['training'] or anchor['training'] != record['training'][g]
            or anchor['trial'] != draw.name or anchor['fold'] != g
            or anchor['source'] != record['receipt_digest']
            or anchor['receipt_digest'] != digest({k:v for k,v in anchor.items() if k != 'receipt_digest'})):
        raise ValueError('Mismatched training lock or validation field')
    middle = record['fits'][g]['middle']
    if (anchor['threshold'] != middle['original']['threshold']
            or any(anchor[k] != middle[k] for k in ('fitted_state_hash', 'coordinate_digest', 'target'))):
        raise ValueError('Training lock belongs to a different middle head')
    selected = [r for r in lock['candidates'] if _settings(r) == settings]
    if (len(selected) != 1 or not selected[0]['available'] or selected[0]['missing']
            or set(selected[0]['fields']) != set(anchor['training'])
            or settings['radius_nm'] not in guidance.SCALES_NM):
        raise ValueError('No complete locked training setting')
    thresholds = {a:record['fits'][g][a]['original']['threshold'] for a in directional_sources.ARMS}
    thresholds.update({arm:thresholds['middle'] for arm in guidance.ARMS})
    return dict(selection=dict(settings), thresholds=thresholds, anchor=anchor['receipt_digest'],
                lock=digest(lock), feature=record['fields'][f]['feature'])


def _write(directory, name, geometry, middle, settings):
    votes = guidance.propagate(geometry, middle, settings['radius_nm'])
    products = {}
    for arm in guidance.ARMS:
        value = votes.mix(arm, settings['strength'])
        if value.shape != middle.shape or value.dtype != np.float32 or not np.isfinite(value).all():
            raise ValueError('Invalid native transformed score')
        path = directory/(name+'-'+arm+'.npy')
        with path.open('xb') as output:
            np.save(output, value, allow_pickle=False)
        products[arm] = dict(file=path.name, sha256=sha256(path))
    return products


def predict(draws, g, f, locks, directory):
    """Apply one shared image geometry to the two frozen draws. Never open a held drawing."""
    if (len(draws) != 2 or any(slug(k) != v.name for k,v in draws.items())
            or len({v.offset for v in draws.values()}) != len(draws)
            or len({v.search for v in draws.values()}) != 1
            or any((g,name) not in locks or locks[g,name]['selection'] is None for name in draws)):
        raise ValueError('Expected two distinct locked draws for this field')
    results = {name:_locked(draw, g, f, locks[g,name]) for name,draw in draws.items()}
    first, second = results.values()
    if first['feature'] != second['feature']:
        raise ValueError('The two draws refer to different input images or token grids')
    # Replay both reference pairs before writing any new product.
    for name, draw in draws.items():
        results[name]['source'] = draw.replay(g, f)
    image, pitch = trial_measure.clean(next(iter(draws.values())).config, f)
    geometry = guidance.prepare(image, pitch, seed=int(f[1:]))
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, draw in draws.items():
        middle = draw.reference(g, f, 'middle')
        row = results[name]
        row['products'] = _write(directory, name, geometry, middle, row['selection'])
    return results
