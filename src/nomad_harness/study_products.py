"""Independent verification and scoring after every field in a split has returned."""
from pathlib import Path
import tempfile
import time

import numpy as np

from . import evidence, geometry, metrics, repeats, role_numeric, study_roles as roles
from .data import MANIFEST, MARKED, study_field
from .encoder import sha256
from .ledger import digest_bytes
from .methods import sample_indices
from .research import digest
from .study_recipe import Procedure


def archive(storage, parts):
    """Publish an immutable numeric archive compatible with the image reader."""
    with tempfile.TemporaryDirectory(dir=storage, prefix='seal-') as directory:
        path = Path(directory)/'maps.npz'
        np.savez_compressed(path, **parts)
        return role_numeric.publish(Path(storage)/'objects', path)


def verify_archive(storage, key):
    if type(key) is not str or len(key) != 64 or set(key) - set('0123456789abcdef'):
        raise ValueError('Invalid stored product identity')
    path = Path(storage)/'objects'/(key+'.npz')
    if path.is_symlink() or not path.is_file() or sha256(path) != key:
        raise ValueError('Missing or corrupt stored split archive')
    return path


def timing(split, predictions):
    return dict(protocol='Loaded clean plane and checked token grids to native logits, monotonic seconds',
                seconds=[predictions[f]['prediction_seconds'] for f in split.targets if f in MARKED])


def validate_fit(config, storage, fitted):
    roles.verify(fitted)
    split = roles.Split(**fitted['split'])
    procedure = Procedure(**fitted['procedure'])
    if (list(split.training) != fitted['train_fields'] or set(fitted['sources']) != set(split.training)
            or set(fitted['training_scores']) != set(split.training)
            or set(fitted['state']) != set(procedure.schema())
            or digest(fitted['state']) != fitted['fitted_state_hash']
            or not np.isfinite(fitted['threshold'])):
        raise ValueError('Incomplete training manifest')
    coordinates = {}
    for field in split.training:
        image, mask, pitch = study_field(field, Path(config['data_root']))
        source = fitted['sources'][field]
        if (digest_bytes(image.tobytes()) != source['image'] or pitch != source['pitch_nm']
                or digest_bytes(mask.tobytes()) != source['drawing']):
            raise ValueError('Changed training data')
        coordinates[field] = sample_indices(mask, 'study', int(field[1:])+split.offset).tolist()
        roles.object_path(storage, fitted['training_scores'][field])
    if digest(coordinates) != fitted['coordinate_digest']:
        raise ValueError('Wrong training draw')
    state = {k:roles.load(storage, fitted['state'][k], *schema) for k,schema in procedure.schema().items()}
    return coordinates, state


def verified_prediction(config, storage, fitted, field, result):
    roles.verify(result)
    spec = MANIFEST['fields'][field]['image']
    if (result['fit'] != fitted['receipt'] or result['probe'] != 'original'
            or result['field'] != field or result['source']['image'] != spec['sha256_uint8_c_order']
            or result['source']['pitch_nm'] != spec['axis_i_step_nm']):
        raise ValueError('Mismatched inference result')
    procedure = Procedure(**fitted['procedure'])
    source = result['source']
    if procedure.encoded and source.get('encoder') != digest(config['encoder_identity']):
        raise ValueError('Changed feature recipe')
    if [(g['offset'], g['stride']) for g in source['grids']] != list(procedure.grids):
        raise ValueError('Mismatched score grid')
    score = roles.load(storage, result['score'])
    mask = roles.load(storage, result['mask'], kind=np.bool_)
    if not np.array_equal(mask, score >= fitted['threshold']):
        raise ValueError('Mask differs from the stored cutoff')
    return score, mask


def repeat_result(root, pair, first, second):
    original, truth, pitch = study_field(pair['source'], root)
    target, drawing, step = study_field(pair['target'], root)
    if drawing is not None or not np.isclose(step, pitch):
        raise ValueError('Invalid repeat view')
    offset = np.array([pair['add_row_px'], pair['add_col_px']])
    ref = evidence.reference(original, truth, pitch)
    triples = np.array(list(geometry.routes(ref['paths'], pitch, shape=original.shape)))
    routes = repeats.joint_routes(first, second, triples, offset)
    if routes['eligible'] != pair['eligible_route_count']:
        raise ValueError('Changed repeat geometry')
    return dict(translation=pair, routes=routes,
                profiles=repeats.joint_profiles(first, second, repeats.common_sites(ref, target, offset)))


