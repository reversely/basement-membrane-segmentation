"""The actual development training drawings and fixed W+E sample coordinates."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy import ndimage
from scipy.spatial.distance import cdist

from nomad_harness.course_weights import paired_weights
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.geometry import thin
from nomad_harness.ledger import canonical, digest_bytes
from nomad_harness.methods import sample_indices


@pytest.fixture(scope='module')
def training():
    study = ROOT/'.nomad'/'inner01'/'config.json'
    if not study.exists():
        pytest.skip('Requires the audited inner01 training drawings')
    root = Path(json.loads(study.read_text())['data_root'])
    receipts = json.loads((ROOT/'artifacts'/'reports'/'inner01'/'inner-receipts.json').read_text())
    records = [r for k,r in receipts.items() if k.startswith('inner/T28/') and r['method']=='W+E']
    assert len(records) == 4
    rows = {}
    for r in records:
        for f in r['train_fields']:
            assert MARKED[f]['group'] not in ('T28', r['fold'])
            if f not in rows:
                _, mask, _ = study_field(f, root)
                seed = int(f[1:])
                rows[f] = mask, sample_indices(mask, 'study', seed), seed
        coordinates = {f:rows[f][1].tolist() for f in r['train_fields']}
        assert digest_bytes(canonical(coordinates).encode()) == r['coordinate_digest']
    return rows


def test_inverse_occupancy_and_matched_permutation(training):
    for mask, indices, seed in training.values():
        before = indices.copy()
        pair = paired_weights(mask, indices, seed)
        np.testing.assert_array_equal(before, indices)
        pos = mask.ravel()[indices]
        labels, _ = ndimage.label(mask, structure=np.ones((3, 3)))
        painted = np.column_stack(np.unravel_index(indices[pos], mask.shape))
        skeleton = thin(mask)
        sites = np.argwhere(skeleton)
        assignments = np.empty(pos.sum(), dtype=np.int64)
        groups = labels.ravel()[indices[pos]]
        for group in np.unique(groups):
            members = groups == group
            allowed = np.flatnonzero(labels[skeleton] == group)
            distances = cdist(painted[members], sites[allowed], 'sqeuclidean')
            assignments[members] = allowed[distances.argmin(axis=1)]
            del distances
        totals = np.bincount(assignments, weights=pair.candidate[pos])
        np.testing.assert_allclose(totals[totals > 0], pos.sum()/np.count_nonzero(totals))
        assert pair.summary['represented_sites'] == np.count_nonzero(totals)
        assert pair.summary['skeleton_sites'] == len(sites)
        assert pair.summary['assigned_sites_sha256'] == digest_bytes(sites[assignments].astype('<i8').tobytes())
        assert pair.summary['changed_rows'] > 0
        json.dumps(pair.summary, allow_nan=False)
        for w in (pair.candidate, pair.control):
            assert np.all(w[~pos] == 1)
            assert np.all(w > 0)
            assert np.isclose(w[pos].sum(), pos.sum(), rtol=1e-13)
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed, spawn_key=(0,))))
        np.testing.assert_array_equal(pair.control[pos], rng.permutation(pair.candidate[pos]))


def test_seed_changes_only_the_permutation(training):
    mask, indices, seed = next(iter(training.values()))
    a = paired_weights(mask, indices, seed)
    b = paired_weights(mask, indices, seed+1)
    np.testing.assert_array_equal(a.candidate, b.candidate)
    assert not np.array_equal(a.control, b.control)
    assert a.summary == paired_weights(mask, indices, seed).summary


def test_rejects_missing_class_and_duplicate_rows(training):
    mask, indices, seed = next(iter(training.values()))
    with pytest.raises(ValueError, match='both classes'):
        paired_weights(mask, indices[mask.ravel()[indices]], seed)
    with pytest.raises(ValueError, match='unique'):
        paired_weights(mask, np.r_[indices, indices[0]], seed)
