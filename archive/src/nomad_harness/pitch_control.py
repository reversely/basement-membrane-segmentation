"""Phase 5 S. Keep the physical field of view, training sites and native scoring grid fixed."""
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.ndimage import map_coordinates

from . import comparisons, encoder, mechanisms, methods, metrics, model_state, sampling
from .data import GROUPS, MANIFEST, MARKED, study_field
from .fixed_board import counts
from .ledger import digest_bytes
from .trial_control import digest, write


TARGET_NM = 5.510
ARMS = ('native', 'fixed')


def split(search, fold):
    if search not in GROUPS or fold not in GROUPS or fold == search:
        raise ValueError('Development requires distinct sealed and validation groups')
    train = sorted(f for f, v in MARKED.items() if v['group'] not in (search, fold))
    valid = sorted(f for f, v in MARKED.items() if v['group'] == fold)
    return train, valid


def _pair(pair):
    if pair not in {a+' vs '+b for a,b in mechanisms.PAIRS}:
        raise ValueError('Unsupported S contrast')
    return pair.split(' vs ')


def eligibility(probe, pair, *, mechanism, native):
    """Reconstruct the signed grid-only losses from the complete private frozen comparison."""
    candidate, parent = _pair(pair)
    search = probe['search']
    folds = set(GROUPS)-{search}
    if (search not in GROUPS or search != mechanism['search'] or probe['source'] != digest(mechanism)
            or probe['implementation'] != encoder.sha256(sampling.__file__)
            or set(probe['fields']) != folds or set(mechanism['fields']) != folds
            or probe['questions'] != sampling.questions(mechanism)
            or probe['questions'].get(pair) != [candidate, parent]):
        raise ValueError('Missing or mismatched opposing-region evidence')
    coordinates = {}
    for fold in sorted(folds):
        train, valid = split(search, fold)
        rows = probe['fields'][fold]
        fine = {f for f in valid if round(MARKED[f]['image']['axis_i_step_nm'], 3) == 3.377}
        if set(rows) != fine or set(mechanism['fields'][fold]) != set(valid):
            raise ValueError('Incomplete or foreign sampling fields')
        for name in (candidate, parent):
            key = f'inner/{search}/{fold}/{name}/0'
            fit = native[key]
            if (fit['fold'] != fold or fit['method'] != name or fit['seed_offset'] != 0
                    or fit['train_fields'] != train or fit['validation_fields'] != valid
                    or set(fit['fields']) != set(valid)
                    or coordinates.setdefault(fold,fit['coordinate_digest']) != fit['coordinate_digest']
                    or fine and probe['heads'][key] != fit['fitted_state_hash']):
                raise ValueError('Unmatched native fit or training coordinates')
            for field in valid:
                actual = fit['fields'][field]
                counts(actual)
                original = mechanism['fields'][fold][field][name]
                if (actual['painted'] != MARKED[field]['drawing']['painted_pixels']
                        or any(original[k] != v for k,v in actual.items())):
                    raise ValueError('Native development scores changed')
            for field, record in rows.items():
                pitch = MARKED[field]['image']['axis_i_step_nm']
                width = MANIFEST['shape_yx'][0]
                size = round(width*pitch/TARGET_NM)
                if (record['original_pitch_nm'] != pitch or record['coarse_shape'] != [size,size]
                        or record['realized_pitch_nm'] != width*pitch/size
                        or record['identity'][name] != fit['fields'][field]
                        or 'E' in name and record['identity']['tokens'] != fit['feature_cache_hashes'][field]):
                    raise ValueError('Changed scale, identity control or encoder')
                for mode in ('identity','coarse','round_trip'):
                    stats = record[mode][name]
                    counts(stats)
                    if stats['painted'] != MARKED[field]['drawing']['painted_pixels']:
                        raise ValueError('Frozen probe changed the native drawing')
    result = sampling.effects(probe['fields'], candidate, parent)
    if digest(result) != digest(probe['effects'][pair]):
        raise ValueError('Changed sampling conclusion')
    return dict(search=search, pair=pair, evidence=digest(probe), source=digest(mechanism),
                coordinates=coordinates, target_nm=TARGET_NM, **result)


