"""Draw-matched nonlinear head, zero penalty and two equal-count site objectives."""
from io import BytesIO
import math
from pathlib import Path

import numpy as np
from sklearn.preprocessing import StandardScaler

from . import (encoder, fit_trial, fixed_coding, geometry, head_models, loss_fitting, loss_inputs,
               loss_transport, loss_validation, methods, specificity_trial, tensor_boundary)
from .data import GROUPS, MARKED, study_field
from .ledger import digest_bytes
from .trial_control import PUBLIC, digest, read, slug, source


ARMS = ('unchanged', 'centerline', 'foreground')


def _draw(draw):
    if (set(draw) != {'offset','initialization','foreground'}
            or any(type(v) is not int or v < 0 for v in draw.values())
            or draw['initialization'] >= 2**64):
        raise ValueError('Invalid sampling, initialization or foreground seed')
    return dict(draw)


def schedule(seed, size):
    """Independently replay initialization and each epoch permutation, without fitting."""
    import torch
    with torch.random.fork_rng(devices=[]):
        torch.random.default_generator.manual_seed(seed)
        model = torch.nn.Sequential(torch.nn.Linear(head_models.DIM, head_models.WIDTH), torch.nn.Tanh(),
                                    torch.nn.Linear(head_models.WIDTH, 1))
        initial = digest_bytes(b''.join(p.detach().numpy().tobytes() for p in model.parameters()))
        order = torch.Generator().manual_seed(seed)
        permutations = [digest_bytes(torch.randperm(size, generator=order).numpy().tobytes())
                        for _ in range(head_models.EPOCHS)]
    return dict(seed=seed, initialization=initial, permutations=permutations,
                iterations=head_models.EPOCHS*math.ceil(size/head_models.BATCH))


def _hashes(values):
    return {k:digest_bytes(a.tobytes()) for k,a in values.items()}


def _drawing(data, g, f, draw):
    if f not in data.folds[g]['train'] or MARKED[f]['group'] == g:
        raise ValueError('Only an eligible training drawing can supply paired examples')
    image,mask,pitch = study_field(f, Path(data.config['data_root']))
    seed = int(f[1:]) + draw['offset']
    ids = methods.sample_indices(mask, 'study', seed)
    center = np.flatnonzero(geometry.thin(mask))
    foreground,support = specificity_trial.support(f, mask, draw['foreground'])
    if (support['centerline'] != digest_bytes(center.tobytes()) or len(center) != len(foreground)
            or len(np.unique(ids)) != len(ids)):
        raise ValueError('Inconsistent training drawing or supervision budget')
    y = mask.ravel()[ids]
    samples = dict(seed=seed, count=len(ids), painted=int(y.sum()), unmarked=int((~y).sum()),
                   digest=digest_bytes(ids.tobytes()),
                   shared_centerline=len(np.intersect1d(ids, center, assume_unique=True)),
                   shared_foreground=len(np.intersect1d(ids, foreground, assume_unique=True)))
    native = methods._native(image, pitch, 'W').reshape(-1, head_models.NATIVE)
    tokens,key = data.features(f, image)
    def extract(indices):
        return np.column_stack((native[indices], encoder.sample_features(tokens, image.shape, indices)))
    return extract(ids), y, extract(center), extract(foreground), key, samples, support, (ids,center,foreground)


