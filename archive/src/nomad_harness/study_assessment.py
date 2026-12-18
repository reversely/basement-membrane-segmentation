"""Join sealed native split products inside a single development search."""
from dataclasses import asdict
from pathlib import Path

import numpy as np

from . import (encoder_triggers, finalist, study_build, study_evidence, study_products,
               study_queue, study_review, study_roles as roles)
from .data import MANIFEST, MARKED, study_field
from .ledger import digest_bytes
from .research import digest
from .study_recipe import BASES, Procedure


def _compact(split, products):
    """Check the split before opening any objects. Keep exactly the standard compact records."""
    if set(products) != set(BASES):
        raise ValueError('Expected all four native split products')
    native = {}
    build = study_build.identity(study_build.package())
    for method in BASES:
        product = products[method]
        compact = study_products.compact(product)
        fitted, record = product['fitted'], product['record']
        roles.verify(fitted)
        procedure = Procedure(method).record()
        signature = dict(method=method, procedure=procedure, build=build)
        if (fitted['split'] != asdict(split) or fitted['procedure'] != procedure
                or fitted['build'] != build or fitted['frozen_from'] is not None
                or fitted['barrier'] is not None or record['source_digest'] != digest(signature)
                or record['search'] != split.search or record['fit'] != fitted['receipt']
                or fitted['train_fields'] != record['train_fields']
                or fitted['coordinate_digest'] != record['coordinate_digest']
                or fitted['threshold'] != record['threshold']
                or set(product['predictions']) != set(split.targets)
                or record['predictions'] != {f: p['receipt'] for f, p in product['predictions'].items()}):
            raise ValueError('Different split, native procedure or prediction lineage')
        finalist._fold(record, split.search, split.fold, method, split.offset)
        native[study_queue.identity(split, method)] = compact
    encoder_triggers._fits(split.search, split.fold, native)
    if len({(r['coordinate_digest'], r['runtime_digest']) for r in native.values()}) != 1:
        raise ValueError('Native fits use different training draws or runtime')
    return native


def _load(config, storage, product, field):
    """Open the one requested original prediction and compare its bytes to the scored archive."""
    study_products.verify_product(storage, product)
    fitted, record = product['fitted'], product['record']
    prediction = product['predictions'][field]
    source = prediction['source']
    procedure = Procedure(**fitted['procedure'])
    if (record['runtime_digest'] != digest(config['runtime'])
            or record['measurement_version'] != config['measurement_version']
            or source['working_shape'] != MANIFEST['shape_yx']
            or source['working_image'] != source['image']
            or source['working_pitch_nm'] != source['pitch_nm']
            or ('displaced' in prediction) != (procedure.method == 'W+E')):
        raise ValueError('Changed benchmark runtime, native grid or alignment control')
    score, mask = study_products.verified_prediction(config, storage, fitted, field, prediction)
    if procedure.encoded and (record['encoder_identity'] != config['encoder_identity']
                              or source['grids'][0]['tokens'] != record['feature_cache_hashes'][field]):
        raise ValueError('Different encoder or prediction token volume')
    path = Path(storage)/'objects'/(product['artifact_hash']+'.npz')
    with np.load(path, allow_pickle=False) as maps:
        if sorted(maps.files) != sorted(record['validation_fields']):
            raise ValueError('Wrong marked fields in the split archive')
        archived = maps[field]
        if (archived.dtype != score.dtype or archived.shape != score.shape
                or archived.tobytes() != score.tobytes()):
            raise ValueError('Evaluated logits differ from the isolated return')
    return score, digest_bytes(mask.tobytes())


def observation(config, storage, search, fold, field, products):
    """Evaluate one marked field after all four original inner split products have sealed."""
    split = roles.Split(search, fold)
    if field not in MARKED or field not in split.targets:
        raise ValueError('Expected a marked validation field of this private split')
    _compact(split, products)
    scores, masks, thresholds = {}, {}, {}
    for method in BASES:
        product = products[method]
        scores[method], masks[method] = _load(config, storage, product, field)
        thresholds[method] = product['record']['threshold']
    displaced = roles.load(storage, products['W+E']['predictions'][field]['displaced'])
    image, truth, pitch = study_field(field, Path(config['data_root']))
    measured = study_evidence.observe(search, fold, field, image=image, truth=truth, pitch=pitch,
                                      scores=scores, thresholds=thresholds, displaced=displaced)
    if (measured['masks'] != masks
            or any(measured['counts'][m] != products[m]['record']['fields'][field] for m in BASES)):
        raise ValueError('Different masks or whole-field counts across evaluators')
    reviews = {m: study_review.observe(search, fold, field, m, image=image, truth=lambda: truth,
                                        pitch=pitch, score=scores[m], threshold=thresholds[m],
                                        metrics=measured['methods'][m]) for m in BASES}
    return roles.seal(dict(search=search, fold=fold, field=field, evidence=measured, reviews=reviews,
                           products={m: products[m]['receipt'] for m in BASES}))


def _join(split, field, row, products):
    roles.verify(row)
    if ((row['search'], row['fold'], row['field']) != (split.search, split.fold, field)
            or set(row['reviews']) != set(BASES)
            or row['products'] != {m: products[m]['receipt'] for m in BASES}):
        raise ValueError('Foreign assessment or different split products')
    measured = row['evidence']
    roles.verify(measured)
    observations = study_review._observations(row['reviews'])
    for method, review in row['reviews'].items():
        source = review['source']
        if (source['recover_tangents'] or source['placement'] != measured['score_hashes'][method]
                or source['score'] != measured['score_hashes'][method]
                or source['mask'] != measured['masks'][method]
                or source['threshold'] != measured['thresholds'][method]
                or source['image'] != measured['image'] or source['truth'] != measured['drawing']
                or source['pitch'] != measured['pitch']):
            raise ValueError('The original review and field measurement differ')
    return observations


def diagnose(search, rows, products):
    """Reduce one complete private benchmark, retaining the full review arms for T and V."""
    folds = encoder_triggers._scope(search)
    encoder_triggers._complete(folds, rows)
    if set(products) != set(folds):
        raise ValueError('Incomplete or foreign benchmark product folds')
    native, evidence, reviews, observations = {}, {}, {}, {}
    for fold, fields in folds.items():
        split = roles.Split(search, fold)
        native.update(_compact(split, products[fold]))
        evidence[fold], reviews[fold], observations[fold] = {}, {}, {}
        for field in fields:
            row = rows[fold][field]
            observations[fold][field] = _join(split, field, row, products[fold])
            evidence[fold][field] = row['evidence']
            reviews[fold][field] = row['reviews']
    diagnostics = study_evidence.diagnose(search, observations=evidence, native=native, reviews=observations)
    return roles.seal(dict(search=search, diagnostics=diagnostics, reviews=reviews, native=native))
