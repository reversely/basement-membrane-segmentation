"""Read the paired T28-excluded references and replay the original frozen operators."""
from contextlib import closing
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sqlite3

import numpy as np
from threadpoolctl import threadpool_limits

from . import (depth_features, depth_trial, encoder, fusion_features, fusion_trial, methods,
               model_state, secondary_fusion, trial_measure)
from .data import GROUPS, MANIFEST, MARKED, study_field
from .trial_control import PRIVATE, PUBLIC, digest, read, sha256, slug


_CYCLE = PUBLIC.parent/'cycles'/'model-investigations'
_REVIEW = 'encoder-depth-repeat'
ARMS = ('middle', 'adjacent')


def _seal(**record):
    return dict(record, receipt_digest=digest(record))


def _raw(values):
    return hashlib.sha256(memoryview(np.ascontiguousarray(values))).hexdigest()


def _score(values):
    if (values.dtype != np.float32 or values.shape != tuple(MANIFEST['shape_yx'])
            or not np.isfinite(values).all() or np.ptp(values) == 0):
        raise ValueError('Expected a finite nonconstant native float32 score plane')
    return values


def _load(path, expected):
    if path.is_symlink() or sha256(path) != expected:
        raise ValueError('Modified frozen score or gate')
    return np.load(path, mmap_mode='r', allow_pickle=False)


class _Ledger:
    """Check the sealed trial without instantiating a writer, acquiring a lease or creating folders."""
    def __init__(self, reg):
        d = reg['design']
        self.name, self.search, self.offset = slug(d['proposal']), d['search'], d['seed_offset']
        self.registration = digest(reg)
        self.root = PRIVATE/self.name
        path = self.root/'ledger.sqlite'
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
            db.row_factory = sqlite3.Row
            study, = db.execute('SELECT * FROM study')
            if (study['id'] != self.name or study['state'] != 'complete'
                    or study['manifest_hash'] != self.registration or json.loads(study['manifest']) != reg):
                raise ValueError('Wrong source ledger or incomplete release')
            self.rows = {}
            for row in db.execute('SELECT * FROM jobs'):
                phase, group, method = row['phase'], row['fold'], row['method']
                key = '/'.join((phase, self.search, group, method, str(self.offset)))
                if (row['key'] != key or row['state'] != 'committed' or row['search'] != self.search
                        or row['seed_offset'] != self.offset or group not in reg['inputs']
                        or not 1 <= row['attempt'] <= d['limits']['max_attempts']):
                    raise ValueError('Mismatched source job, scope or draw')
                self.rows[phase,group,method] = row

    def entry(self, phase, group, method):
        row = self.rows[phase,group,method]
        folder = self.root/'work'/row['key']/str(row['attempt'])
        path = folder/'receipt.json'
        receipt = read(path)
        if (path.is_symlink() or receipt != json.loads(row['receipt'])
                or sha256(path) != row['artifact_hash'] or receipt['registration'] != self.registration
                or receipt['key'] != row['key'] or receipt['attempt'] != row['attempt']):
            raise ValueError('Unbound source artifact receipt')
        proof = dict(trial=self.name, registration=self.registration, key=row['key'],
                     receipt_sha256=row['artifact_hash'], receipt_digest=digest(receipt))
        return folder/'artifacts', receipt['result'], receipt['products'], proof


