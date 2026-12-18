"""Replay the released hard-example teacher and redistribute its weights on training rows only."""
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits

from . import encoder, example_trial, model_state, objective_design
from .data import GROUPS, MANIFEST, MARKED
from .ledger import digest_bytes
from .trial_control import PUBLIC, digest, read


ARMS = ('spatial', 'ordered')
BASELINE = 'parent'


def _hash(values, dtype='<f8'):
    return digest_bytes(np.ascontiguousarray(values, dtype=dtype).tobytes())


def _sources(training, g):
    """Bind the teacher and the original centerline fit before opening a fold's arrays."""
    q, model = training.d, training.model
    if g not in GROUPS or q['sites'] != 'centerline' or not q['eligible']:
        raise ValueError('Expected a registered centerline training fold')
    fp = training.folds[g]
    if (sorted(fp['train']) != sorted(f for f, v in MARKED.items() if v['group'] != g)
            or sorted(fp['test']) != sorted(f for f, v in MARKED.items() if v['group'] == g)):
        raise ValueError('Incomplete or foreign training partition')
    name = objective_design.study_name(q['parent'], q['sites'])
    reg, released = objective_design.released(name)
    design = reg['design']
    arm = design['primary']
    parent = design['parents'][arm]
    joint = read(PUBLIC/q['base']/'registration.json')
    if (reg['screening'] != digest(q) or reg['inputs'] != training.folds
            or reg['encoder'] != digest(training.config['encoder_identity'])
            or reg['parent'] != q['registered'] or digest(joint) != reg['parent']
            or joint['design'] != model.d or model.sources != model.d['sources']
            or digest(training.joint) != q['result'] or reg['objective'] != q['loss_registration']
            or digest(training.objective) != q['loss_result'] or design['source_trial'] != q['base']
            or design['sites'] != q['sites'] or arm != q['plan']['primary']
            or released['candidate'] != 'overlap-'+arm or released['candidate'] not in released['supported']
            or set(parent.split('-')) != {'course', 'depth', 'examples', 'head'}):
        raise ValueError('Different reference study, objective or training draw')
    current = released['fits'][g][arm]
    # Training.rows checks all support sites, sampled rows, the scaler and the
    # unmodified weights against the committed joint classifier.
    _, _, _, fit, hashes = training.rows(g, parent)
    if (current['training_hashes'] != hashes or current['variant'] != parent or current['arm'] != arm
            or current['prior'] != fit['fitted_state_hash'] or current['revision'] != q['revision']
            or any(current[k] != fit[k] for k in ('fold', 'inputs', 'weights', 'coordinate_digest',
                   'initialization', 'permutations', 'iterations', 'seed', 'activation',
                   'train_fields', 'validation_fields'))):
        raise ValueError('Centerline parent training rows differ from the released fit')
    specs = model.sources
    for factor, variant in (('examples', 'hard'), ('course', 'course')):
        if (specs[factor]['arm'] != variant or digest(model.releases[factor]) != specs[factor]['outcome']
                or digest(read(PUBLIC/specs[factor]['trial']/'registration.json')) != specs[factor]['registration']):
            raise ValueError('Training weights lack a verified single-factor source')
    path, row = model.fitted('examples', g, 'linear')
    teacher = model.releases['examples']['fits'][g]['linear']
    calibration = model.stored['examples']['calibrate', g, 'linear'][1]
    if (dict(row, calibration=calibration) != teacher or teacher['fold'] != g
            or teacher['coordinate_digest'] != fp['coordinate_digest']
            or teacher['train_fields'] != fp['train'] or teacher['validation_fields'] != fp['test']
            or encoder.sha256(path/'state.npz') != teacher['fitted_state_hash']):
        raise ValueError('Unverified fold-specific example teacher')
    state = model_state.load_fitted(path/'state.npz', 'study')
    if state.method != model.d['parent']:
        raise ValueError('Wrong teacher representation')
    source = dict(trial=name, arm=arm, registration=digest(reg), fit=digest(current),
                  training_hashes=hashes, joint=q['registered'], teacher=specs['examples'],
                  teacher_state=teacher['fitted_state_hash'], teacher_fit=digest(teacher))
    return state, current, source


def _reassign(scores, ids, groups, weights):
    """Higher within-group teacher percentiles receive the larger existing weights."""
    percentile = np.empty(len(ids), dtype=np.float64)
    for group in np.unique(groups):
        rows = np.flatnonzero(groups == group)
        percentile[rows] = (rankdata(scores[rows], method='average') - 0.5) / len(rows)
    order = np.lexsort((ids, scores, percentile))
    changed = np.empty_like(weights)
    changed[order] = np.sort(weights)
    return changed


