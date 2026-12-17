"""Bind released fixed-study heads to their original TEM training cutoffs without image access."""
from contextlib import closing
from dataclasses import dataclass
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import sqlite3

from nomad_harness import depth_features, encoder, head_models, objective_design
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.ledger import canonical, digest_bytes
from nomad_harness.matrix_design import cell
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read, slug, source

from .serial import BLOCKS, GRIDS


@dataclass(frozen=True)
class TransferHeads:
    """The classifier inputs stay local. Only identity is intended for publication."""

    states: dict
    cutoffs: dict
    encoder_path: Path
    encoder_digest: str
    identity: dict


def _assignment(reg, arms):
    d = reg['design']
    if (d['operator'] != 'objective-matrix' or d['sites'] != 'centerline' or d['factor'] != 'head'
            or d['parent'] != 'W+E' or d['recipe']['activation'] != 'tanh' or tuple(d['grids']) != GRIDS):
        raise ValueError('Expected the released centerline classifier crossing on both grids')
    parts = d['champion'].split('-')
    final = cell(p for p in parts if p != 'depth')
    middle, last = BLOCKS
    if ('depth' not in parts or 'head' not in parts or final == 'head'
            or set(arms) != set(BLOCKS) or arms[middle] != d['primary']
            or d['parents'].get(arms[middle]) != d['champion'] or d['parents'].get(arms[last]) != final
            or not set(arms.values()) <= set(d['admitted'])):
        raise ValueError('Require the primary arm and its matched final-layer arm')
    if len(GROUPS) != 5 or set(reg['inputs']) != set(GROUPS):
        raise ValueError('Require all five fixed acquisition groups')
    for fold, fp in reg['inputs'].items():
        test = sorted(f for f, row in MARKED.items() if row['group'] == fold)
        if not test or fp['test'] != test or fp['train'] != sorted(set(MARKED) - set(test)):
            raise ValueError('Changed fixed training or validation partition')


def _sources(reg):
    """Resolve the implementation, joint parent and actual depth source named by the crossing."""
    d = reg['design']
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    question = read(root/'objective-matrix'/d['proposal']/'screening.json')['question']
    parent, base = objective_design.released(d['source_trial'])
    objective, loss = objective_design.released(d['objective'])
    if (digest(question) != reg['screening'] or not question['eligible']
            or any(d[k] != v for k, v in question['plan'].items())
            or question['registered'] != reg['parent'] or digest(parent) != reg['parent']
            or question['loss_registration'] != reg['objective'] or digest(objective) != reg['objective']
            or question['result'] != digest(base) or question['loss_result'] != digest(loss)
            or objective['inputs'] != reg['inputs'] or objective['recipe'] != reg['recipe']
            or objective['design']['recipe'] != d['recipe'] or objective['design']['revision'] != d['revision']
            or question['revision'] != d['revision'] or objective['design']['source_trial'] != d['implementation']):
        raise ValueError('Unbound parent, objective or implementation revision')
    folder = root/'implementations'/slug(d['implementation'])
    submission, validation = (read(folder/(k+'.json')) for k in ('submission', 'validation'))
    if (not validation['passed'] or digest(validation) != objective['design']['validation']
            or validation['submission'] != digest(submission) or validation['revision'] != d['revision']
            or submission['revision'] != d['revision']):
        raise ValueError('Invalid released implementation')
    joint = parent['design']
    source_depth = joint['sources']['depth']
    depth, views = objective_design.released(source_depth['trial'])
    if (source_depth['registration'] != digest(depth) or source_depth['outcome'] != digest(views)
            or source_depth['arm'] != depth['design']['primary']
            or depth_features.BLOCKS[source_depth['arm']] != BLOCKS[0] or depth_features.FINAL != BLOCKS[1]
            or joint['sources']['head']['arm'] != d['recipe']['activation']
            or any(s[k] != reg[k] for s in (parent, depth) for k in ('reference', 'encoder', 'inputs'))
            or any(s['design'][k] != d[k] for s in (parent, depth) for k in ('study', 'seed_offset', 'parent'))
            or depth['design']['grid_study'] != joint['grid_study']):
        raise ValueError('Depth source does not share the registered encoder, inputs or folds')
    # The depth operator takes its identity from the overlap study and the actual
    # checkpoint path from its grid study. Require both configs to attest to it.
    study = read(PRIVATE.parent/slug(d['study'])/'config.json')['encoder_identity']
    grid = read(PRIVATE.parent/slug(joint['grid_study'])/'config.json')
    path = Path(grid['encoder_checkpoint'])
    checkpoint = study['checkpoint_sha256']
    if (digest(study) != reg['encoder'] or grid['encoder_identity'] != study
            or encoder.identity(path, checkpoint) != study):
        raise ValueError('Frozen encoder does not match the source studies')
    for name in ('encoder.py', 'head_models.py', 'five_models.py', 'grid_features.py', 'transfer_trial.py'):
        if source(Path(encoder.__file__).with_name(name)) != reg['sources'][name]:
            raise ValueError('Changed frozen readout or calibration source '+name)
    provenance = dict(parent=d['source_trial'], parent_registration=reg['parent'], parent_release=question['result'],
                      objective=d['objective'], objective_registration=reg['objective'],
                      objective_release=question['loss_result'], implementation=d['implementation'],
                      patch=digest(submission['patch']), validation=digest(validation), reference=reg['reference'],
                      screening=reg['screening'], depth=source_depth, study=d['study'], grid_study=joint['grid_study'],
                      calibration_source=reg['sources']['transfer_trial.py'])
    return base['fits'], views['fits'], provenance, path, checkpoint