def resample(image, pitch, arm):
    """Conserve field extent. Area-average only when reducing the number of cells."""
    if (arm not in ARMS or image.ndim != 2 or image.dtype != np.uint8 or not np.isfinite(pitch)
            or pitch <= 0 or not image.size or image.shape[0] != image.shape[1]):
        raise ValueError('Expected a square clean uint8 image and calibrated pitch')
    n = image.shape[0]
    size = n if arm == 'native' else round(n*pitch/TARGET_NM)
    if size == n:
        return image, pitch
    if size < n:
        return sampling.area_image(image, pitch, TARGET_NM)
    # T05 is coarser than the working grid. Use the same nearest-border
    # centre interpolation as sampling.centers, in strips to bound peak memory.
    axis = (np.arange(size)+.5)*n/size-.5
    pixels = np.empty((size,size),dtype=image.dtype)
    for start in range(0,size,n):
        coords = np.meshgrid(axis[start:start+n],axis,indexing='ij')
        pixels[start:start+n] = map_coordinates(image,coords,order=1,mode='nearest')
    return pixels, n*pitch/size


def cache_location(config, arm):
    """The caller can stage resampled tokens separately from the native cache."""
    if arm not in ARMS:
        raise ValueError('Unknown pitch arm')
    if arm == 'fixed' and 'pitch_encoder_cache' in config:
        return Path(config['pitch_encoder_cache'])
    return Path(config['encoder_cache'])


def prepare_tokens(config, images, arm, progress):
    """Controller-owned, clean-only preprocessing, called before authorizing encoder fits."""
    ident = config['encoder_identity']
    weights = Path(config['encoder_checkpoint'])
    if encoder.identity(weights,ident['checkpoint_sha256']) != ident:
        raise ValueError('Changed encoder source, checkpoint or execution recipe')
    cache = cache_location(config,arm)
    model = None
    for image,pitch in images:
        pixels, step = resample(image,pitch,arm)
        key,_ = encoder.cache_spec(pixels,ident)
        if not (cache/(key+'.json')).exists():
            if model is None:
                model = encoder.load_encoder(weights,ident['checkpoint_sha256'])
            encoder.extract_cache(cache,pixels,ident,model,progress=progress)
        _,meta = encoder.open_cache(cache,pixels,ident)
        yield dict(key=key, input=digest_bytes(image.tobytes()), pitch_nm=pitch, working_pitch_nm=step,
                   working_shape=list(pixels.shape), tokens=meta['sha256'])


@dataclass(frozen=True)
class Grid:
    pixels: np.ndarray
    pitch: float
    shape: tuple
    method: str
    tokens: np.ndarray | None
    receipt: dict


def grid(image, pitch, method, arm, *, cache=None, identity=None):
    """Require tokens for exactly these working pixels, including their tile layout."""
    if method not in ('L','W','E','W+E'):
        raise ValueError('Unsupported S method')
    pixels, step = resample(image,pitch,arm)
    receipt = dict(arm=arm, image=digest_bytes(image.tobytes()), pitch_nm=pitch, native_shape=list(image.shape),
                   working=digest_bytes(pixels.tobytes()), working_pitch_nm=step, working_shape=list(pixels.shape),
                   transform=('identity' if pixels.shape == image.shape else
                              'area' if pixels.size < image.size else 'bilinear'))
    tokens = None
    if 'E' in method:
        if cache is None or identity is None or identity['recipe'] != encoder.RECIPE:
            raise ValueError('Missing matching frozen encoder cache or recipe')
        tokens,meta = encoder.open_cache(cache,pixels,identity)
        key,_ = encoder.cache_spec(pixels,identity)
        receipt.update(encoder=digest(identity), cache_key=key, tokens=meta['sha256'])
    return Grid(pixels,step,image.shape,method,tokens,receipt)


