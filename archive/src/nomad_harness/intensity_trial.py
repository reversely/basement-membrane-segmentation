"""Matched W+E training with the intensity mapping confined to the frozen encoder input."""
import json
from pathlib import Path

import numpy as np

from . import encoder, intensity_reference, methods
from .data import GROUPS, MANIFEST, MARKED, ROOT, _read_array, study_field
from .ledger import canonical, digest_bytes
from .metrics import calibrate
from .model_state import load_fitted, save_fitted
from .provenance import verify_runtime
from .smoothing import write_record


PARENT = 'W+E'


def split(search, fold, variant):
    if search not in GROUPS or fold not in GROUPS or search == fold:
        raise ValueError('Expected distinct sealed and development validation groups')
    if variant not in intensity_reference.VARIANTS:
        raise ValueError('Unregistered encoder input mapping')
    train = [f for f, entry in MARKED.items() if entry['group'] not in (search, fold)]
    validation = [f for f, entry in MARKED.items() if entry['group'] == fold]
    return train, validation


def _inputs(config):
    if (config.get('scope') != 'development' or config.get('profile') != 'study'
            or PARENT not in config.get('methods', [])):
        raise ValueError('A W+E development run is required')
    verify_runtime(config['runtime'])
    spec = config['encoder_identity']
    pin = json.loads((ROOT/'config'/'encoder.json').read_text(encoding='utf-8'))
    if (spec['checkpoint_sha256'] != pin['sha256'] or spec['recipe'] != encoder.RECIPE
            or spec['adapter_sha256'] != encoder.sha256(encoder.__file__)):
        raise ValueError('Frozen encoder configuration changed')
    return Path(config['data_root']), spec


def _clean(root, field):
    return _read_array(root, MARKED[field]['image'], tuple(MANIFEST['shape_yx']))


def _project(image, field, reference, variant):
    mapped, diagnostics = intensity_reference.transform(image, reference, variant)
    return mapped, dict(search=reference['search'], fold=reference['fold'], variant=variant,
                        field=field, method=PARENT, reference_digest=reference['digest'],
                        clean_hash=MARKED[field]['image']['sha256_uint8_c_order'],
                        encoder_input_hash=digest_bytes(mapped.tobytes()), diagnostics=diagnostics)


def features(config, search, fold, variant, field, directory, progress):
    """Fit the reference on clean training images and encode one clean field. No drawings."""
    training, validation = split(search, fold, variant)
    if field not in training + validation:
        raise ValueError('The requested field is sealed or outside the trial')
    root, spec = _inputs(config)
    progress('Building the intensity reference from training fields')
    images = {f: _clean(root, f) for f in training}
    reference = intensity_reference.build_reference(images, search=search, fold=fold)
    image = images[field] if field in images else _clean(root, field)
    mapped, record = _project(image, field, reference, variant)
    del images
    directory.mkdir(parents=True, exist_ok=True)
    weights = Path(config['encoder_checkpoint'])
    if encoder.identity(weights, spec['checkpoint_sha256']) != spec:
        raise ValueError('Different frozen encoder identity')
    model = encoder.load_encoder(weights, spec['checkpoint_sha256'])

    def report(i, total, elapsed):
        if i == total or i % 10 == 0:
            progress(f'Encoding {field} with {variant} mapping, tile {i} of {total}')

    data = encoder.extract_cache(directory/'tokens', mapped, spec, model, progress=report)
    result = dict(record, feature_hash=data['sha256'], tiles=data['tiles'])
    write_record(directory/'feature.json', dict(reference=reference, result=result))
    return result


def _read_features(directory, image, field, variant, spec, reference):
    """Bind cached tokens to the exact clean field, variant and fold-specific transfer curve."""
    saved = json.loads((directory/'feature.json').read_text(encoding='utf-8'))
    if saved['reference'] != reference:
        raise ValueError('Mismatched training intensity reference')
    mapped, expected = _project(image, field, reference, variant)
    tokens, data = encoder.open_cache(directory/'tokens', mapped, spec)
    if saved['result'] != dict(expected, feature_hash=data['sha256'], tiles=data['tiles']):
        raise ValueError('Mismatched encoder input or feature receipt')
    return tokens, data['sha256']


def coordinates(masks, offset):
    """Use exactly the same field-specific pixel draws as the native W+E comparator."""
    if type(offset) is not int or offset < 0:
        raise ValueError('Invalid training seed offset')
    ids = {f: methods.sample_indices(mask, 'study', int(f[1:]) + offset) for f, mask in masks.items()}
    digest = digest_bytes(canonical({f: x.tolist() for f, x in ids.items()}).encode())
    return ids, digest