class Rows:
    """One shared, training-only scaler, paired coordinates and drawing-level supports."""
    def __init__(self, data, draw, g):
        draw = _draw(draw)
        if g not in GROUPS or not data.head or data.arm != 'tanh':
            raise ValueError('Expected the registered tanh head and a five-region split')
        train,valid = data.folds[g]['train'],data.folds[g]['test']
        if (sorted(train) != sorted(f for f,r in MARKED.items() if r['group'] != g)
                or sorted(valid) != sorted(f for f,r in MARKED.items() if r['group'] == g)):
            raise ValueError('Incomplete or overlapping training partition')
        original,parent = data.parent(g)
        features,labels,center,foreground = [],[],[],[]
        hashes,coordinates,samples,support = {},{},{},{}
        self.positions = {}
        for f in train:
            x,y,c,p,hashes[f],samples[f],support[f],positions = _drawing(data, g, f, draw)
            features.append(x)
            labels.append(y)
            center.append(c)
            foreground.append(p)
            coordinates[f] = positions[0].tolist()
            for kind,idx in zip(('examples','centerline','foreground'), positions, strict=True):
                self.positions[f+'_'+kind] = idx
        if hashes != parent['feature_hashes'] or valid != parent['validation_fields']:
            raise ValueError('Different encoder inputs or validation fields')
        self.x,self.y = np.concatenate(features),np.concatenate(labels)
        self.scaler = StandardScaler().fit(self.x)
        scaler = dict(mean=self.scaler.mean_, scale=self.scaler.scale_)
        if (draw['offset'] == data.design['seed_offset'] and
                (digest(coordinates) != parent['coordinate_digest']
                 or any(not np.array_equal(v, original[k]) for k,v in scaler.items()))):
            raise ValueError('Source draw no longer reproduces sampled coordinates or normalization')
        def transform(x):
            return self.scaler.transform(x).astype(np.float32)
        self.common = dict(x=transform(self.x), y=self.y.astype(np.float32),
                           lengths=np.array(list(map(len, center)), dtype=np.int64))
        self.sites = dict(centerline=transform(np.concatenate(center)), foreground=transform(np.concatenate(foreground)))
        if (not np.array_equal(np.unique(self.y), [0,1]) or self.x.shape != (len(self.y),head_models.DIM)
                or any(not np.isfinite(a).all() for a in (*self.common.values(), *self.sites.values()))):
            raise ValueError('Invalid training rows')
        self.base = dict(variant=data.arm, fold=g, train_fields=train, validation_fields=valid,
                         coordinate_digest=digest(coordinates), feature_hashes=hashes)
        self.schedule = schedule(draw['initialization'], len(self.y))
        self.proof = dict(**self.base, draw=draw, schedule=self.schedule, samples=samples, support=support,
                          scaler=_hashes(scaler), common=_hashes(self.common), penalties=_hashes(self.sites),
                          original=digest(parent), raw=_hashes(dict(x=self.x, y=self.y)))

    def resolve(self, arm):
        details = _details(self.proof, arm)
        which = 'foreground' if arm == 'foreground' else 'centerline'
        batch = dict(self.common, skeleton=self.sites[which])
        if (_hashes(batch) != details['training_hashes']
                or len(batch['skeleton']) != sum(s['count'] for s in details['training'].values())
                or _hashes(dict(mean=self.scaler.mean_, scale=self.scaler.scale_)) != self.proof['scaler']):
            raise ValueError('Changed training rows, count or scaler')
        return batch,details


def _details(proof, arm):
    if arm not in ARMS:
        raise ValueError('Unregistered site objective')
    which = 'foreground' if arm == 'foreground' else 'centerline'
    training = {f:dict(count=s['count'], digest=s['digest' if which=='foreground' else 'centerline'])
                for f,s in proof['support'].items()}
    hashes = dict(proof['common'], skeleton=proof['penalties'][which])
    details = {k:proof[k] for k in ('coordinate_digest','feature_hashes','train_fields','validation_fields')}
    return dict(details, training=training, training_hashes=hashes)


def _checkpoint(proof, path, receipt):
    target = path/'state.npz'
    keys = ('variant','fold','train_fields','validation_fields','coordinate_digest','feature_hashes')
    if (encoder.sha256(target) != receipt['fitted_state_hash']
            or any(receipt[k] != proof[k] for k in keys)
            or any(receipt[k] != v for k,v in proof['schedule'].items())
            or len(receipt['training_loss']) != head_models.EPOCHS or not np.isfinite(receipt['training_loss']).all()):
        raise ValueError('Changed checkpoint, training partition or optimization schedule')
    state = head_models.load(target)
    if _hashes({k:state[k] for k in ('mean','scale')}) != proof['scaler']:
        raise ValueError('Different training scaler')
    return state


def verify_training(proof, reference, fits, patch, revision):
    """Verify numerical identity on both recorded and newly committed four-fit sets."""
    if set(fits) != set(ARMS):
        raise ValueError('All three draw-matched fit arms are required')
    template = _checkpoint(proof, *reference)
    states = {'reference':reference[1]['fitted_state_hash']}
    for arm in ARMS:
        path,r = fits[arm]
        values = _checkpoint(proof, path, r)
        expected = _details(proof, arm)
        zero = arm == 'unchanged'
        objective = {'penalty.py':fixed_coding.PARENT} if zero else patch
        if (r['objective_arm'] != ('unchanged' if zero else 'penalty') or r['source'] != digest(objective)
                or r['revision'] != revision or any(r[k] != v for k,v in expected.items())
                or len(r['penalties']) != head_models.EPOCHS or not np.isfinite(r['penalties']).all()
                or any(v < 0 or v > 1 for v in r['penalties'])
                or (any(r['penalties']) if zero else not any(r['penalties']))):
            raise ValueError('Wrong source, training support or penalty')
        wire = {k:np.ascontiguousarray(v) for k,v in values.items()}
        decoded = loss_transport.decode(wire, template)
        with BytesIO() as stream:
            np.savez_compressed(stream, **wire)
            if digest_bytes(stream.getvalue()) != r['wire']:
                raise ValueError('Numeric wire identity changed')
        if any(v.strides != decoded[k].strides or v.tobytes() != decoded[k].tobytes() for k,v in values.items()):
            raise ValueError('Changed model layout')
        if zero and (r['training_loss'] != reference[1]['training_loss'] or r['fitted_state_hash'] != states['reference']):
            raise ValueError('Zero-weight control did not reproduce the ordinary tanh fit')
        states[arm] = r['fitted_state_hash']
    return dict(proof, states=states, reference=digest(reference[1]), revision=revision,
                fits={a:digest(r) for a,(_,r) in fits.items()})