def _job(db, archive, phase, fold, arm):
    """Read exactly one committed attempt in the same read-only ledger snapshot."""
    d = archive.design
    key = '/'.join((phase, d['search'], fold, arm, str(d['seed_offset'])))
    rows = db.execute('SELECT * FROM jobs WHERE phase=? AND fold=? AND method=?',
                      (phase, fold, arm)).fetchall()
    if (len(rows) != 1 or rows[0]['key'] != key or rows[0]['search'] != d['search']
            or rows[0]['seed_offset'] != d['seed_offset'] or not 1 <= rows[0]['attempt'] <= d['limits']['max_attempts']):
        raise ValueError('Missing or mismatched archived job '+key)
    row = rows[0]
    folder, result = archive.validated(row)
    receipt = json.loads(row['receipt'])
    if receipt['attempt'] != row['attempt']:
        raise ValueError('Receipt belongs to another attempt '+key)
    return folder, result, receipt['products'], row['artifact_hash']


def _parameters(path, expected):
    data = path.read_bytes()
    if digest_bytes(data) != expected:
        raise ValueError('Parameter bytes differ from the released fit')
    return head_models.load(BytesIO(data))


def _cutoffs(fit, cal, train):
    """The released projection evidence records the exact calibration fields."""
    threshold = cal['thresholds']
    if (cal['fitted_state_hash'] != fit['fitted_state_hash'] or set(threshold) != set(GRIDS)
            or set(cal['projection_errors']) != set(train)
            or any(type(t) not in (int, float) or not isfinite(t) for t in threshold.values())
            or any(type(v) not in (int, float) or not isfinite(v) or v < 0 for v in cal['projection_errors'].values())):
        raise ValueError('Unverified grid calibration for '+fit['fold']+'/'+fit['arm'])
    return threshold


