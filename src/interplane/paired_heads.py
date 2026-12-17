"""Refit either released depth under a new, independently checked optimizer schedule.

The original training pixels, field exclusions, row weights, centerline term
and encoder inputs do not depend on the optimizer seed. The scoring controller
owns the schedule assignment, reservation, sandbox and calibration.
"""
from copy import copy
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

import numpy as np

from nomad_harness import (encoder, frontier_fitting, head_models, loss_fitting, loss_transport,
                           loss_validation, objective_fitting, replication_fit, role_numeric)
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source, write


@dataclass(frozen=True)
class Prepared:
    rows: dict
    scaler: dict
    template: dict
    proof: dict


@dataclass(frozen=True)
class Head:
    fold: str
    arm: str
    seed: int
    directory: Path
    state: dict
    receipt: dict
    identity: str


def seeds(namespace, registration, policy, pairs):
    """Spawn disjoint A/B streams in block order, shared across depths and folds."""
    if isinstance(registration, dict):
        registration = digest(registration)
    if (not isinstance(namespace, str) or not namespace.strip() or not isinstance(policy, dict)
            or not isinstance(registration, str) or not re.fullmatch('[a-f0-9]{64}', registration)
            or type(pairs) is not int or pairs < 1):
        raise ValueError('Expected a namespace, source registration, policy and explicit pair count')
    entropy = digest(dict(namespace=namespace, registration=registration, policy=digest(policy)))
    streams = np.random.SeedSequence(int(entropy, 16)).spawn(2*pairs)
    values = [int(s.generate_state(1, dtype=np.uint32)[0]) for s in streams]
    if len(set(values)) != len(values) or 0 in values:
        raise ValueError('Colliding or original training schedule')
    return tuple(zip(values[::2], values[1::2], strict=True))


def schedule(seed, size):
    """Generate the CPU initialization and all epoch permutations without an update."""
    if type(seed) is not int or not 0 <= seed < 2**32 or type(size) is not int or size <= 0:
        raise ValueError('Invalid optimizer seed or training row count')
    return replication_fit.schedule(seed, size)


def _authority(data):
    """Bind the supplied training object to the public crossing and signed penalty."""
    if not isinstance(data, frontier_fitting.Training):
        raise ValueError('Expected the registered depth training context')
    plan = data.plan
    reg = read(PUBLIC/slug(plan['proposal'])/'registration.json')
    original = read(PUBLIC/slug(plan['source_trial'])/'registration.json')
    d = original['design']
    if (plan != reg['design'] or plan['operator'] != 'joint-readouts' or plan['branch'] != 'representation'
            or plan['factor'] != 'head' or plan['sites'] != 'centerline'
            or (data.primary, data.other) != (plan['baseline'], plan['alternate'])
            or reg['parent'] != digest(original) or reg['outcome'] != digest(data.parent)
            or reg['inputs'] != data.folds or original['inputs'] != data.folds or set(data.folds) != set(GROUPS)
            or reg['encoder'] != digest(data.config['encoder_identity']) or data.config['stride'] != encoder.CORE//2
            or original['recipe'] != reg['recipe'] or reg['recipe'] != loss_fitting.recipe(plan)
            or plan['revision'] != d['revision'] or original['screening'] != digest(data.d)):
        raise ValueError('Different training release, partitions or optimizer')
    folder = PUBLIC.parent/'cycles'/slug(d['cycle'])/'implementations'/slug(d['implementation'])
    submission, validation = (read(folder/(k+'.json')) for k in ('submission', 'validation'))
    objective = read(PUBLIC/slug(d['objective'])/'registration.json')
    if (digest(objective) != original['objective'] or objective['design']['validation'] != digest(validation)
            or validation['operator'] != 'skeleton-recall' or validation['passed'] is not True
            or validation['submission'] != digest(submission) or validation['revision'] != plan['revision']
            or submission['revision'] != plan['revision'] or submission['patch'] != data.patch):
        raise ValueError('Different signed centerline objective')
    for file in (objective_fitting.WORKER, loss_fitting.WORKER, loss_validation.__file__, role_numeric.__file__,
                 objective_fitting.__file__, frontier_fitting.__file__, loss_transport.__file__, head_models.__file__):
        if source(file) != reg['sources'][Path(file).name]:
            raise ValueError('Changed numeric source '+Path(file).name)
    return reg