def _authorized(data, patch, revision):
    """Resolve both accepted objective sources, including the zero-weight control."""
    root = PUBLIC.parent/'cycles'/slug(data.design['cycle'])
    name = slug(data.design['proposal'])
    folder = root/'implementations'/name
    assignment,submission,validation = (read(folder/(k+'.json')) for k in ('assignment','submission','validation'))
    job = read(root/'specificity'/name/'job.json')
    registered = read(PUBLIC/slug(job['name'])/'registration.json')
    design = registered['design']
    if (digest(registered) != job['registration'] or design['implementation'] != name
            or design['revision'] != revision or registered['inputs'] != data.folds
            or any(source(Path(__file__).with_name(k)) != v for k,v in registered['sources'].items())
            or registered['recipe'] != loss_fitting.recipe(data.design) or design['recipe']['activation'] != data.arm
            or assignment['decision']['operator'] != 'skeleton-recall' or validation['operator'] != 'skeleton-recall'
            or submission['revision'] != revision or submission['patch'] != patch or validation['passed'] is not True
            or validation['submission'] != digest(submission) or validation['assignment'] != digest(assignment)
            or validation['runtime'] != tensor_boundary.identity() or validation['revision'] != revision
            or validation['worker'] != source(loss_validation.WORKER) or validation['verifier'] != source(loss_validation.__file__)):
        raise ValueError('Changed objective, accepted source or numeric implementation')
    with fixed_coding.store_for(root, assignment) as (store,scope):
        for alias in fixed_coding.aliases(assignment).values():
            for role,files in (('penalty',patch), ('unchanged',{'penalty.py':fixed_coding.PARENT})):
                if store.fit_source(f'{scope}-objective/{role}/{alias}') != files:
                    raise ValueError('Unverified objective binding')
    return design['recipe']


class _ObjectiveInputs:
    """Supply the independently fitted parent to the existing isolated fit and its verifier."""
    def __init__(self, rows, reference, arm):
        self.rows,self.reference,self.sites = rows,reference,arm
        self.head,self.arm = True,rows.base['variant']
        self.committed = {('fit',rows.base['fold'],self.arm):reference}

    def training(self, group):
        if group != self.rows.base['fold']:
            raise ValueError('Wrong training partition')
        batch,details = self.rows.resolve(self.sites)
        return batch,self.rows.scaler,_checkpoint(self.rows.proof, *self.reference),details