def sample_features(view, indices):
    """Bilinear interpolation of the working feature raster at native pixel centres."""
    pixels = view.pixels
    y,x = np.unravel_index(indices,view.shape)
    coords = [(axis+.5)*new/old-.5 for axis,new,old in zip((y,x),pixels.shape,view.shape)]
    features = []
    if view.method != 'E':
        native = methods._native(pixels,view.pitch,'L' if view.method == 'L' else 'W')
        features.append(np.column_stack([map_coordinates(channel,coords,order=1,mode='nearest')
                                         for channel in np.moveaxis(native,-1,0)]))
    if view.tokens is not None:
        # Interpolate *after* forming each neighbouring feature. At a core
        # boundary the neighbours can be projections of different tiles.
        if pixels.shape == view.shape:
            features.append(encoder.sample_features(view.tokens,pixels.shape,indices))
        else:
            ys,xs = [np.clip(a,0,n-1) for a,n in zip(coords,pixels.shape)]
            y0,x0 = ys.astype(int),xs.astype(int)
            y1,x1 = np.minimum(y0+1,pixels.shape[0]-1),np.minimum(x0+1,pixels.shape[1]-1)
            dy,dx = (ys-y0)[:,None],(xs-x0)[:,None]
            def line(rows):
                left = encoder.sample_features(view.tokens,pixels.shape,rows*pixels.shape[1]+x0)
                right = encoder.sample_features(view.tokens,pixels.shape,rows*pixels.shape[1]+x1)
                return left*(1-dx)+right*dx
            features.append((line(y0)*(1-dy)+line(y1)*dy).astype(np.float32))
    result = np.column_stack(features)
    if (result.shape != (len(indices),methods.features_dim(view.method,'study'))
            or result.dtype != np.float32 or not np.isfinite(result).all()):
        raise ValueError('Invalid physical feature rows')
    return result


def scores(view, fitted):
    if fitted.method != view.method:
        raise ValueError('Mismatched projection head')
    values = (encoder.predict_from_tokens(view.tokens,view.pixels,view.pitch,fitted) if view.tokens is not None
              else methods.predict(view.pixels,view.pitch,fitted,'study'))
    result = sampling.centers(values,view.shape)
    if result.dtype != np.float32 or not np.isfinite(result).all() or np.ptp(result) == 0:
        raise ValueError('Invalid native score map')
    return result


def predict(image, pitch, fitted, arm, *, cache=None, identity=None):
    """Inference accepts clean pixels and, for E, their authorized token cache only."""
    return scores(grid(image,pitch,fitted.method,arm,cache=cache,identity=identity), fitted)


