"""Measure missed runs on audited drawing chains without proposing a correction.

An internal run has two distinct recovered pixels immediately bracketing
it on one marked chain. These bounds are observations on the drawing. They
do not establish two anatomical tips or a break in the predicted skeleton.
The caller authenticates the frozen projection and training cutoff, and
retains independent training and evaluation receipts.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from statistics import mean

import numpy as np

from nomad_harness import course_trial, geometry, metrics
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest


def _sha(array):
    return sha256(np.ascontiguousarray(array)).hexdigest()


@dataclass(frozen=True, eq=False)
class Reference:
    field: str
    pitch_nm: float
    truth: np.ndarray
    skeleton: np.ndarray
    paths: tuple
    untraced: np.ndarray


def reference(field: str, data_root: Path) -> Reference:
    """Verify a genuine source once and reuse its exact chain order across grids."""
    if field not in MARKED:
        raise ValueError('A registered TEM drawing is required')
    _, truth, pitch = study_field(field, Path(data_root))
    if not isfinite(pitch) or pitch <= 0 or pitch != MARKED[field]['image']['axis_j_step_nm']:
        raise ValueError('The registered omission measurement requires equal native pitches')
    skeleton = geometry.thin(truth)
    untraced = skeleton.copy()
    paths = []
    for path in geometry.chains(skeleton):
        coords = path.astype('<i4')
        untraced[tuple(coords.T)] = False
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1)*pitch
        weights = (np.r_[0,steps]+np.r_[steps,0])/2
        coords.flags.writeable = weights.flags.writeable = False
        paths.append((coords, weights))
    if not paths:
        raise ValueError('No measurable reference chains')
    truth.flags.writeable = skeleton.flags.writeable = untraced.flags.writeable = False
    return Reference(field, pitch, truth, skeleton, tuple(paths), untraced)


def _span(coords, weights, recovered, start, stop, drawing):
    """The half-open interval [start,stop) indexes only missing samples."""
    before = coords[start-1].tolist() if start else None
    after = coords[stop].tolist() if stop < len(coords) else None
    if ((start and not recovered[start-1]) or (after is not None and not recovered[stop])
            or recovered[start:stop].any() or start >= stop):
        raise ValueError('A missing run must be maximal on its own chain')
    if before is None and after is None:
        kind, reason = 'whole', 'Entire chain missed'
    elif before is None:
        kind, reason = 'terminal', 'No recovered sample before the run'
    elif after is None:
        kind, reason = 'terminal', 'No recovered sample after the run'
    elif before == after:
        kind, reason = 'coincident', 'Both bounds occupy the same pixel'
    else:
        kind, reason = 'internal', None

    # Preserve the exact forward summation order used by longest_missed.
    length = 0.
    for weight in weights[start:stop]:
        length += weight
    row = dict(start=start, stop=stop, first=coords[start].tolist(), last=coords[stop-1].tolist(),
               before=before, after=after, kind=kind, reason=reason, length_nm=float(length))
    if kind == 'internal':
        # Two different paths with matching endpoint pairs can enclose different
        # marked spans. Bind every intervening coordinate in a canonical direction.
        segment = coords[start-1:stop+1]
        if before > after:
            segment = segment[::-1]
        row['span_id'] = digest(dict(drawing=drawing, coordinates=_sha(segment)))
    return row


def _chain(index, coords, weights, mask, drawing):
    recovered = mask[tuple(coords.T)]
    # Detect changes between recovered and missed samples. Chain ends remain
    # unbounded and must never be joined to another chain across a junction.
    changes = (np.flatnonzero(recovered[1:] != recovered[:-1])+1).tolist()
    bounds = [0,*changes,len(coords)]
    spans = [_span(coords, weights, recovered, lo, hi, drawing)
             for lo,hi in zip(bounds, bounds[1:]) if not recovered[lo]]
    missed = int(np.count_nonzero(~recovered))
    if sum(v['stop']-v['start'] for v in spans) != missed:
        raise ValueError('Missed chain samples were dropped or counted twice')
    return dict(index=index, coordinates_sha256=_sha(coords), samples=len(coords),
                first=coords[0].tolist(), last=coords[-1].tolist(), missed=missed,
                longest_nm=max((v['length_nm'] for v in spans), default=0.), spans=spans)


def measure(score: np.ndarray, threshold: float, reference: Reference, *,
            fold: str, grid: str, role: str, source: dict) -> dict:
    """Count every run on a frozen native logit map. No length filter is applied.

    The controller supplies a JSON provenance record identifying the model,
    projection and calibration. Evaluation coordinates must stay in that role.
    Coordinates are [row, column], chain indices start at zero, and chain
    hashes cover tightly packed signed little-endian int32 coordinate pairs.
    """
    field, truth, pitch = reference.field, reference.truth, reference.pitch_nm
    entry = MARKED[field]
    if (fold not in GROUPS or grid not in GRIDS or role not in ('training','evaluation')
            or (entry['group'] == fold) != (role == 'evaluation')):
        raise ValueError('The field is outside the declared partition')
    if (not isinstance(source, dict) or not source
            or any(k in source and source[k] != v for k,v in
                   dict(field=field, fold=fold, grid=grid, role=role).items())):
        raise ValueError('Missing or mismatched projection identity')
    if (not isinstance(score, np.ndarray) or score.dtype != np.float32 or score.shape != truth.shape
            or not np.isfinite(score).all() or np.ptp(score) == 0
            or isinstance(threshold, (bool,np.bool_))
            or not isinstance(threshold, (float,int,np.floating,np.integer)) or not isfinite(threshold)):
        raise ValueError('Expected calibrated native float32 scores and a finite cutoff')
    threshold = float(threshold)
    mask = score >= threshold
    drawing = entry['drawing']['sha256_uint8_c_order']
    chains = [_chain(i,coords,weights,mask,drawing) for i,(coords,weights) in enumerate(reference.paths)]
    omission = mean(row['longest_nm'] for row in chains)
    if omission != course_trial.longest_missed(mask, truth, pitch):
        raise ValueError('Chain records do not reproduce the registered longest omission')
    counts = dict(internal=0, terminal=0, whole=0, coincident=0)
    distinct = set()
    for row in chains:
        for gap in row['spans']:
            counts[gap['kind']] += 1
            if gap['kind'] == 'internal':
                distinct.add(gap['span_id'])
    report = dict(field=field, group=entry['group'], fold=fold, grid=grid, role=role,
                  source=json.loads(json.dumps(source, allow_nan=False)),
                  pitch_nm=pitch, shape=list(truth.shape), threshold=threshold,
                  image_sha256=entry['image']['sha256_uint8_c_order'], drawing_sha256=drawing,
                  truth_sha256=_sha(truth), skeleton_sha256=_sha(reference.skeleton),
                  score_sha256=_sha(score), mask_sha256=_sha(mask), metrics=metrics.binary_metrics(mask, truth),
                  skeleton_pixels=int(reference.skeleton.sum()),
                  outside_chains=int(reference.untraced.sum()),
                  missed_outside_chains=int(np.count_nonzero(reference.untraced & ~mask)),
                  chain_count=len(chains), chains=chains, counts=counts,
                  internal_count=counts['internal'], distinct_bounded_spans=len(distinct),
                  longest_missed_nm=omission)
    return dict(report, receipt=digest(report))
