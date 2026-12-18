"""Read one released schedule, native grid and trained operating point."""
from nomad_harness import image_progress as images
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest, sha256

from . import paired_assessment as assessment, paired_design, paired_scoring as scoring


def _request(reg, field, label, policy):
    """Only registered physical maps can be rendered. C and balanced are score averages."""
    d = reg['design']
    if (d['operator'] != paired_design.KIND or d['branch'] != 'pairing' or d['search'] != 'all'
            or d['primary'] != assessment.PRIMARY or d['arms'] != list(scoring.ARMS)
            or field not in MARKED or policy not in ('deployed', 'matched')
            or not isinstance(label, str)):
        raise PermissionError('Field, policy or design outside the paired comparison')
    parts = label.split('-', 2)
    if (len(parts) != 3 or parts[0] not in assessment.PAIRS or parts[1] not in GRIDS
            or parts[2] not in scoring.ARMS):
        raise PermissionError('Expected a registered schedule pair, grid and map')
    plan = reg['pairing']
    if (set(reg['schedules']) != set(assessment.PAIRS) or plan['source'] != reg['parent']
            or plan['anchor'] != 'u' or set(plan['heads']) != set(scoring.SINGLES)
            or plan['blends'] != {k:list(v) for k,v in scoring.BLENDS.items()}):
        raise ValueError('Changed paired scoring plan')
    return tuple(parts)


def _ledger(root, identity):
    """Check coverage of the complete comparison before reading any prediction product."""
    blocks = [(g,p) for g in GROUPS for p in assessment.PAIRS]
    predictions = [(v['group'], p+'-'+f) for p in assessment.PAIRS for f,v in MARKED.items()]
    expected = {
        'fit': {(g,p+'-'+k) for g,p in blocks for k in scoring.SINGLES},
        'calibrate': set(blocks),
        'predict': set(predictions),
        'evaluate': {(g,method+'-'+grid) for g,method in predictions for grid in GRIDS},
    }
    stages = {}
    for phase, keys in expected.items():
        rows = images.score_rows(root, identity, phase)
        if len(rows) != len(keys) or {r[1:3] for r in rows} != keys:
            raise PermissionError('Incomplete paired comparison')
        stages[phase] = rows
    return stages


def _calibration(reg, trained, pair, fold, job):
    receipt, _ = job('calibrate', pair)
    cal = trained['calibration']
    scoring._check(cal)
    train = sorted(f for f,v in MARKED.items() if v['group'] != fold)
    test = sorted(f for f,v in MARKED.items() if v['group'] == fold)
    seeds = reg['schedules'][pair]
    if (receipt['result'] != cal or cal['pair'] != pair or cal['fold'] != fold
            or cal['seeds'] != seeds or cal['anchor'] != reg['pairing']['anchor']
            or sorted(cal['training_features']) != train or set(trained['fits']) != set(scoring.SINGLES)):
        raise ValueError('Different fold, calibration or training fields')
    for k in scoring.SINGLES:
        spec = reg['pairing']['heads'][k]
        expected = reg['expected'][fold][pair][spec['schedule']]
        fit = trained['fits'][k]
        receipt, directory = job('fit', pair+'-'+k)
        if (receipt['result'] != fit or digest(fit) != cal['heads'][k] or fit['fold'] != fold
                or fit['registration'] != reg['parent'] or fit['arm'] != spec['arm']
                or spec['schedule'] != k[1] or fit['seed'] != seeds[spec['schedule']]
                or any(fit[key] != value for key,value in expected.items())
                or fit['train_fields'] != train or fit['validation_fields'] != test
                or cal['arms'][k]['fitted_state_hash'] != fit['fitted_state_hash']):
            raise ValueError('Classifier differs from the registered training schedule')
        for filename, key in (('state.npz','fitted_state_hash'), ('wire.npz','wire')):
            path = directory/filename
            if path.resolve(strict=True) != path or not sha256(path) == receipt['products'][filename] == fit[key]:
                raise ValueError('Changed paired classifier artifact')
    return cal


def prediction(root, registration, record, identity, field, label, policy):
    """After images._release, return inputs to trial_overlay's whole-field count check."""
    pair, grid, arm = _request(registration, field, label, policy)
    d, r = registration['design'], record['results']
    if (d['proposal'] != root.name or identity != digest(registration) or record['registration'] != identity
            or r['seal'] != digest(r['predictions'])
            or any(set(r[k]) != set(assessment.PAIRS) for k in ('observations','predictions','training'))):
        raise ValueError('Unbound paired result or changed panel seal')
    for p in assessment.PAIRS:
        if (set(r['training'][p]) != set(GROUPS) or set(r['predictions'][p]) != set(MARKED)
                or set(r['observations'][p]) != set(MARKED)):
            raise PermissionError('Incomplete schedule pair')
        for f, rows in r['observations'][p].items():
            if set(rows) != set(GRIDS) or any(v['prediction'] != r['predictions'][p][f] for v in rows.values()):
                raise ValueError('Unsealed held field or grid')
    stages = _ledger(root, identity)

    def job(phase, method):
        receipt, _, directory = images._receipt(root, d, identity, field, method, phase, stages[phase])
        if directory.resolve() != directory:
            raise ValueError('Redirected paired artifacts')
        return receipt, directory

    fold = MARKED[field]['group']
    cal = _calibration(registration, r['training'][pair][fold], pair, fold, job)
    method = pair+'-'+field
    receipt, directory = job('predict', method)
    pred = receipt['result']
    scoring._check(pred)
    if (pred['role'] != 'evaluation' or pred['field'] != field or pred['calibration'] != digest(cal)
            or pred['receipt'] != r['predictions'][pair][field]
            or any(pred[k] != cal[k] for k in ('pair','fold','heads','seeds'))
            or any(pred['arms'][a][k] != v for a,settings in cal['arms'].items() for k,v in settings.items())):
        raise ValueError('Prediction disconnected from its training fold')
    for a, values in pred['arms'].items():
        for g in GRIDS:
            key = g+'-'+a
            if (receipt['products'][key+'.npy'] != values['maps'][g]
                    or receipt['products'][key+'.proposals.json'] != values['proposals'][g]):
                raise ValueError('Different score plane or proposal product')

    observations = r['observations'][pair][field]
    # Reconstruct the prediction digest from both grid observations, including
    # the exact calibrated thresholds and matched training recall residuals.
    assessment._prediction(pair, field, observations)
    row = observations[grid]
    evaluation, archive = job('evaluate', method+'-'+grid)
    details = archive/'details.json.gz'
    measured = row['arms'][arm]
    published = r['summary']['pairs'][pair][grid]['fields'][field]['arms'][arm]
    if (evaluation['result'] != dict(seal=r['seal'], measurement=row)
            or details.resolve(strict=True) != details
            or not sha256(details) == evaluation['products']['details.json.gz'] == row['details']
            or published != assessment._scores(measured,field)):
        raise ValueError('Published scores differ from the sealed native evaluation')

    # Verify just the requested map and its operands, including the bitwise
    # equality of a blend with the mean of the two native logit maps.
    members = scoring.BLENDS.get(arm, (arm,))
    blends = {arm:members} if arm in scoring.BLENDS else {}
    score = scoring._open_maps(pred, grid, directory, members, blends)[arm]
    point = measured['matched'] if policy == 'matched' else measured
    return score, point['threshold'], {field:point['whole']}
