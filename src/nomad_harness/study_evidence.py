"""Trusted evaluation of the four sealed development maps in one private search."""
import base64
import gzip
import json
from math import isfinite

import numpy as np

from . import (controls, encoder_triggers, evidence, losses, map_evidence, mechanisms, metrics,
               native_triggers, review_triggers, smoothing, study_review)
from .data import MANIFEST, MARKED
from .encoder import sha256
from .ledger import digest_bytes
from .research import digest
from .study_recipe import BASES
from .study_roles import seal, verify


def _source():
    return dict(evaluator=sha256(__file__), metrics=map_evidence.source(),
                controls=sha256(controls.__file__), overlap=sha256(metrics.__file__),
                review=sha256(study_review.__file__), retrieval=sha256(review_triggers.__file__),
                native=sha256(native_triggers.__file__), encoder=sha256(encoder_triggers.__file__))


def _alignment(joint, displaced):
    """Check necessary invariants of swapping only the two learned contributions."""
    identity = study_review._score(displaced)
    if np.array_equal(joint, displaced) or np.array_equal(controls.half_roll(joint), displaced):
        raise ValueError('Expected a displaced encoder branch inside the joint prediction')
    # For each pixel and its half-field partner, adding the same native value
    # and bias preserves the ordering of the two learned values, up to ties.
    for direction in (np.less, np.greater):
        change = direction(joint, displaced)
        if np.any(change & controls.half_roll(change)):
            raise ValueError('Inconsistent paired changes in the displaced encoder control')
    return identity


def _field_inputs(search, fold, field, image, truth, pitch):
    if field not in encoder_triggers._scope(search).get(fold, ()):
        raise ValueError('Foreign development field')
    source = MARKED[field]['image']
    drawing = MARKED[field]['drawing']
    if (image.dtype != np.uint8 or list(image.shape) != MANIFEST['shape_yx']
            or digest_bytes(image.tobytes()) != source['sha256_uint8_c_order']
            or pitch != source['axis_i_step_nm'] or pitch != source['axis_j_step_nm']
            or truth.dtype != np.bool_ or truth.shape != image.shape
            or digest_bytes(truth.tobytes()) != drawing['sha256_uint8_c_order']
            or int(truth.sum()) != drawing['painted_pixels']):
        raise ValueError('Wrong image, calibration or reference drawing')
    return source['sha256_uint8_c_order'], drawing['sha256_uint8_c_order']


def _measure(score, threshold, truth, ref):
    """Cross-check the original independent profile, mask and mechanism measurements."""
    values, profiles = smoothing.measure(score, truth, ref, threshold)
    matched = losses.measurements(score, threshold, truth, ref)
    observed = mechanisms.endpoints(score, ref, truth)
    checks = observed[0]
    if (any(values[k] != v for k, v in matched['metrics'].items())
            or values['P'] != checks['P'] or values['routes'] != checks['eligible']
            or any(values[k] != checks['0.02'][k] for k in ('R', 'F'))
            or values['area_cutoff'] != checks['0.02']['cutoff']
            or matched['cutoffs'] != [checks[str(a)]['cutoff'] for a in mechanisms.FRACTIONS]):
        raise ValueError('Inconsistent segmentation or equal-area measurements')
    return dict(values, **checks), profiles, matched, observed


def _sensitivity(score, truth, ref, values, profiles, routes):
    """Retain all Phase 4 perturbations after checking their common operating point."""
    full = evidence.evaluate(score, truth, ref, values['threshold'])
    for area, result in full['areas'].items():
        if any(result[k] != values[area][k] for k in ('R', 'F', 'cutoff')):
            raise ValueError('Equal-area sensitivity changed the benchmark')
    if (full['areas']['0.02']['profiles']['records'] != profiles
            or digest(full['routes']['1000:0']) != routes['routes']
            or digest(full['routes']['1000:0.5']) != routes['shifted']):
        raise ValueError('Changed native profile or route identities')
    return full