class Training:
    """A single registered draw. The controller leases every stage and owns the budget."""
    def __init__(self, data, draw, patch, invoke, active):
        if (not isinstance(data, loss_inputs.Inputs) or not isinstance(active, loss_fitting.NumericTrial)
                or not data.head or data.arm != 'tanh' or set(data.folds) != set(GROUPS)):
            raise ValueError('Expected a verified nonlinear head and a numeric trial')
        self.data,self.draw,self.active,self.invoke = data,_draw(draw),active,invoke
        self.patch = dict(patch)
        self.revision = active.design['revision']
        recipe = _authorized(data, self.patch, self.revision)
        self._patch_digest = digest(self.patch)
        # loss_fitting.recipe calls its torch seed "seed_offset". Sampled IDs were resolved separately.
        self.numeric = dict(factor=data.design['factor'], recipe=recipe, seed_offset=self.draw['initialization'],
                            revision=self.revision, limits=dict(fit_seconds=active.design['limits']['fit_seconds']))
        self.references,self.samples,self.proofs = {},{},{}
        self._rows = None

    def _dispatch(self):
        d = self.active.design
        if (self.active.replay or self.active.ledger is None or d.get('operator') != 'paired-draw'
                or d['draw'] != self.draw or d['seed_offset'] != self.draw['offset']
                or d['implementation'] != self.data.design['proposal'] or d['revision'] != self.revision
                or d['recipe'] != self.numeric['recipe'] or d['arms'] != list(ARMS) or d['reference'] != 'ordinary'
                or self.active.registration['recipe'] != loss_fitting.recipe(self.numeric)
                or self.active.registration['inputs'] != self.data.folds or digest(self.patch) != self._patch_digest
                or d['limits']['max_fits'] != (len(ARMS)+1)*len(GROUPS)):
            raise ValueError('A complete registered paired draw is required for training')

    def rows(self, g):
        if self._rows is None or self._rows.base['fold'] != g:
            self._rows = None
            rows = Rows(self.data, self.draw, g)
            for f,s in rows.proof['samples'].items():
                proof = dict(examples=s, support=rows.proof['support'][f])
                if self.samples.setdefault(f,proof) != proof:
                    raise ValueError('Sampling varied with the held-out group')
            if self.proofs.setdefault(g, rows.proof) != rows.proof:
                raise ValueError('The paired inputs changed between fits')
            self._rows = rows
        return self._rows

    def reference(self, g, directory):
        self._dispatch()
        rows = self.rows(g)
        positions = directory/'positions.npz'
        np.savez_compressed(positions, **rows.positions)
        state,info = head_models.fit(rows.x, rows.y, self.data.arm, self.draw['initialization'], fit_trial.progress)
        target = directory/'state.npz'
        np.savez_compressed(target, **state)
        receipt = dict(**rows.base, **info, fitted_state_hash=encoder.sha256(target),
                       positions=encoder.sha256(positions), draw=self.draw, pairing=digest(rows.proof),
                       source=source(head_models.__file__))
        _checkpoint(rows.proof, directory, receipt)
        return receipt

    def bind_reference(self, g, path, receipt):
        proof = self.proofs[g] if g in self.proofs else self.rows(g).proof
        positions = path/'positions.npz'
        if (receipt['draw'] != self.draw or receipt['source'] != source(head_models.__file__)
                or receipt['pairing'] != digest(proof) or receipt['positions'] != encoder.sha256(positions)):
            raise ValueError('Different ordinary reference draw or sampled positions')
        expected = {}
        for f,s in proof['support'].items():
            expected[f+'_examples'] = proof['samples'][f]['digest']
            expected[f+'_centerline'] = s['centerline']
            expected[f+'_foreground'] = s['digest']
        with np.load(positions, allow_pickle=False) as saved:
            if (set(saved.files) != set(expected) or any(saved[k].dtype != np.int64 or saved[k].ndim != 1
                    or digest_bytes(saved[k].tobytes()) != h for k,h in expected.items())):
                raise ValueError('Different training positions')
        _checkpoint(proof, path, receipt)
        self.references[g] = path,receipt

    def fit(self, g, arm, directory):
        self._dispatch()
        if not callable(self.invoke) or arm not in ARMS or g not in self.references:
            raise ValueError('Missing active numeric fit or matched ordinary reference')
        rows = self.rows(g)
        reference = self.references[g]
        if reference[1]['pairing'] != digest(rows.proof):
            raise ValueError('Different training inputs after the ordinary reference')
        inputs = _ObjectiveInputs(rows, reference, arm)
        role = 'unchanged' if arm == 'unchanged' else 'penalty'
        patch = {'penalty.py':fixed_coding.PARENT} if role == 'unchanged' else self.patch
        result = loss_fitting.train_one(inputs, self.numeric, self.active, role, g, directory, self.invoke, patch)
        target,wire = directory/'state.npz',directory/'wire.npz'
        target.rename(wire)
        template = _checkpoint(rows.proof, *reference)
        state = loss_transport.decode(head_models.load(wire), template)
        np.savez_compressed(target, **state)
        receipt = dict(result, sites=arm, draw=self.draw, pairing=digest(rows.proof), reference=digest(reference[1]),
                       wire=result['fitted_state_hash'], fitted_state_hash=encoder.sha256(target))
        final = _checkpoint(rows.proof, directory, receipt)
        if (any(final[k].strides != v.strides or final[k].tobytes() != v.tobytes() for k,v in state.items())
                or arm == 'unchanged' and receipt['fitted_state_hash'] != reference[1]['fitted_state_hash']):
            raise ValueError('Different fitted state or failed ordinary control reproduction')
        return receipt

    def verify(self, g, fits):
        if g not in self.references or set(fits) != set(ARMS):
            raise ValueError('Incomplete draw or missing ordinary reference')
        reference = self.references[g]
        self.bind_reference(g, *reference)
        for arm,(path,r) in fits.items():
            if (r['sites'] != arm or r['draw'] != self.draw or r['pairing'] != reference[1]['pairing']
                    or r['reference'] != digest(reference[1]) or r['wire'] != encoder.sha256(path/'wire.npz')):
                raise ValueError('Different draw, objective arm or wire payload')
        return verify_training(self.proofs[g], reference, fits, self.patch, self.revision)