def evaluate(config, storage, method, fitted, predictions):
    """Keep compact score rows and the complete numeric lineage as distinct products."""
    start, cpu = time.monotonic(), time.process_time()
    split = roles.Split(**fitted['split'])
    procedure = Procedure(**fitted['procedure'])
    if set(predictions) != set(split.targets):
        raise ValueError('Expected predictions for every drawing and repeat in this split')
    coords, state = validate_fit(config, storage, fitted)
    scores, masks = {}, {}
    for f in split.targets:
        scores[f], masks[f] = verified_prediction(config, storage, fitted, f, predictions[f])
    root = Path(config['data_root'])
    targets = [f for f in split.targets if f in MARKED]
    results = {}
    for field in targets:
        _, truth, _ = study_field(field, root)
        results[field] = metrics.binary_metrics(masks[field], truth)
    repeat = {}
    for pair in MANIFEST['repeat_translations']:
        f, second = pair['source'], pair['target']
        if f in targets:
            repeat[second] = repeat_result(root, pair, scores[f], scores[second])
    if set(repeat) != set(split.targets)-set(targets):
        raise ValueError('Incomplete repeat coverage')
    caches = {}
    if procedure.encoded:
        for f in (*split.training, *targets):
            source = fitted['sources'][f] if f in split.training else predictions[f]['source']
            if source['encoder'] != digest(config['encoder_identity']):
                raise ValueError('Training and inference representations differ')
            tokens = [g['tokens'] for g in source['grids']]
            caches[f] = tokens[0] if len(tokens) == 1 else digest(tokens)
    model = archive(storage, dict(method=np.array(procedure.method), **state))
    artifact = archive(storage, {f:scores[f] for f in targets})
    stages = [fitted, *predictions.values()]
    usage = dict(seconds=time.monotonic()-start, cpu_seconds=time.process_time()-cpu)
    signature = dict(method=method, procedure=procedure.record(), build=fitted['build'])
    record = dict(method=method, search=split.search, fold=split.fold, seed_offset=split.offset,
                  training_coordinates=coords, coordinate_digest=digest(coords),
                  training_seeds={f:int(f[1:])+split.offset for f in split.training},
                  train_fields=list(split.training), validation_fields=targets, calibration_fields=list(split.training),
                  threshold=fitted['threshold'], iterations=fitted['iterations'], fitted_state_hash=model,
                  runtime_digest=digest(config['runtime']), source_digest=digest(signature),
                  measurement_version=config['measurement_version'], encoder_identity=config['encoder_identity']
                  if procedure.encoded else None, feature_cache_hashes=caches, fields=results, repeats=repeat,
                  timing=timing(split, predictions), fit=fitted['receipt'],
                  predictions={f:r['receipt'] for f,r in predictions.items()},
                  wall_seconds=usage['seconds']+sum(r['seconds'] for r in stages),
                  cpu_seconds=usage['cpu_seconds']+sum(r['cpu_seconds'] for r in stages))
    return roles.seal(dict(artifact_hash=artifact, record=record, fitted=fitted,
                           predictions=predictions, **usage))


def compact(product):
    roles.verify(product)
    record = product['record']
    return dict({k:v for k,v in record.items() if k != 'training_coordinates'}, receipt_digest=digest(record))


def verify_product(storage, product):
    roles.verify(product)
    predictions = product['predictions']
    roles.verify(product['fitted'])
    if product['fitted']['receipt'] != product['record']['fit']:
        raise ValueError('The measured fit receipt changed')
    for result in predictions.values():
        roles.verify(result)
    if {f:row['receipt'] for f,row in predictions.items()} != product['record']['predictions']:
        raise ValueError('A prediction differs from the measured field receipt')
    verify_archive(storage, product['artifact_hash'])
    verify_archive(storage, product['record']['fitted_state_hash'])