def _score(tokens, original, pitch, head):
    result = encoder.predict_from_tokens(tokens, original, pitch, head)
    if (result.shape != original.shape or result.dtype != np.float32
            or not np.isfinite(result).all() or np.ptp(result) == 0):
        raise ValueError('Invalid W+E score map')
    return result


def fit(config, search, fold, variant, offset, feature_dirs, directory, progress):
    """Fit one matched head. Only the training fields and their corresponding drawings enter."""
    training, validation = split(search, fold, variant)
    if set(training) != set(feature_dirs):
        raise ValueError('Expected exactly one feature directory per training field')
    root, spec = _inputs(config)
    images, masks, pitch = {}, {}, {}
    for field in training:
        images[field], masks[field], pitch[field] = study_field(field, root)
    reference = intensity_reference.build_reference(images, search=search, fold=fold)
    ids, coordinate_digest = coordinates(masks, offset)
    tokens, hashes, samples = {}, {}, []
    for field in training:
        progress('Sampling matched coordinates on ' + field)
        image = images[field]
        tokens[field], hashes[field] = _read_features(feature_dirs[field], image, field, variant,
                                                     spec, reference)
        indices = ids[field]
        native = methods._native(image, pitch[field], 'W')
        learned = encoder.sample_features(tokens[field], image.shape, indices)
        rows = np.column_stack((native.reshape(-1, native.shape[-1])[indices], learned))
        samples.append((rows, masks[field].ravel()[indices].astype(int)))
        del native, learned, rows
    progress('Fitting the W+E logistic head')
    model = methods.fit(samples, PARENT)
    del samples
    iterations = int(model.head.n_iter_[0])
    if iterations >= model.head.max_iter:
        raise ValueError('The intensity trial head did not converge')
    directory.mkdir(parents=True, exist_ok=True)
    state = directory/'state.npz'
    save_fitted(state, model)
    model = load_fitted(state, 'study')
    maps = {}
    for field in training:
        progress('Calibrating on the clean training field ' + field)
        maps[field] = _score(tokens[field], images[field], pitch[field], model)
    threshold = calibrate(maps, masks, {f: MARKED[f]['group'] for f in training})
    if not np.isfinite(threshold):
        raise ValueError('No finite training threshold')
    result = dict(search=search, fold=fold, method=PARENT, variant=variant, seed_offset=offset,
                  train_fields=training, validation_fields=validation, coordinate_digest=coordinate_digest,
                  reference_digest=reference['digest'], feature_cache_hashes=hashes, threshold=threshold,
                  iterations=iterations, fitted_state_hash=encoder.sha256(state))
    write_record(directory/'head.json', result)
    return result


def predict(config, field, fitted_dir, feature_dir, directory):
    """Apply the fixed model and cutoff to one authorized clean validation field."""
    receipt = json.loads((fitted_dir/'head.json').read_text(encoding='utf-8'))
    search, fold, variant = (receipt[k] for k in ('search', 'fold', 'variant'))
    training, validation = split(search, fold, variant)
    if (field not in validation or receipt['method'] != PARENT or receipt['train_fields'] != training
            or receipt['validation_fields'] != validation or not np.isfinite(receipt['threshold'])):
        raise ValueError('Unexpected validation field or training partition')
    root, spec = _inputs(config)
    reference = json.loads((feature_dir/'feature.json').read_text(encoding='utf-8'))['reference']
    if (reference['digest'] != receipt['reference_digest'] or reference['search'] != search
            or reference['fold'] != fold):
        raise ValueError('Model and encoder reference belong to different splits')
    state = fitted_dir/'state.npz'
    if encoder.sha256(state) != receipt['fitted_state_hash']:
        raise ValueError('Fitted head has changed')
    model = load_fitted(state, 'study')
    if model.method != PARENT:
        raise ValueError('Expected a W+E model')
    image = _clean(root, field)
    tokens, feature_hash = _read_features(feature_dir, image, field, variant, spec, reference)
    score = _score(tokens, image, MARKED[field]['image']['axis_i_step_nm'], model)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory/'score.npy'
    np.save(path, score, allow_pickle=False)
    return dict(search=search, fold=fold, field=field, method=PARENT, variant=variant,
                threshold=receipt['threshold'], reference_digest=reference['digest'],
                fitted_state_hash=receipt['fitted_state_hash'], feature_hash=feature_hash,
                score_hash=encoder.sha256(path))
