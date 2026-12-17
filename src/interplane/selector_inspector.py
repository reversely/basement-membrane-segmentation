"""Inspect the released, censored TEM ranking panel in native image coordinates."""
from pathlib import Path

import numpy as np

from nomad_harness import data, image_progress
from nomad_harness.trial_control import digest, read, source
from . import context_ranking as ranking, selector_assessment as assessment, selector_design as design
from .paths import locations


def _panel(project, name, field):
    root, reg, release, identity = image_progress._release(project, name)
    d, results = reg['design'], release['results']
    if (d['operator'] != design.OPERATOR or d['proposal'] != name or d['branch'] != design.BRANCH
            or d['search'] != 'all' or d['primary'] != 'late' or d['arms'] != list(ranking.ARMS)
            or d['controls'] != list(ranking.ARMS[:-1])):
        raise PermissionError('This comparison has no public TEM ranking windows')
    inputs, predictions, samples = reg['inputs'], results['predictions'], results['samples']
    if field not in inputs or field not in predictions:
        raise ValueError('Unknown acquisition in this ranking panel')
    if (set(inputs) != set(data.MANIFEST['fields']) or set(predictions) != set(inputs)
            or set(samples) != set(data.MARKED) or reg['manifest'] != digest(data.MANIFEST)
            or results['seal'] != digest(predictions)):
        raise ValueError('Incomplete or changed ranking lock')
    public = project/'docs/progress/experiments'/name
    if (d != read(public/'design.json') or source(public/'protocol.md') != reg['protocol']
            or digest(read(project/'docs/progress/microscopy-interplane.json')) != d['receipt']):
        raise ValueError('The acquisition release or registered method changed')
    for module in (data, ranking, assessment):
        path = Path(module.__file__).resolve()
        if source(path) != reg['sources'][path.relative_to(data.ROOT).as_posix()]:
            raise ValueError('Changed ranking or native measurement code')
    return root, reg, release, identity


def _verified_maps(root, reg, identity, results, field):
    """Verify the entire reveal barrier. Only open score planes for the requested field."""
    predictions, samples = results['predictions'], results['samples']
    design_record = reg['design']
    products = {arm+'.npy' for arm in ranking.ARMS}
    directory = None
    hashes = {}
    for phase, panel in (('predict', predictions), ('evaluate', samples)):
        rows = image_progress.score_rows(root, identity, phase)
        expected = {(data.MANIFEST['fields'][f]['group'], f) for f in panel}
        if len(rows) != len(expected) or {r[1:3] for r in rows} != expected:
            raise PermissionError('Incomplete ranking or native evaluation receipts')
        for fold, f in sorted(expected):
            receipt, sha, folder = image_progress._fold_receipt(
                root, design_record, identity, fold, f, phase, rows)
            if folder.resolve() != folder:
                raise ValueError('Redirected ranking artifacts')
            if f == field:
                hashes[phase] = sha
            if phase == 'evaluate':
                evaluation = dict(seal=results['seal'], observations=samples[f])
                if receipt['result'] != evaluation or receipt['products']:
                    raise ValueError('Unbound native observations')
                continue
            packet, record = predictions[f], reg['inputs'][f]
            if (receipt['result'] != packet or receipt['products'] != packet['products']
                    or set(packet['products']) != products or packet['input'] != digest(record)
                    or packet['model'] != digest(reg['models']['folds'][fold])
                    or packet['field'] != f or record['request']['field'] != f
                    or packet['fold'] != fold or record['request']['fold'] != fold):
                raise ValueError('Unbound ranking packet')
            if f == field:
                directory = folder
    packet = predictions[field]
    maps = {}
    for arm in ranking.ARMS:
        path = directory/(arm+'.npy')
        if path.resolve(strict=True) != path or image_progress.sha256(path) != packet['products'][path.name]:
            raise ValueError('Changed native ranking scores')
        maps[arm] = np.load(path, mmap_mode='r', allow_pickle=False)
    if ranking.rank(packet['sites'], reg['inputs'][field], maps) != packet['rankings']:
        raise ValueError('Stored scores no longer reproduce the ranking')
    return hashes


