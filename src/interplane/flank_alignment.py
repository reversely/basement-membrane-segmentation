"""Paired horizontal alignment of two visible, censored TEM flank profiles."""
from fractions import Fraction
from statistics import mean

import numpy as np
from scipy.special import expit

from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.trial_control import digest
from . import context_ranking as ranking, selector_assessment


def _order(sites, scores, slots):
    if set(scores) != set(map(ranking.key, sites)) or any(
            not np.isfinite(v['strength']) for v in scores.values()):
        raise ValueError('Expected one finite score per locked opportunity')
    return dict(ranking.order(sites, scores, slots), scores=scores)


def geometry(record, packet):
    """Check the released candidate geometry without a drawing or a new ranking."""
    req, fp = record['request'], record['footprint']
    field, fold = req['field'], req['fold']
    acquisition = MANIFEST['fields'][field]
    sites, slots = packet['sites'], fp['selected']
    final = packet['rankings']['final']
    if (packet['input'] != digest(record) or packet['field'] != field
            or not packet['fold'] == fold == acquisition['group']
            or req['shape'] != MANIFEST['shape_yx'] or slots != 4 or sites[:slots] != record['sites']
            or len(sites) != fp['eligible'] or sorted(s['y'] for s in sites) != fp['centres']
            or list(map(ranking.key, sites)) != packet['rankings']['w']['order']
            or final != _order(sites, final['scores'], slots)):
        raise ValueError('Changed candidate set, review budget or final ranking')
    pitch = acquisition['image']['axis_i_step_nm']
    if req['pitch'] != [pitch, pitch] or acquisition['image']['axis_j_step_nm'] != pitch:
        raise ValueError('Unmatched acquisition calibration')
    height, width = req['shape']
    withheld = set(fp['withheld'])
    stations = np.asarray(req['stations'])
    visible = np.flatnonzero((abs(stations) >= 50) & (abs(stations) <= req['extent']))
    strips = {}
    shapes = set()
    for s in sites:
        x, y, radius = s['x'], s['y'], s['radius']
        rows = y + np.rint(stations/pitch).astype(int)
        # Same last-station-per-native-row rule as microscopy.interplane_inputs.contexts.
        chosen = sorted({int(rows[i]):int(i) for i in visible}.values())
        target = np.unique(rows[abs(stations) <= 20]).tolist()
        upper, lower = (rows[[i for i in chosen if sign*stations[i] > 0]].tolist()
                        for sign in (-1, 1))
        offsets = np.arange(-radius, radius+1)
        cols = x + offsets[abs(offsets*pitch) <= 200]
        if (rows.tolist() != s['rows'] or chosen != s['stations'] or not target
                or not upper or len(upper) != len(lower) or max(upper) >= y or min(lower) <= y
                or not set(target) <= withheld or withheld.intersection(upper+lower)
                or rows.min() < 0 or rows.max() >= height or x-radius < 0 or x+radius >= width
                or radius != int(np.ceil(400/pitch)) or len(cols) < 2):
            raise ValueError('Invalid visible strips, target interval or candidate bounds')
        shapes.add((len(cols), len(upper)))
        strips[ranking.key(s)] = dict(origin=[x,y], columns=[int(cols[0]),int(cols[-1])],
                                      rows=target, upper=upper, lower=lower)
    if len(shapes) != 1:
        raise ValueError('All candidates in a field require the same native strip size')
    length, depth = shapes.pop()
    return dict(field=field, fold=fold, pitch_nm=pitch, length=length, rows_per_flank=depth,
                slots=slots, sites=strips, input=packet['input'], packet=digest(packet))


def predict(record, packet, final):
    """The caller authenticates final.npy against the released product SHA before loading it."""
    geo = geometry(record, packet)
    sites = packet['sites']
    if final.dtype != np.float32 or list(final.shape) != record['request']['shape']:
        raise ValueError('Expected the original native float32 final logits')
    control = packet['rankings']['final']
    profiles = {}
    for s in sites:
        key = ranking.key(s)
        if ranking.strength(final, s, record) != control['scores'][key]:
            raise ValueError('Original final scores did not reproduce')
        strip = geo['sites'][key]
        left, right = strip['columns']
        profiles[key] = {}
        for side in ('upper', 'lower'):
            logits = final[strip[side], left:right+1].astype(np.float64)
            if not np.isfinite(logits).all():
                raise ValueError('Nonfinite visible strip')
            profiles[key][side] = expit(logits).mean(axis=0)

    def rank(offset):
        scores = {k:dict(strength=float(np.mean(v['upper'] * np.roll(v['lower'], offset))))
                  for k,v in profiles.items()}
        return dict(offset=offset, **_order(sites, scores, geo['slots']))

    return dict(field=geo['field'], fold=geo['fold'], geometry=geo, final=control,
                aligned=rank(0), shifts=[rank(k) for k in range(1, geo['length'])],
                profiles={key:{side:values.tolist() for side,values in pair.items()}
                          for key,pair in profiles.items()})


def _exact(value):
    f = Fraction(value)
    return dict(numerator=f.numerator, denominator=f.denominator, value=float(f))