def _pair():
    """Bind both fusion draws, their source draws and the later signed per-product identities."""
    prior = _CYCLE/'refinements'/_REVIEW
    controls = _CYCLE/'fusion-controls'/_REVIEW
    assignment = read(prior/'assignment.json')
    jobs, checks = read(prior/'jobs.json'), read(controls/'jobs.json')
    question = assignment['question']
    if (jobs['assignment'] != digest(assignment) or checks['assignment'] != digest(read(controls/'review.json'))
            or question['parent'] != _REVIEW or question['search'] != 'T28'
            or any(len(row['order']) != 2 or set(row['order']) != set(row['jobs']) for row in (jobs, checks))):
        raise ValueError('Expected the complete paired T28-excluded fusion assignment')
    verified = {}
    for name, check, draw in zip(jobs['order'], checks['order'], question['draws'], strict=True):
        reg = read(PUBLIC/slug(name)/'registration.json')
        d = reg['design']
        # Check scope before opening a development configuration or any private artifacts.
        if (digest(reg) != jobs['jobs'][name] or d['study'] != 'inner01' or d['cycle'] != _CYCLE.name
                or d['reviewed'] != _REVIEW or d['source_trial'] != draw['trial']
                or d['search'] != question['search'] or d['seed_offset'] != draw['draw']
                or reg['parent'] != draw['registration'] or reg['outcome'] != draw['outcome']):
            raise ValueError('Different development release or training draw')
        src = secondary_fusion.inspect(name)
        control = read(PUBLIC/slug(check)/'registration.json')
        results = read(PUBLIC/check/'results.json')
        if (src.fusion != reg or src.jobs != jobs or src.depth['design']['seed_offset'] != draw['draw']
                or src.depth['design']['study'] != d['study'] or src.depth['design']['search'] != d['search']
                or control['design']['assignment'] != checks['assignment']
                or digest(control) != checks['jobs'][check]
                or secondary_fusion.registration(check, control['design'], src) != control
                or results['registration'] != digest(control) or digest(results['results']) != results['result_digest']):
            raise ValueError('Unbound secondary record of the released references')
        verified[name] = src, control, results
    first, second = [src for src, _, _ in verified.values()]
    if (first.config != second.config or 'repeat_of' in first.depth['design']
            or second.depth['design']['repeat_of'] != first.depth['design']['proposal']
            or second.depth['parent_registration'] != digest(first.depth)
            or first.fusion['design']['seed_offset'] == second.fusion['design']['seed_offset']
            or any(v['receipt']['coordinate_digest'] == second.depth['inputs'][g]['receipt']['coordinate_digest']
                   for g,v in first.depth['inputs'].items())):
        raise ValueError('The two draws must use the same encoder and distinct training coordinates')
    config = first.config
    identity = config['encoder_identity']
    if encoder.identity(Path(config['encoder_checkpoint']), identity['checkpoint_sha256']) != identity:
        raise ValueError('Changed frozen encoder, runtime or checkpoint')
    return verified


def _features(config, base, search, fields):
    """Verify the original shared feature extraction once, independently of either sampled head."""
    features = {}
    for f in fields:
        g = MARKED[f]['group']
        path, row, products, proof = base.entry('feature', g, f)
        image, pitch = trial_measure.clean(config, f)
        if (sha256(path/'feature.json') != products['feature.json'] or read(path/'feature.json') != row
                or row['inputs'] != depth_features.identity(config, image, search, f)
                or row['tiles'] != len(encoder.tile_origins(image.shape))):
            raise ValueError('Unbound extraction or clean image')
        _, final = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
        if row['final_cache'] != final['sha256'] or set(row['hashes']) != set(depth_features.BLOCKS):
            raise ValueError('Different token extraction or final-block cache')
        for block in depth_features.BLOCKS:
            _, token_hash = depth_features.open_tokens(config, image, search, f, block, path)
            if token_hash != products[block+'.npy']:
                raise ValueError('Token content differs from its sealed product')
        features[f] = path, dict(proof, image=MARKED[f]['image']['sha256_uint8_c_order'], pitch_nm=pitch,
                                 extraction=row['inputs'], hashes=dict(row['hashes'], final=final['sha256']))
    return features