def _prepare(data, fold, arm, seed, *, original):
    reg = _authority(data)
    if fold not in GROUPS or arm not in (data.primary, data.other):
        raise ValueError('Unknown depth or fold')
    prior = data.parent['fits'][fold][arm]
    if (seed == prior['seed']) != original:
        raise ValueError('The original schedule is reserved for parent replay')
    fp = data.folds[fold]
    if (fp['train'] != sorted(f for f, r in MARKED.items() if r['group'] != fold)
            or fp['test'] != sorted(f for f, r in MARKED.items() if r['group'] == fold)):
        raise ValueError('Unverified fold membership')
    other = data.parent['fits'][fold][data.other if arm == data.primary else data.primary]
    keys = ('inputs', 'weights', 'coordinate_digest', 'initialization', 'permutations', 'iterations',
            'activation', 'seed', 'source', 'revision', 'train_fields', 'validation_fields')
    if (prior['fold'] != fold or prior['arm'] != arm or prior['weights'] is None or prior['activation'] != 'tanh'
            or prior['revision'] != data.plan['revision'] or prior['source'] != digest(data.patch)
            or ('depth' in prior['variant'].split('-')) != (arm == data.primary)
            or any(prior[k] != other[k] for k in keys)
            or any(prior['training_hashes'][k] != other['training_hashes'][k] for k in ('y','mass','lengths'))):
        raise ValueError('The two depths differ in their training contract')
    rows, scaler, template, _ = data.verified(fold, arm)
    size = len(rows['y'])
    expected = schedule(seed, size)
    if (expected['iterations'] != prior['iterations']
            or original and any(prior[k] != v for k,v in expected.items())
            or not original and (expected['initialization'] == prior['initialization']
                                 or expected['permutations'] == prior['permutations'])):
        raise ValueError('Schedule is not the requested original or independent redraw')
    scale = dict(mean=scaler.mean_, scale=scaler.scale_)
    native = {k: rows[k][:, :head_models.NATIVE] for k in ('x', 'sites')}
    proof = {k:prior[k] for k in ('variant','inputs','activation','weights','coordinate_digest','training_hashes',
                                'train_fields','validation_fields','source','revision')}
    proof.update(expected, fold=fold, arm=arm, prior=prior['fitted_state_hash'], registration=digest(reg),
                 rows=size, scaler=frontier_fitting.fingerprint(scale), native=frontier_fitting.fingerprint(native),
                 recipe=dict(reg['recipe'], seed=seed, weighted=True))
    return Prepared(rows, scale, template, proof)


def prepare(data, fold, arm, seed):
    """Recover the released training rows. Fresh seeds affect the optimizer only."""
    return _prepare(data, fold, arm, seed, original=False)


def _history(receipt):
    for key in ('training_loss', 'penalties'):
        values = np.asarray(receipt[key])
        if (values.shape != (head_models.EPOCHS,) or not np.isfinite(values).all() or np.any(values < 0)
                or key == 'penalties' and (not values.any() or np.any(values > 1))):
            raise ValueError('Invalid training history '+key)


def _collect(batch, output, out):
    """Check the worker wire schema against the new schedule, never against seed zero."""
    def take(name, shape, dtype):
        return role_numeric.array(output/(name+'.npy'), shape, dtype)

    proof = batch.proof
    count = head_models.EPOCHS
    initial = take('initialization', (32,), np.uint8).tobytes().hex()
    order = [p.tobytes().hex() for p in take('permutations', (count, 32), np.uint8)]
    if (initial != proof['initialization'] or order != proof['permutations']
            or take('iterations', (), np.int64).item() != proof['iterations']):
        raise ValueError('Worker departed from the independently generated schedule')
    history = {k:take(k, (count,), np.float64).tolist() for k in ('training_loss','penalties')}
    _history(history)
    arrays = dict(batch.scaler)
    for key, shape in head_models.SHAPES.items():
        if key not in arrays:
            arrays[key] = take(key, shape, np.float32)
    wire, target = out/'wire.npz', out/'state.npz'
    np.savez_compressed(wire, **arrays)
    state = loss_transport.decode(head_models.load(wire), batch.template)
    np.savez_compressed(target, **state)
    return dict(**proof, **history, wire=encoder.sha256(wire), fitted_state_hash=encoder.sha256(target),
                parameters=frontier_fitting.fingerprint(state))