def _head(db, archive, fold, arm, published, parent, patch):
    reg = archive.registration
    d, fp = reg['design'], reg['inputs'][fold]
    folder, fit, products, fit_hash = _job(db, archive, 'fit', fold, arm)
    _, cal, extra, cal_hash = _job(db, archive, 'calibrate', fold, arm)
    if (dict(fit, calibration=cal) != published or extra
            or products != {'state.npz': fit['fitted_state_hash'], 'wire.npz': fit['wire']}
            or fit['arm'] != arm or fit['fold'] != fold or fit['variant'] != d['parents'][arm]
            or fit['activation'] != d['recipe']['activation'] or fit['revision'] != d['revision']
            or fit['source'] != patch or fit['prior'] != parent['fitted_state_hash']
            or fit['coordinate_digest'] != fp['coordinate_digest'] or fit['train_fields'] != fp['train']
            or fit['validation_fields'] != fp['test'] or set(fit['inputs']) != set(fp['train'])
            or any(fit[k] != parent[k] for k in ('fold', 'variant', 'activation', 'train_fields', 'validation_fields',
                    'inputs', 'weights', 'coordinate_digest', 'initialization', 'permutations', 'iterations', 'seed'))):
        raise ValueError('Unverified archived fit for '+fold+'/'+arm)
    threshold = _cutoffs(fit, cal, fp['train'])
    state = _parameters(folder/'state.npz', fit['fitted_state_hash'])
    wire = _parameters(folder/'wire.npz', fit['wire'])
    for k, value in state.items():
        if value.dtype != wire[k].dtype or value.tobytes() != wire[k].tobytes():
            raise ValueError('Decoded head changed the fitted parameters')
        value.flags.writeable = False
    proof = dict(arm=arm, state=fit['fitted_state_hash'], wire=fit['wire'], prior=fit['prior'],
                 fit=fit_hash, calibrate=cal_hash, thresholds=dict(threshold), training=digest(fit['training_hashes']))
    return state, threshold, proof


def _paired(fits, views, arms, depth):
    middle, final = (fits[arms[b]] for b in BLOCKS)
    if (middle['inputs'] != final['inputs'] or middle['weights'] != final['weights']
            or any(middle['training_hashes'][k] != final['training_hashes'][k] for k in ('y', 'lengths', 'mass'))
            or views[depth]['block'] != BLOCKS[0]
            or any(h['depth'] != views[depth]['feature_hashes'][field]
                   or h['original'] != views['linear']['feature_hashes'][field]
                   for field, h in middle['inputs'].items())):
        raise ValueError('The two heads do not share training rows or the registered block inputs')


def bind(trial, arms):
    """Return the two registered five-fold ensembles with path-free public provenance.

    arms uses integer block IDs. Public block keys are strings so a JSON round
    trip preserves the exact record. No fields, masks or predictions are loaded.
    """
    reg, result = objective_design.released(slug(trial))
    _assignment(reg, arms)
    location = PRIVATE/trial/'ledger.sqlite'
    if not location.is_file():
        raise FileNotFoundError('The released fits require their local ledger')
    archive = Trial(trial, reg)
    states = {b: {} for b in BLOCKS}
    cutoffs = {b: {} for b in BLOCKS}
    folds = {}
    with closing(sqlite3.connect(location.as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        studies = db.execute('SELECT id, state, manifest_hash, manifest FROM study').fetchall()
        if (len(studies) != 1 or tuple(studies[0]) != (trial, 'complete', digest(reg), canonical(reg))
                or set(result['fits']) != set(GROUPS)):
            raise ValueError('Require a complete released five-region ledger for this exact registration')
        base, views, provenance, path, checkpoint = _sources(reg)
        for fold, fp in sorted(reg['inputs'].items()):
            fits = result['fits'][fold]
            _paired(fits, views[fold], arms, provenance['depth']['arm'])
            heads = {}
            for b in BLOCKS:
                arm = arms[b]
                parent = base[fold][reg['design']['parents'][arm]]
                states[b][fold], cutoffs[b][fold], heads[str(b)] = _head(
                    db, archive, fold, arm, fits[arm], parent, provenance['patch'])
            folds[fold] = dict(train=fp['train'], test=fp['test'], coordinate_digest=fp['coordinate_digest'],
                               inputs=digest(fits[arms[BLOCKS[0]]]['inputs']), heads=heads)
    identity = dict(trial=trial, release=digest(result), registration=digest(reg), revision=reg['design']['revision'],
                    encoder=reg['encoder'], encoder_digest=checkpoint, provenance=provenance,
                    arms={str(b): arms[b] for b in BLOCKS}, folds=folds)
    return TransferHeads(states, cutoffs, path, checkpoint, identity)