def evaluate(prediction, samples):
    """Contrast aligned selections with each comparator after the panel-wide lock."""
    geo = prediction['geometry']
    field = geo['field']
    if (field not in MARKED or geo['fold'] != MARKED[field]['group']
            or set(samples) != set(geo['sites']) or prediction['aligned']['offset'] != 0
            or [s['offset'] for s in prediction['shifts']] != list(range(1, geo['length']))):
        raise ValueError('Incomplete or unscored paired evaluation')
    for key, obs in samples.items():
        strip = geo['sites'][key]
        if (any(obs[k] != strip[k] for k in ('origin', 'columns', 'rows'))
                or obs['pixels'] != len(strip['rows'])*geo['length']
                or not 0 <= obs['marked'] <= obs['pixels'] or obs['hit'] is not (obs['marked'] > 0)):
            raise ValueError('Target coordinates, counts or hit rule changed')
    aligned = prediction['aligned']

    def contrast(other):
        paired = selector_assessment.outcome(aligned, other, samples)
        observed = selector_assessment.outcome(other, aligned, samples)
        delta = paired['hits'] - observed['hits']
        if paired['slots'] != geo['slots'] or len(paired['gained'])-len(paired['lost']) != delta:
            raise ValueError('Nonmatching review slots or paired counts')
        return dict(hits=observed['hits'], low=observed['low'], high=observed['high'],
                    cutoff_tie=observed['cutoff_tie'], delta_hits=delta,
                    identical=paired['shared']==geo['slots'], retained_count=len(paired['retained']),
                    **{k:paired[k] for k in ('shared','gained','lost','retained')})

    shifts = [dict(offset=s['offset'], **contrast(s)) for s in prediction['shifts']]
    aligned_stats = selector_assessment.outcome(aligned, aligned, samples)
    return dict(field=field, fold=geo['fold'], prediction=digest(prediction), samples=digest(samples),
                slots=geo['slots'], aligned=aligned_stats, final=contrast(prediction['final']), shifts=shifts)


def _aggregate(rows):
    slots = sum(r['slots'] for r in rows)
    aligned = sum(r['aligned']['hits'] for r in rows)
    final = sum(r['final']['hits'] for r in rows)
    # All offsets have equal weight within their field. Pitch determines how
    # many offsets there are and never the weight of that field's four slots.
    shifted = sum(Fraction(sum(s['hits'] for s in r['shifts']),len(r['shifts'])) for r in rows)
    return dict(slots=slots, aligned_hits=aligned, final_hits=final, shifted_hits=_exact(shifted),
                aligned=_exact(Fraction(aligned,slots)), final=_exact(Fraction(final,slots)),
                shifted=_exact(shifted/slots), delta=_exact((aligned-shifted)/slots),
                vs_final=_exact(Fraction(aligned-final,slots)))


def summarize(predictions, evaluations):
    """Decide the two strict inequalities using fractions, with a fixed descriptive comparator."""
    if set(predictions) != set(MANIFEST['fields']) or set(evaluations) != set(MARKED):
        raise ValueError('Expected the full prediction panel and all drawn fields')
    for f,p in predictions.items():
        if (p['field'] != f or p['fold'] != MANIFEST['fields'][f]['group']
                or [s['offset'] for s in p['shifts']] != list(range(1, p['geometry']['length']))):
            raise ValueError('Unpaired field identity or missing offset')
    fields = {}
    for f,r in evaluations.items():
        p = predictions[f]
        if (r['field'] != f or r['fold'] != p['fold'] or r['prediction'] != digest(p)
                or r['slots'] != p['geometry']['slots'] or not r['shifts']
                or [s['offset'] for s in r['shifts']] != [s['offset'] for s in p['shifts']]):
            raise ValueError('Unbound shifted outcomes')
        fields[f] = dict(_aggregate([r]), fold=r['fold'], offsets=len(r['shifts']),
                         identical=sum(s['identical'] for s in r['shifts']),
                         tied=sum(s['cutoff_tie'] for s in r['shifts']),
                         aligned_tie=r['aligned']['cutoff_tie'], final_tie=r['final']['cutoff_tie'])
    regions = {g:_aggregate([r for r in evaluations.values() if r['fold']==g]) for g in GROUPS}
    pooled = _aggregate(list(evaluations.values()))

    def average(key, omit=None):
        return _exact(mean(Fraction(v[key]['numerator'], v[key]['denominator'])
                           for g,v in regions.items() if g != omit))

    region_mean = {k:average(k) for k in ('aligned','shifted','delta','final','vs_final')}
    leave_out = {g:average('delta', g) for g in GROUPS}
    checks = dict(pooled=pooled['delta']['numerator'] > 0,
                  region_mean=region_mean['delta']['numerator'] > 0,
                  different=any(v['identical'] < v['offsets'] for v in fields.values()))
    passed = all(checks.values())
    return dict(prediction_met=passed, decision='support' if passed else 'reject', checks=checks,
                fields=fields, regions=regions, pooled=pooled, region_mean=region_mean, leave_out=leave_out,
                unscored=sum(len(p['geometry']['sites']) for f,p in predictions.items() if f not in MARKED))