def observe(search, fold, field, *, image, truth, pitch, scores, thresholds, displaced):
    """Measure one native field. The caller verifies the isolated output objects before loading."""
    image_id, drawing = _field_inputs(search, fold, field, image, truth, pitch)
    if (set(scores) != set(BASES) or set(thresholds) != set(BASES)
            or any(isinstance(t, (bool, np.bool_)) or not isfinite(t) for t in thresholds.values())):
        raise ValueError('Expected four benchmark maps and calibrated thresholds')
    thresholds = {m: float(thresholds[m]) for m in BASES}
    hashes = {m: study_review._score(scores[m]) for m in BASES}
    shifted = _alignment(scores['W+E'], displaced)
    ref = evidence.reference(image, truth, pitch)
    methods, masks, profiles, matched, observed = {}, {}, {}, {}, {}
    for m in BASES:
        values, profiles[m], matched[m], observed[m] = _measure(scores[m], thresholds[m], truth, ref)
        masks[m] = digest_bytes(matched[m]['mask'].tobytes())
        methods[m] = dict(values, score_hash=hashes[m], mask_hash=masks[m])
    pairs = [(a, b) for a, b in losses.pairs() if a in methods and b in methods]
    loss_counts = {a+' vs '+b: mechanisms.loss_counts(observed[b], observed[a], ref)
                   for a, b in mechanisms.PAIRS}
    shared = {a+' vs '+b: smoothing.shared_errors(profiles[a], profiles[b]) for a, b in pairs}
    routes = encoder_triggers.observe_routes(search, fold, field, truth=truth, ref=ref,
                                             scores=scores, measurements=methods, methods=BASES)
    checks = {k: controls.audit(score, truth, ref) for k, score in controls.controls(image, pitch)}
    perturbations = {}
    for m in BASES:
        rolled = controls.half_roll(scores[m])
        checks['roll_'+m] = controls.audit(rolled, truth, ref)
        perturbations['roll_'+m] = dict(metrics.binary_metrics(rolled >= thresholds[m], truth),
                                       threshold=thresholds[m], score_hash=digest_bytes(rolled.tobytes()))
    checks['shift_E'] = controls.audit(displaced, truth, ref)
    perturbations['shift_E'] = dict(metrics.binary_metrics(displaced >= thresholds['W+E'], truth),
                                    threshold=thresholds['W+E'], score_hash=shifted)
    annotations = {k: v.tolist() for k, v in losses.site_details(truth, ref).items()}
    details = dict(annotations=annotations, perturbations=perturbations, methods={
        m: dict(profiles=profiles[m], ranks={k: v.tolist() for k, v in matched[m]['sites'].items()},
                diagnostics=_sensitivity(scores[m], truth, ref, methods[m], profiles[m], routes['arms'][m]))
        for m in BASES})
    payload = gzip.compress(json.dumps(details, sort_keys=True, separators=(',', ':'),
                                       allow_nan=False).encode(), compresslevel=5, mtime=0)
    calibrated = dict(sources=hashes, details=digest_bytes(payload), sites=len(ref['ids']),
                      thresholds={m: [thresholds[m], *matched[m]['cutoffs']] for m in BASES},
                      comparisons={a+' vs '+b: losses.changes(matched[a], matched[b], truth, ref['strata'])
                                   for a, b in pairs})
    audit = dict(field=field, image=image_id, scores={m: hashes[m] for m in ('L', 'W')}, failures=[])
    return seal(dict(search=search, fold=fold, field=field, pitch=float(pitch), image=image_id,
                     drawing=drawing, implementation=_source(), thresholds=thresholds,
                     score_hashes=hashes, masks=masks, displaced=shifted, methods=methods,
                     counts={m: matched[m]['metrics'] for m in BASES}, shared=shared,
                     losses=calibrated, loss_counts=loss_counts, controls=checks, routes=routes,
                     audit=audit, details=base64.b64encode(payload).decode('ascii')))


def _bind(search, fold, field, row, reviews, source):
    verify(row)
    if ((row['search'], row['fold'], row['field']) != (search, fold, field)
            or row['implementation'] != source or set(reviews) != set(BASES)
            or set(row['methods']) != set(BASES) or set(row['routes']['arms']) != set(BASES)):
        raise ValueError('Incomplete or foreign development evidence')
    for m in BASES:
        item, measured = reviews[m], row['methods'][m]
        verify(item)
        if (item['mask'] != measured['mask_hash'] or item['mask'] != row['masks'][m]
                or item['score'] != row['score_hashes'][m]
                or item['score'] != row['routes']['arms'][m]['logits']
                or measured['threshold'] != row['thresholds'][m]
                or measured['threshold'] != row['losses']['thresholds'][m][0]):
            raise ValueError('Review, route or threshold differs from the observed prediction')
    # Encoder eligibility binds the other three reviews and their shared strata.
    encoder_triggers._review(search, fold, field, 'L', row['methods']['L'], reviews['L'])
    review_triggers._paired(reviews['W'], reviews['L'])


def diagnose(search, *, observations, native, reviews):
    """Join a complete private benchmark to its compact fit and sealed review receipts."""
    folds = encoder_triggers._scope(search)
    for records in (observations, reviews):
        encoder_triggers._complete(folds, records)
    source = _source()
    sites, audit, receipts = {}, {}, {}
    for g, fields in folds.items():
        receipts[g] = {}
        for f in fields:
            row = observations[g][f]
            _bind(search, g, f, row, reviews[g][f], source)
            sites[f] = base64.b64decode(row['details'], validate=True)
            audit[f] = row['audit']
            receipts[g][f] = dict(observation=row['receipt'],
                                  reviews={m: reviews[g][f][m]['receipt'] for m in BASES})

    def collect(key):
        return {g: {f: observations[g][f][key] for f in fields} for g, fields in folds.items()}

    measured = {g: {f: dict(observations[g][f]['methods'], losses=observations[g][f]['loss_counts'])
                    for f in fields} for g, fields in folds.items()}
    mechanism = dict(search=search, implementation=sha256(mechanisms.__file__), fields=measured)
    loss_report = dict(search=search, implementation=sha256(losses.__file__), fields=collect('losses'))
    controls_by_field = collect('controls')
    control_report = dict(search=search, source=digest(mechanism), implementation=source['controls'],
                          fields=controls_by_field, alignment=controls.alignment(measured, controls_by_field))
    routes = collect('routes')
    native_decision = native_triggers.diagnose(
        search, mechanism, loss_report, control_report, native=native, sites=sites, audit=audit,
        routes={f: v for rows in routes.values() for f, v in rows.items()})
    encoder_decision = encoder_triggers.eligibility(
        search, mechanism=mechanism, native=native, reviews=reviews, controls=control_report, routes=routes)
    return seal(dict(search=search, implementation=source, sources=dict(native=digest(native), fields=receipts),
                     mechanisms=mechanism, losses=loss_report, shared=collect('shared'),
                     controls=control_report, routes=routes, native=native_decision, encoder=encoder_decision))