def _load(batch, out, receipt, *, original=False):
    proof = batch.proof
    if not original and (not proof.keys() <= receipt.keys() or any(receipt[k] != v for k, v in proof.items())):
        raise ValueError('Fresh head does not match the scheduled training proof')
    _history(receipt)
    wire, target = out/'wire.npz', out/'state.npz'
    if (wire.is_symlink() or target.is_symlink() or encoder.sha256(wire) != receipt['wire']
            or encoder.sha256(target) != receipt['fitted_state_hash']):
        raise ValueError('Changed paired classifier artifact')
    state = head_models.load(target)
    decoded = loss_transport.decode(head_models.load(wire), batch.template)
    if (not original and frontier_fitting.fingerprint(state) != receipt['parameters']
            or any(not np.array_equal(state[k], v) for k,v in batch.scaler.items())
            or any(state[k].dtype != v.dtype or state[k].strides != v.strides
                   or state[k].tobytes() != v.tobytes() for k,v in decoded.items())):
        raise ValueError('Different parameter values, scaler or classifier layout')
    for value in state.values():
        value.flags.writeable = False
    return Head(proof['fold'], proof['arm'], proof['seed'], out, state, receipt, digest(receipt))


def fit(data, fold, arm, seed, out):
    """Execute one weighted signed objective in the controller's provisioned sandbox."""
    active = getattr(data, 'active', None)
    if active is None or active.replay or active.ledger is None or not callable(getattr(data, 'invoke', None)):
        raise ValueError('Fresh training requires an active numeric trial and an isolated invocation')
    batch = prepare(data, fold, arm, seed)
    with TemporaryDirectory(prefix='interplane-paired-') as tmp:
        bundle, inputs, output = [Path(tmp)/k for k in ('source', 'data', 'out')]
        inputs.mkdir()
        np.savez(inputs/'rows.npz', **batch.rows)
        write(inputs/'recipe.json', batch.proof['recipe'])
        loss_validation.bundle(bundle, objective_fitting.WORKER, data.patch)
        shutil.copyfile(loss_fitting.WORKER, bundle/'numeric.py')
        usage = data.invoke(bundle, inputs, output, batch.proof['activation'], active.design['limits']['fit_seconds'])
        active.ledger.event('isolated_cpu', dict(group=fold, arm=arm, seed=seed, cpu=usage['cpu_seconds']))
        receipt = dict(_collect(batch, output, out), usage=usage)
    _load(batch, out, receipt)
    return receipt


def restore(data, fold, arm, seed, out, receipt):
    """Verify one committed fresh fit against regenerated rows and schedule."""
    return _load(prepare(data, fold, arm, seed), out, receipt)


def parent(data, fold, arm):
    """Reopen a released head under its original schedule. No optimizer or fresh fit."""
    out, receipt = data.committed['fit',fold,arm]
    if dict(receipt, calibration=data.committed['calibrate',fold,arm][1]) != data.parent['fits'][fold][arm]:
        raise ValueError('Expected the exact released classifier and calibration')
    batch = _prepare(data, fold, arm, receipt['seed'], original=True)
    return _load(batch, out, receipt, original=True)


def project(data, head, field, training):
    """Return both native score grids, the feature SHA and training projection error.

    The released scorer rechecks the state hash and verifies the projected
    original-grid logits against direct evaluation on sampled training rows.
    Held inference opens only the clean image and frozen token caches.
    """
    fold, arm, receipt = head.fold, head.arm, head.receipt
    if (type(training) is not bool or field not in data.folds[fold]['train' if training else 'test']
            or digest(receipt) != head.identity or receipt['seed'] != head.seed or receipt['arm'] != arm
            or receipt['fold'] != fold or receipt['revision'] != data.plan['revision']
            or receipt['inputs'] != data.parent['fits'][fold][arm]['inputs']):
        raise ValueError('Invalid paired head, field or projection role')
    # Keep the training context's archive bindings intact across all pairings.
    scorer = copy(data.model)
    variant = receipt['variant']
    scorer.fits = {(fold, variant):(head.directory, receipt)}
    maps, feature, error = scorer.scores(fold, variant, field, training)
    if not training:
        _, archived = data.committed['predict',fold,arm+'-'+field]
        if feature != archived['features'] or error is not None:
            raise ValueError('Held feature identity changed')
    return maps, feature, error