def _field(training, g, f, teacher, current):
    model = training.model
    directory, inputs = model.inputs[g, f]
    receipt = read(directory.parent/'receipt.json')
    data = directory/'rows.npz'
    if (receipt['registration'] != training.d['registered'] or receipt['result'] != inputs
            or current['inputs'][f] != inputs or encoder.sha256(data) != receipt['products']['rows.npz']):
        raise ValueError('Changed joint training product for '+f)
    with np.load(data, allow_pickle=False) as rows:
        ids, painted, features = rows['indices'], rows['labels'], rows['original']
        examples, course = rows['examples'], rows['course']
    shape = tuple(MANIFEST['shape_yx'])
    if (ids.ndim != 1 or ids.dtype.kind not in 'iu' or len(np.unique(ids)) != len(ids)
            or np.any(ids < 0) or np.any(ids >= np.prod(shape)) or painted.dtype != bool
            or any(v.shape != ids.shape for v in (painted, examples, course))
            or examples.dtype != np.float64 or course.dtype != np.float64
            or not np.all(course[~painted] == 1) or not np.isfinite(features).all()):
        raise ValueError('Invalid original sample or native coordinates in '+f)
    refs = model.releases['examples']['fits'][g]
    painted_ref = model.releases['course']['fits'][g]['course']['weights'][f]
    scores = teacher.head.decision_function(teacher.scaler.transform(features))
    paired, summary = example_trial.paired_weights(scores, painted, int(f[1:])+model.d['seed_offset'])
    if (any(inputs['original'] != refs[a]['feature_hashes'][f] for a in ('linear', 'hard'))
            or refs['hard']['weights'][f] != {'unmarked': summary}
            or inputs['examples'] != digest({'unmarked': summary})
            or not np.array_equal(examples, paired['hard']) or inputs['course'] != digest(painted_ref)
            or painted_ref['painted']['candidate_sha256'] != _hash(course)
            or painted_ref['painted']['coordinates_sha256'] != _hash(ids, '<i8')):
        raise ValueError('Original teacher scores or course weights differ in '+f)

    unmarked = ~painted
    pixels, logits = ids[unmarked], scores[unmarked]
    y, x = np.unravel_index(pixels, shape)
    columns = (shape[1]+encoder.CORE-1)//encoder.CORE
    cores = (y//encoder.CORE)*columns + x//encoder.CORE
    occupied, sizes = np.unique(cores, return_counts=True)
    groups = dict(spatial=cores, ordered=np.repeat(occupied, sizes))
    parent = course * examples
    original = parent[unmarked]
    weights = {BASELINE: parent}
    for arm, partition in groups.items():
        changed = parent.copy()
        changed[unmarked] = _reassign(logits, pixels, partition, original)
        if (not np.array_equal(changed[painted], parent[painted])
                or not np.array_equal(np.sort(changed[unmarked]), np.sort(original))):
            raise ValueError('Assignment changed the original weight distribution')
        weights[arm] = changed

    # Measure both assignments on the *real* cores, including clipped edge cores.
    count = np.bincount(cores)
    def concentration(w):
        mass = np.bincount(cores, weights=w[unmarked])
        return float(np.abs(mass-count).sum()/(2*len(pixels)))
    record = dict(rows=len(ids), unmarked=len(pixels), painted=int(painted.sum()),
                  coordinates=_hash(ids, '<i8'), product=receipt['products']['rows.npz'],
                  receipt=digest(receipt), logits=summary['logits_digest'], inputs=inputs,
                  effective_unmarked=summary['effective_rows'], core_sizes=sizes.tolist(),
                  groups={k:_hash(v, '<i8') for k,v in groups.items()},
                  weights={k:_hash(w) for k,w in weights.items()},
                  concentration={k:concentration(w) for k,w in weights.items()},
                  weighted_mean_logit={k:float(np.average(logits, weights=w[unmarked])) for k,w in weights.items()})
    return weights, record


def prepare(training, g):
    """Return the two full float64 vectors and a paired training-only manipulation check.

    Inconsistent evidence raises. A valid assignment that fails to reduce concentration
    returns its measurements and passed=False so the controller can stop before fitting.
    """
    with threadpool_limits(limits=2, user_api='blas'):
        teacher, parent, source = _sources(training, g)
        fields = {}
        parts = {k:[] for k in (BASELINE, *ARMS)}
        for f in parent['train_fields']:
            values, fields[f] = _field(training, g, f, teacher, parent)
            for k in parts:
                parts[k].append(values[k])
    vectors = {k:np.concatenate(v) for k,v in parts.items()}
    hashes = {k:_hash(v) for k,v in vectors.items()}
    if hashes[BASELINE] != parent['weights']:
        raise ValueError('Concatenated starting weights differ from the active parent')
    def means(metric):
        return {k:float(np.mean([v[metric][k] for v in fields.values()])) for k in parts}
    concentration = means('concentration')
    reasons = []
    if len(set(hashes.values())) != len(hashes):
        reasons.append('Two assignments gave identical training weights.')
    for k in (BASELINE, 'ordered'):
        if concentration['spatial'] >= concentration[k]:
            reasons.append('Spatial weighting did not reduce mean core concentration against '+k+'.')
    record = dict(fold=g, train_fields=parent['train_fields'], coordinate_digest=parent['coordinate_digest'],
                  source=source, core_px=encoder.CORE, fields=fields, weights=hashes,
                  concentration=concentration, weighted_mean_logit=means('weighted_mean_logit'),
                  passed=not reasons, reasons=reasons)
    return {k:vectors[k] for k in ARMS}, record