def fit(training, method):
    """Fit the common logistic recipe on painted-first feature rows only."""
    if not training or method not in ('L','W','E','W+E'):
        raise ValueError('Expected Phase 4 training batches')
    for x,y in training:
        if (x.dtype != np.float32 or x.shape != (len(y),methods.features_dim(method,'study'))
                or not np.isfinite(x).all() or y.ndim != 1 or not len(y) or len(y)%2
                or not np.all(y[:len(y)//2] == 1) or not np.all(y[len(y)//2:] == 0)):
            raise ValueError('Expected balanced native drawing labels in painted-first order')
    fitted = methods.fit(training,method)
    if not 0 < fitted.head.n_iter_[0] < fitted.head.max_iter:
        raise ValueError('Unconverged fixed-pitch head')
    return fitted


def load(path, receipt):
    """Require the recorded method, operator revision, working pitch and exact fitted bytes."""
    arm = receipt['arm']
    if (arm not in ARMS or receipt['target_nm'] != (TARGET_NM if arm == 'fixed' else None)
            or receipt['implementation'] != encoder.sha256(__file__)
            or receipt['fitted_state_hash'] != encoder.sha256(path)):
        raise ValueError('Changed pitch or projection receipt')
    fitted = model_state.load_fitted(path,'study')
    if (fitted.method != receipt['method'] or int(fitted.head.n_iter_[0]) != receipt['iterations']
            or not np.isfinite(receipt['threshold'])):
        raise ValueError('Incompatible state or threshold')
    return fitted


def fit_fold(config, search, fold, offset, directory, progress, *, method, arm, expected_coordinate_digest):
    """One development fit. The scheduler owns eligibility and the complete paired reservation."""
    train, valid = split(search, fold)
    if (config.get('scope') != 'development' or config.get('profile') != 'study'
            or type(offset) is not int or offset not in (0,10000)):
        raise ValueError('Expected a private Phase 5 development draw')
    root, directory = Path(config['data_root']), Path(directory)
    inputs, coords, samples = {}, {}, []
    def drawing(field):
        image, mask, pitch = study_field(field,root)
        kwargs = (dict(cache=cache_location(config,arm),identity=config['encoder_identity'])
                  if 'E' in method else {})
        return grid(image,pitch,method,arm,**kwargs), mask
    for field in train:
        progress('Sampling '+field+' on the '+arm+' grid')
        view, mask = drawing(field)
        idx = methods.sample_indices(mask,'study',int(field[1:])+offset)
        rows = sample_features(view,idx)
        coords[field] = idx.tolist()
        inputs[field] = dict(view.receipt, rows=digest_bytes(rows.tobytes()),
                             drawing=MARKED[field]['drawing']['sha256_uint8_c_order'])
        samples.append((rows,mask.ravel()[idx].astype(int)))
    coordinate_digest = digest(coords)
    if coordinate_digest != expected_coordinate_digest:
        raise ValueError('Training coordinates differ from the matched parent')
    write(directory/'coordinates.json',coords)
    fitted = fit(samples,method)
    iterations = int(fitted.head.n_iter_[0])
    state = directory/'state.npz'
    model_state.save_fitted(state,fitted)
    restored = model_state.load_fitted(state,'study')
    maps, masks, errors = {}, {}, {}
    for field,(rows,_) in zip(train,samples,strict=True):
        progress('Calibrating '+field+' on its native drawing')
        view, masks[field] = drawing(field)
        if any(inputs[field][k] != v for k,v in view.receipt.items()):
            raise ValueError('Working input changed before calibration')
        maps[field] = scores(view,restored)
        direct = restored.head.decision_function(restored.scaler.transform(rows))
        sampled = maps[field].ravel()[coords[field]]
        errors[field] = float(np.max(np.abs(sampled-direct)))
        if not np.allclose(sampled,direct,atol=2e-5,rtol=2e-5):
            raise ValueError('Native logits and physically mapped features disagree')
    threshold = metrics.calibrate(maps,masks,{f:MARKED[f]['group'] for f in train})
    if not np.isfinite(threshold):
        raise ValueError('No finite native calibration cutoff')
    receipt = dict(method=method, arm=arm, search=search, fold=fold, seed_offset=offset,
                   train_fields=train, validation_fields=valid, coordinate_digest=coordinate_digest,
                   fitted_state_hash=encoder.sha256(state), iterations=iterations, threshold=threshold,
                   target_nm=TARGET_NM if arm == 'fixed' else None, inputs=inputs,
                   projection_max_error=errors, implementation=encoder.sha256(__file__))
    write(directory/'head.json',receipt)
    return receipt


def paired(search, pair, native, refits):
    """Read evaluated S and native jobs together only after all four folds are released."""
    candidate, parent = _pair(pair)
    folds = set(GROUPS)-{search}
    if search not in GROUPS or set(refits) != folds:
        raise ValueError('Incomplete or foreign development folds')
    results = {arm:{candidate:{},parent:{}} for arm in ARMS}
    sources = {}
    for fold in sorted(folds):
        train, valid = split(search,fold)
        coordinates = native[f'inner/{search}/{fold}/{parent}/0']['coordinate_digest']
        if set(refits[fold]) != {candidate, parent}:
            raise ValueError('Both fixed-pitch arms are required')
        for name in (candidate,parent):
            reference = native[f'inner/{search}/{fold}/{name}/0']
            changed = refits[fold][name]
            if (changed['search'] != search or changed['arm'] != 'fixed' or changed['target_nm'] != TARGET_NM
                    or set(changed['inputs']) != set(train) or changed['implementation'] != encoder.sha256(__file__)):
                raise ValueError('Foreign fixed-pitch model')
            for arm, fit in zip(ARMS,(reference,changed),strict=True):
                if (fit['fold'] != fold or fit['method'] != name or fit['seed_offset'] != 0
                        or fit['coordinate_digest'] != coordinates or fit['train_fields'] != train
                        or fit['validation_fields'] != valid or set(fit['fields']) != set(valid)
                        or not np.isfinite(fit['threshold'])):
                    raise ValueError('Incomplete or unmatched S results')
                sources[f'{fold}/{arm}/{name}'] = digest(fit)
                for field,row in fit['fields'].items():
                    if row['painted'] != MARKED[field]['drawing']['painted_pixels']:
                        raise ValueError('Evaluation changed a native drawing')
                    results[arm][name][field] = counts(row)
    contrasts = {arm:comparisons.compare(v[parent],v[candidate],folds) for arm,v in results.items()}
    effects = {name:comparisons.compare(results['native'][name],results['fixed'][name],folds)
               for name in (candidate,parent)}
    def interaction(region=None):
        a,b = (contrasts[arm] for arm in ARMS)
        if region is not None:
            a,b = a['regions'][region],b['regions'][region]
        return comparisons.effect(a['delta'],b['delta'])
    regions = {g:interaction(g) for g in sorted(folds)}
    return dict(search=search,pair=pair,sources=sources,contrasts=contrasts,effects=effects,
                interaction=interaction(),regions=regions,fields=results,
                without={g:mean(v['dice'] for h,v in regions.items() if h != g) for g in regions})