class Draw:
    """Read-only projection API. Construction is through open_pair() or inspect(name)."""
    def __init__(self, src, control, results, features):
        self._src = src
        self._features = features
        self._trained = {}
        self._states = {}
        self._predictions = {}
        self._gates = {}
        self._fusion, self._depth = _Ledger(src.fusion), _Ledger(src.depth)
        self.name, self.search, self.offset = self._fusion.name, self._fusion.search, self._fusion.offset
        self._training, self._folds = {}, {}
        self._fits = {}
        controls = _Ledger(control)
        for g in sorted(set(GROUPS)-{self.search}):
            training, held = depth_trial.split(self.search, g, 'middle')
            self._training[g], self._folds[g] = training, held
            self._fits[g] = self._verify_fit(g, results['results']['fits'][g])
        fields = {}
        for g, names in self._folds.items():
            for f in names:
                fields[f] = self._verify_field(g, f, results['results']['fields'][f], controls)
        self._record = _seal(trial=self.name, registration=self._fusion.registration,
                            outcome=src.release['result_digest'], search=self.search, seed_offset=self.offset,
                            depth=dict(trial=self._depth.name, registration=self._depth.registration,
                                       outcome=src.single['result_digest']),
                            controls=dict(trial=controls.name, registration=controls.registration,
                                          outcome=results['result_digest']),
                            sources=control['sources'], runtime=digest(src.config['runtime']),
                            encoder=src.fusion['encoder'], folds=self._folds, training=self._training,
                            fields=fields, fits=self._fits)

    @property
    def config(self):
        return deepcopy(self._src.config)

    @property
    def record(self):
        return deepcopy(self._record)

    @property
    def folds(self):
        return deepcopy(self._folds)

    @property
    def training(self):
        return deepcopy(self._training)

    def _model(self, g, arm):
        path, state, iterations = self._states[g,arm]
        if path.is_symlink() or sha256(path) != state:
            raise ValueError('Changed frozen state')
        model = model_state.load_fitted(path, 'study')
        if model.method != depth_trial.PARENT or model.head.n_iter_[0] != iterations:
            raise ValueError('Changed W+E projection or iteration count')
        return model

    def _verify_fit(self, g, control):
        training, held = self._training[g], self._folds[g]
        parent = self._src.depth['inputs'][g]['receipt']
        published = self._src.release['results']['fits'][g]
        coords = parent['coordinate_digest']
        _, ranks, _, ranks_proof = self._fusion.entry('percentiles', g, 'training')
        if (parent['method'] != depth_trial.PARENT or parent['fold'] != g or parent['seed_offset'] != self.offset
                or parent['runtime_digest'] != digest(self._src.config['runtime'])
                or parent['train_fields'] != training or parent['validation_fields'] != held
                or sorted(parent['fields']) != held or ranks != published['percentiles']
                or ranks['coordinates'] != coords or ranks['training'] != training
                or parent['feature_cache_hashes'] != {f:r['hashes']['final'] for f,(_,r) in self._features.items()}):
            raise ValueError('Different training partition, draw or final-block features')
        fits = {}
        for arm in ARMS:
            middle = arm == 'middle'
            ledger = self._depth if middle else self._fusion
            path, fit, products, proof = ledger.entry('fit', g, arm)
            _, cal, _, calibration = self._fusion.entry('anchor' if middle else 'calibrate', g, arm)
            state = fit['fitted_state_hash']
            if (state != products['state.npz'] or fit['coordinate_digest'] != coords
                    or cal != published['arms'][arm] or cal != control['arms'][arm]
                    or cal['fitted_state_hash'] != state or cal['training'] != training
                    or cal['coordinate_digest'] != coords or cal['target'] != published['arms']['middle']['target']):
                raise ValueError('Changed frozen state or calibration record')
            if middle:
                expected = {f:self._features[f][1]['hashes'][arm] for f in training}
                if (fit != self._src.single['results']['fits'][g][arm] or read(path/'head.json') != fit
                        or sha256(path/'head.json') != products['head.json'] or fit['search'] != self.search
                        or fit['fold'] != g or fit['variant'] != arm or fit['method'] != parent['method']
                        or fit['seed_offset'] != self.offset or fit['train_fields'] != training
                        or fit['validation_fields'] != held or fit['feature_cache_hashes'] != expected
                        or cal['original']['threshold'] != fit['threshold'] or cal['original']['recall'] != cal['target']):
                    raise ValueError('Unmatched middle-block head, inputs or native cutoff')
            elif fit['training'] != training or fit['held'] != held:
                raise ValueError('Different adjacent-block training support')
            self._states[g,arm] = path/'state.npz', state, fit['iterations']
            self._model(g, arm)
            fits[arm] = dict(cal, fit_receipt=proof, calibration_receipt=calibration, ranks_receipt=ranks_proof)
        return fits

    def _verify_field(self, g, f, control, controls):
        path, prediction, _, _ = self._fusion.entry('predict', g, f)
        _, contrast, _, contrast_proof = self._fusion.entry('contrast', g, f)
        gate_path, gate, gate_products, gate_proof = self._fusion.entry('gate', g, f)
        _, confirmation, _, confirmation_proof = controls.entry('predict', g, f)
        original = self._src.release['results']['fields'][f]
        applied = control['applied']
        feature = self._features[f][1]
        if (MARKED[f]['group'] != g or contrast['hashes'] != feature['hashes']
                or prediction != original['applied'] or prediction['thresholds'] != original['thresholds']
                or gate != self._src.release['results']['fits'][g]['gates'][f]
                or confirmation != {k:v for k,v in applied.items() if k != 'sources'}):
            raise ValueError('Different field, token cache, gate or applied cutoffs')
        self._gates[g,f] = gate_path/'adjacent.npy', gate_products['adjacent.npy']
        values = _load(*self._gates[g,f])
        stats = dict(mean=float(values.mean()), std=float(values.std()),
                     equal_half=float(np.count_nonzero(values == .5)/values.size))
        if (values.shape != tuple(MANIFEST['shape_yx']) or values.dtype != np.float64
                or not np.isfinite(values).all() or values.min() < 0 or values.max() > 1
                or np.ptp(values) == 0 or stats != gate['adjacent']):
            raise ValueError('Different frozen adjacent gate')
        sources = {}
        for arm in ARMS:
            cal = self._fits[g][arm]
            state = cal['fitted_state_hash']
            record = secondary_fusion.prediction_source(self._src.fusion, g, f, arm, (path, prediction), state)
            if (record != applied['sources'][arm] or state != applied['fitted_state_hashes'][arm]
                    or cal['original']['threshold'] != prediction['thresholds'][arm]
                    or cal['matched']['threshold'] != prediction['matched'][arm]
                    or applied['thresholds'][arm] != prediction['thresholds'][arm]
                    or applied['matched'][arm] != prediction['matched'][arm]):
                raise ValueError('Changed published map or fold calibration')
            self._predictions[g,f,arm] = path/record['product'], record['sha256']
            self.reference(g, f, arm)
            sources[arm] = record
        depth_path, depth, _, _ = self._depth.entry('predict', g, 'middle-'+f)
        single = secondary_fusion.prediction_source(self._src.depth, g, f, 'middle', (depth_path, depth),
                                                    sources['middle']['fitted_state_hash'])
        key = 'feature_cache_hash' if 'repeat_of' in self._src.depth['design'] else 'feature_hash'
        if (depth[key] != feature['hashes']['middle'] or single['sha256'] != sources['middle']['sha256']
                or prediction['thresholds']['middle'] != self._src.single['results']['fields'][f]['thresholds']['middle']):
            raise ValueError('Fusion and single-block references disagree')
        return dict(fold=g, sources=sources, single=single, feature=feature, contrast=contrast_proof,
                    gate=dict(gate_proof, sha256=gate_products['adjacent.npy']), confirmation=confirmation_proof)

    def reference(self, g, f, arm):
        """Return a read-only memory map from the exact committed prediction job."""
        if (g,f,arm) not in self._predictions:
            raise ValueError('Expected a registered validation field and reference arm')
        return _score(_load(*self._predictions[g,f,arm]))

    def _project(self, g, f, arm):
        config = self._src.config
        image, pitch = trial_measure.clean(config, f)
        folder, feature = self._features[f]
        tokens = {}
        for block in ('middle',) if arm == 'middle' else fusion_trial.layers(arm):
            tokens[block], identity = depth_features.open_tokens(config, image, self.search, f, block, folder)
            if identity != feature['hashes'][block]:
                raise ValueError('Changed frozen inference tokens')
        model = self._model(g, arm)
        with threadpool_limits(limits=2, user_api='blas'):
            if arm == 'middle':
                return _score(encoder.predict_from_tokens(tokens['middle'], image, pitch, model))
            weights = _load(*self._gates[g,f])
            return _score(fusion_trial.fused_scores(model, image, pitch, tokens, weights,
                                                   fusion_trial.layers(arm)[1]))

    def replay(self, g, f):
        """Compare every float32 bit on both held maps without opening a held drawing."""
        if f not in self._folds.get(g, ()):
            raise ValueError('Validation replay requires the original held group')
        hashes = {}
        for arm in ARMS:
            released, actual = self.reference(g, f, arm), self._project(g, f, arm)
            if not np.array_equal(actual.view(np.uint8), released.view(np.uint8)):
                raise ValueError('Frozen validation projection differs from '+arm+' on '+f)
            hashes[arm] = _raw(actual)
        return _seal(trial=self.name, fold=g, field=f, source=self._record['receipt_digest'],
                     sources=deepcopy(self._record['fields'][f]['sources']), score_hashes=hashes)

    def predict(self, g, f):
        """Project the fixed middle head only on its own training fields. Never fit or recalibrate."""
        if f not in self._training.get(g, ()):
            raise ValueError('The field must belong to this middle head’s training partition')
        score = self._project(g, f, 'middle')
        self._trained[g,f] = _raw(score)
        score.setflags(write=False)
        return score

    def calibration(self, g, scores):
        """Replay the original training-only coordinate draw and complete tied threshold sweep."""
        if g not in self._training or set(scores) != set(self._training[g]):
            raise ValueError('Calibration requires all and only the original training fields')
        ordered, masks, coordinates, hashes = {}, {}, {}, {}
        for f in self._training[g]:
            if (g,f) not in self._trained:
                self.predict(g, f)
            values = _score(scores[f])
            hashes[f] = _raw(values)
            if hashes[f] != self._trained[g,f]:
                raise ValueError('Supplied scores differ from the frozen training projection')
            ordered[f] = values
            _, mask, _ = study_field(f, Path(self._src.config['data_root']))
            masks[f] = mask
            coordinates[f] = methods.sample_indices(mask, 'study', int(f[1:])+self.offset).tolist()
        cal = self._fits[g]['middle']
        if digest(coordinates) != cal['coordinate_digest']:
            raise ValueError('Original training sample coordinates did not reproduce')
        sweep = fusion_features.sweep(ordered, masks)
        if any(cal[k] != value for k,value in sweep.items()):
            raise ValueError('Original tied calibration sweep did not reproduce')
        return _seal(trial=self.name, fold=g, source=self._record['receipt_digest'],
                     threshold=sweep['original']['threshold'], fitted_state_hash=cal['fitted_state_hash'],
                     coordinate_digest=cal['coordinate_digest'], score_hashes=hashes, **sweep)


def _open(name=None):
    pair = _pair()
    if name is not None and name not in pair:
        raise ValueError('Only the two released fusion draws are in scope')
    first, _, _ = next(iter(pair.values()))
    search = first.fusion['design']['search']
    fields = sorted(f for f, row in MARKED.items() if row['group'] != search)
    features = _features(first.config, _Ledger(first.depth), search, fields)
    return {k:Draw(*args, features) for k,args in pair.items() if name is None or k == name}


def open_pair():
    """Return the two verified draws in their original registration order."""
    return _open()


def inspect(name):
    """Verify both public releases before exposing one draw and its exact input products."""
    return _open(slug(name))[name]
