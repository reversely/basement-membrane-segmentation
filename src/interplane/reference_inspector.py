"""Explain a published native TEM pixel from sealed winner traces, without projection."""
from math import fsum
from numbers import Integral
from pathlib import Path
import re

import numpy as np

from nomad_harness import encoder, image_progress, methods
from nomad_harness.data import MANIFEST, MARKED, study_field
from nomad_harness.trial_control import digest, read, source

from . import reference_maps, reference_projection


def _registered(project, name):
    root, reg, release, identity = image_progress._release(project, name)
    design = reg['design']
    if (design.get('operator') != image_progress.REFERENCE
            or not re.fullmatch(r'[a-z0-9-]{1,64}', design.get('cycle',''))):
        raise PermissionError('Only a registered local-reference comparison has a winner trace')
    plan = read(project/'docs'/'progress'/'cycles'/design['cycle']/'plan.json')
    contract = plan['policy']['experiments']['references']
    if (design['operator'] != image_progress.REFERENCE or design['operator'] != contract['operator']
            or design['cycle'] != plan['id'] or design['proposal'] != name or contract['trial']!=name
            or design['branch'] != 'references' or design['search'] != 'all'
            or design['primary'] != contract['primary'] or design['primary'] != 'local'
            or 'nearest' not in design['arms'] or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', design['study'])):
        raise PermissionError('Outside the registered reference comparison')
    for module in (reference_projection, reference_maps):
        path = Path(module.__file__)
        if source(path) != reg['sources'][path.name]:
            raise ValueError('Reference projection or exclusion rule changed')
    return root, reg, release, identity


def _scores(project, root, reg, release, identity, field, truth, y, x):
    design = reg['design']
    arms = {}
    for label in ('overlap-nearest', 'overlap-local'):
        expected = image_progress.candidate_fields(design, release, label)[field]
        # Check prediction, evaluation and calibration receipts against the
        # completed ledger and the public result, including the file digest.
        path = image_progress._prediction_path(project, design['proposal'], root, design,
                                               release, identity, field, label)
        score = np.load(path, mmap_mode='r', allow_pickle=False)
        cutoff = release['results']['fields'][field]['thresholds'][label]
        if (score.dtype != np.float32 or score.shape != truth.shape
                or not np.isfinite(score).all() or not np.isfinite(cutoff)):
            raise ValueError('Expected a finite calibrated native prediction')
        selected = score >= cutoff
        counts = int(truth.sum()), int(selected.sum()), int(np.count_nonzero(selected & truth))
        if counts != tuple(expected[k] for k in ('painted','predicted','intersection')):
            raise ValueError('Selection differs from published native counts')
        arms[label] = dict(score=float(score[y,x]), cutoff=cutoff, selected=bool(selected[y,x]))
    return arms


def _banks(root, reg, results, identity, field, data_root):
    fold = MARKED[field]['group']
    design = reg['design']
    query = results['queries'][field]
    allowed = reference_maps.exclusion(reg['inputs'], fold, field, False)
    groups = {f:MARKED[f]['group'] for f in allowed}
    references = results['references'][fold]
    if (query['groups'] != groups or set(references) != set(allowed)
            or set(query['sources']) != set(allowed) or query['stride'] != encoder.CORE//2):
        raise ValueError('Unverified source membership or grid')
    bank_rows = image_progress.score_rows(root, identity, 'bank')
    banks, coordinates = {}, {}
    for f in allowed:
        # These are training fields of the QUERY fold. Looking up each bank
        # in its own held fold would invert the study's exclusion rule.
        receipt, _, directory = image_progress._receipt(root, design, identity, field, f, 'bank', bank_rows)
        public = references[f]
        path = directory/'bank.npz'
        if (receipt['result'] != public or digest(public) != query['sources'][f]
                or public['name'] != f or public['group'] != groups[f]
                or public['bank'] != receipt['products']['bank.npz']
                or path.is_symlink() or encoder.sha256(path) != public['bank']):
            raise ValueError('Reference bank differs from its published receipt')
        bank = reference_projection.load_bank(path)
        _, mask, pitch = study_field(f, data_root)
        if (bank.field != f or bank.shape != mask.shape or pitch != bank.pitch_nm
                or pitch != public['pitch_nm'] or pitch != MARKED[f]['image']['axis_j_step_nm']
                or public['rows'] != len(bank.indices) or public['painted'] != int(bank.labels.sum())
                or public['unmarked'] != int((~bank.labels).sum())):
            raise ValueError('Invalid source identity, calibration or prototype counts')

        # The original coordinate digest uses draw order. The bank stores
        # those same pixels in class/core order, so verify both separately.
        indices = methods.sample_indices(mask, 'study', int(f[1:])+design['seed_offset'])
        coordinates[f] = indices.tolist()
        labels = np.repeat(bank.labels, np.diff(bank.offsets))
        if (digest(coordinates[f]) != public['coordinates']
                or not np.array_equal(np.sort(indices), np.sort(bank.indices))
                or not np.array_equal(mask.ravel()[bank.indices], labels)):
            raise ValueError('Different reference drawing classes or sample membership')
        banks[f] = bank
    if (digest(coordinates) != reg['inputs'][fold]['coordinate_digest']
            or query['matched_pitch'] != [f for f in allowed if banks[f].pitch_nm == query['query_pitch_nm']]):
        raise ValueError('Different fold draw or same-pitch membership')
    return banks, groups


def inspect_pixel(project, name, field, y, x):
    """Return every signed nearest-reference term and both native operating decisions.

    Coordinates are zero-based (row, column). The local arm fuses whole-field
    ranks, so only the nearest score is an additive sum of the trace records.
    """
    if not isinstance(field, str) or field not in MARKED:
        raise PermissionError('Only released marked TEM fields can be inspected')
    shape = tuple(MANIFEST['shape_yx'])
    if any(isinstance(v, bool) or not isinstance(v, Integral) or not 0 <= v < n
           for v,n in zip((y,x), shape, strict=True)):
        raise ValueError('Pixel outside native acquisition')
    y, x = int(y), int(x)
    project = Path(project)
    root, reg, release, identity = _registered(project, name)
    design, results = reg['design'], release['results']
    image_progress.released_case(design, release, 'overlap-nearest')
    receipt, _, directory = image_progress.prediction_receipt(root, design, identity, field, 'nearest')
    query = results['queries'][field]
    trace = directory/'nearest.npz'
    if (receipt['result'] != query or query['trace'] != receipt['products']['nearest.npz']
            or trace.is_symlink() or encoder.sha256(trace) != query['trace']):
        raise ValueError('Published winner trace changed')
    data_root = Path(read(project/'.nomad'/design['study']/'config.json')['data_root'])
    _, truth, pitch = study_field(field, data_root)
    if (truth.shape != shape or query['query_pitch_nm'] != pitch
            or pitch != MARKED[field]['image']['axis_j_step_nm']):
        raise ValueError('Different native query calibration')
    arms = _scores(project, root, reg, release, identity, field, truth, y, x)
    banks, groups = _banks(root, reg, results, identity, field, data_root)
    records = reference_projection.trace_pixel(directory, banks, groups, shape, query['stride'], y, x)
    total = fsum(r['contribution'] for r in records)
    if not records or float(np.float32(total)) != arms['overlap-nearest']['score']:
        raise ValueError('Signed contributions differ from the stored nearest score')
    totals = {}
    for f, bank in banks.items():
        rows = [r for r in records if r['field'] == f]
        if {r['class'] for r in rows} != {'painted','unmarked'}:
            raise ValueError('Incomplete class evidence for '+f)
        totals[f] = dict(field=f, group=groups[f], pitch_nm=bank.pitch_nm, records=len(rows),
                         painted=fsum(r['contribution'] for r in rows if r['class'] == 'painted'),
                         unmarked=fsum(r['contribution'] for r in rows if r['class'] == 'unmarked'),
                         contribution=fsum(r['contribution'] for r in rows),
                         bank_sha256=results['references'][query['fold']][f]['bank'])
    return dict(trial=name, field=field, fold=query['fold'], y=y, x=x, shape=list(shape),
                pitch_nm=pitch, stride=query['stride'], core_size=encoder.CORE, registration=identity, trace_sha256=query['trace'],
                arms=arms, nearest_sum=total, totals=totals, contributions=records)
