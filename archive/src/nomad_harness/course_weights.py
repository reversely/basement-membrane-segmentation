"""Matched weights for a single training field with square physical pixels."""
from dataclasses import dataclass
from hashlib import sha256

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from .geometry import thin


@dataclass(frozen=True)
class CourseWeights:
    candidate: np.ndarray
    control: np.ndarray
    summary: dict


def _hash(values, dtype):
    return sha256(np.ascontiguousarray(values, dtype=dtype).tobytes()).hexdigest()


def _nearest(sites, points):
    """Indices of nearest sites, breaking exact distance ties by input site order."""
    if not len(sites):
        raise ValueError('A sampled painted component has no reference skeleton')
    tree = cKDTree(sites)
    distances, indices = tree.query(points, k=2)
    selected = indices[:, 0].copy()
    for i in np.flatnonzero(distances[:, 0] == distances[:, 1]):
        # The tree can return any pair of equidistant sites. Resolve all of
        # them with integer arithmetic in the row-major order of the skeleton.
        delta = sites - points[i]
        selected[i] = np.argmin(np.einsum('ij,ij->i', delta, delta))
    return selected


def paired_weights(mask, indices, seed):
    """Weight existing sampled positives by inverse skeleton-site occupancy.

    Supply one boolean training drawing, its ordered flat indices and the
    field's sampling seed (including any draw offset). The control permutes
    the candidate's positive weights within this field using a child stream.
    A common physical pixel pitch cancels in all nearest-site comparisons.
    """
    mask, indices = np.asarray(mask), np.asarray(indices)
    if mask.ndim != 2 or mask.dtype != np.bool_:
        raise ValueError('Expected one binary training drawing')
    if (indices.ndim != 1 or indices.dtype.kind not in 'iu' or not len(indices)
            or indices.min() < 0 or indices.max() >= mask.size or len(np.unique(indices)) != len(indices)):
        raise ValueError('Expected unique in-bounds flat training coordinates')
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError('Expected a nonnegative field seed')
    positive = mask.ravel()[indices]
    count = int(positive.sum())
    if count == 0 or count == len(indices):
        raise ValueError('The training sample must contain both classes')
    labels, components = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
    skeleton = thin(mask)
    sites = np.argwhere(skeleton)
    site_components = labels[skeleton]
    points = np.column_stack(np.unravel_index(indices[positive], mask.shape))
    groups = labels.ravel()[indices[positive]]
    mapped = np.empty(count, dtype=np.int64)
    for group in np.unique(groups):
        rows = groups == group
        available = np.flatnonzero(site_components == group)
        mapped[rows] = available[_nearest(sites[available], points[rows])]
    occupancy = np.bincount(mapped, minlength=len(sites))
    represented = int(np.count_nonzero(occupancy))
    candidate = np.ones(len(indices), dtype=np.float64)
    candidate[positive] = (count / represented) / occupancy[mapped]
    child, = np.random.SeedSequence(int(seed)).spawn(1)
    generator = np.random.Generator(np.random.PCG64(child))
    control = np.ones_like(candidate)
    control[positive] = generator.permutation(candidate[positive])
    candidate.setflags(write=False)
    control.setflags(write=False)
    summary = dict(
        shape=list(mask.shape), seed=int(seed), generator='PCG64', spawn_key=list(child.spawn_key),
        samples=len(indices), positive_rows=count, unmarked_rows=len(indices)-count,
        components=int(components), sampled_components=len(np.unique(groups)),
        skeleton_sites=len(sites), represented_sites=represented,
        unrepresented_fraction=1-represented/len(sites), maximum_occupancy=int(occupancy.max()),
        minimum_weight=float(candidate[positive].min()), maximum_weight=float(candidate[positive].max()),
        positive_mass=float(candidate[positive].sum()), control_positive_mass=float(control[positive].sum()),
        effective_positives=float(count**2 / np.dot(candidate[positive], candidate[positive])),
        changed_rows=int(np.count_nonzero(candidate != control)),
        drawing_sha256=_hash(mask, np.uint8), coordinates_sha256=_hash(indices, '<i8'),
        assigned_sites_sha256=_hash(sites[mapped], '<i8'), candidate_sha256=_hash(candidate, '<f8'),
        control_sha256=_hash(control, '<f8'))
    return CourseWeights(candidate=candidate, control=control, summary=summary)