def _position(rank, key):
    cutoff_tie = len(rank['above']) + len(rank['at']) > len(rank['selected'])
    return dict(rank=rank['order'].index(key)+1, selected=key in rank['selected'],
                **rank['scores'][key], tie=next((b for b in rank['ties'] if key in b), []),
                at_cutoff=key in rank['at'], cutoff_tie=cutoff_tie)


def _window(site, record, rankings, observations, raw, drawing):
    """Return source pixels including the withheld band, never the interpolated model input."""
    key = ranking.key(site)
    request = record['request']
    stations = np.asarray(request['stations'])
    x, y, radius = site['x'], site['y'], site['radius']
    px, py = request['pitch']
    rows = y + np.rint(stations/py).astype(int)
    left, right = x-radius, x+radius
    top, bottom = int(rows.min()), int(rows.max())
    if (rows.tolist() != site['rows'] or not 0 <= top <= y <= bottom < raw.shape[0]
            or not 0 <= left <= x <= right < raw.shape[1]):
        raise ValueError('Out-of-field or miscalibrated window')
    visible = rows[site['stations']].tolist()
    withheld = [r for r in record['footprint']['withheld'] if top <= r <= bottom]
    # Exact geometry of selector_assessment.sample, including distinct native
    # rows and inclusive endpoints. Unmarked fields never supply a mask.
    offsets = np.arange(-radius, radius+1)
    cols = x + offsets[np.abs(offsets*px) <= 200]
    target = dict(rows=np.unique(rows[np.abs(stations) <= 20]).tolist(),
                  columns=[int(cols[0]), int(cols[-1])])
    if not set(target['rows']) <= set(withheld) or set(visible).intersection(withheld):
        raise ValueError('Target and visible context disagree')
    sample = observations[key] if observations is not None else None
    if sample is not None and (sample['origin'] != [x, y] or any(sample[k] != v for k, v in target.items())):
        raise ValueError('Window disagrees with the scored target')
    crop = np.s_[top:bottom+1, left:right+1]
    return dict(id=key, origin=[x, y], radius=radius, crop_origin=[left, top],
                pixels=raw[crop].tolist(), marks=drawing[crop].tolist() if drawing is not None else None,
                withheld=withheld, visible=visible, target=target, sample=sample,
                arms={a:_position(rankings[a], key) for a in ranking.ARMS})


def windows(project, name, field):
    """Return the full W-eligible field in frozen W order, only after a verified local release."""
    if not isinstance(field, str) or field not in data.MANIFEST['fields']:
        raise ValueError('Unknown TEM acquisition')
    root, reg, release, identity = _panel(Path(project).resolve(), name, field)
    results = release['results']
    hashes = _verified_maps(root, reg, identity, results, field)
    summary = assessment.summarize(results['predictions'], results['samples'])
    if summary != results['summary'] or summary['prediction_met'] != results['prediction_met']:
        raise ValueError('Published availability or cutoff tie bounds changed')
    record, packet = reg['inputs'][field], results['predictions'][field]
    request, footprint = record['request'], record['footprint']
    if sorted(s['y'] for s in packet['sites']) != footprint['centres']:
        raise ValueError('Expected one eligible window per registered band')
    observations = results['samples'].get(field)
    if observations is not None and assessment.reveal(record, packet) != observations:
        raise ValueError('Different native drawing or measured review slots')
    raw, drawing, pitch = data.study_field(field, locations()['data'])
    height, width = raw.shape
    key = data.MANIFEST['fields'][field]['image']['sha256_uint8_c_order']
    if (request['array'] != f'{key}-{width}x{height}-1' or request['shape'] != [height, width]
            or request['pitch'] != [pitch, pitch] or (drawing is None) != (observations is None)):
        raise ValueError('Different native image, drawing coverage or calibration')
    rankings = packet['rankings']
    items = [_window(s, record, rankings, observations, raw, drawing) for s in packet['sites']]
    return dict(trial=name, registration=identity, result=release['result_digest'], seal=results['seal'],
                receipts=hashes, field=field, group=request['fold'], pitch_nm=request['pitch'],
                shape=request['shape'], scored=observations is not None, stations_nm=request['stations'],
                rankings=rankings, summary=summary['fields'].get(field), windows=items)
