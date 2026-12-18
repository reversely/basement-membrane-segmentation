"""Use genuine released inputs. Keep complete score rasters behind publication."""
from pathlib import Path

import numpy as np
import pytest
from scipy import ndimage as ndi

from interplane import axis_gate as gate, evidence_design
from nomad_harness import matrix_trial
from nomad_harness.data import MARKED, ROOT, _read_array
from nomad_harness.five_trial import key
from nomad_harness.trial_control import PRIVATE, PUBLIC, read, sha256


SOURCE = 'five-axis-exchange'


def test_registered_shift_streams():
    if not (PUBLIC/SOURCE/'results.json').is_file():
        pytest.skip('Requires the released orientation panel')
    streams = set()
    h, w = gate.SHAPE
    for field in sorted(MARKED):
        shifts = gate.offsets(field)
        assert shifts == gate.offsets(field)
        assert len(shifts) == len(set(shifts)) == 999
        assert all(0 <= y < h and 0 <= x < w and (y or x) for y, x in shifts)
        streams.add(shifts)
    assert len(streams) == len(MARKED)


@pytest.fixture(scope='module')
def native():
    if not (PUBLIC/SOURCE/'results.json').is_file():
        pytest.skip('Requires the released orientation panel')
    reg, _ = evidence_design.parent(SOURCE)
    config = ROOT/'.nomad'/reg['design']['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the local acquisition archive')
    root = Path(read(config)['data_root'])
    field = min(MARKED)
    spec = MARKED[field]['image']
    if not (root/spec['path']).is_file():
        pytest.skip('Requires the original clean acquisition')
    image = _read_array(root, spec, gate.SHAPE)
    prepared = gate.prepare(image)
    assert prepared.field == field
    return image, prepared


def _locations(prepared):
    for stratum in (prepared.coherent, prepared.supported & ~prepared.coherent):
        ids = np.flatnonzero(stratum)
        assert len(ids)
        for i in ids[::max(1, len(ids)//16)]:
            yield divmod(int(i), gate.SHAPE[1])


def test_clean_tangent_matches_patch_eigenvectors(native):
    image, p = native
    assert gate.RADIUS == 16
    assert p.supported.sum() == p.supported[16:-16, 16:-16].sum()
    np.testing.assert_array_equal(p.coherent, p.supported & (p.coherence >= 0.5))
    # Direct integration of gradient outer products on real 33 x 33 windows.
    kernel = np.exp(-np.arange(-12, 13, dtype=np.float64)**2 / 18)
    weights = np.outer(kernel, kernel).ravel()
    for y, x in _locations(p):
        patch = image[y-16:y+17, x-16:x+17].astype(np.float64)
        gradients = np.stack([ndi.gaussian_filter(patch, 1, order=order, radius=4)[4:-4, 4:-4].ravel()
                              for order in ((1, 0), (0, 1))])
        tensor = (gradients * weights) @ gradients.T
        values, vectors = np.linalg.eigh(tensor)
        assert p.coherence[y, x] == pytest.approx((values[1]-values[0])/values.sum(), abs=1e-12)
        tangent = np.array([p.dy[y, x], p.dx[y, x]])
        assert abs(tangent @ vectors[:, 0]) == pytest.approx(1., abs=1e-12)


def _bilinear_average(score, p, y, x):
    samples = []
    for step in (-2, 2, -4, 4):
        row, col = y+step*p.dy[y, x], x+step*p.dx[y, x]
        i, j = int(row), int(col)
        assert not (i <= y <= i+1 and j <= x <= j+1)
        block = score[i:i+2, j:j+2].astype(np.float64)
        samples.append([i+1-row, row-i] @ block @ [j+1-col, col-j])
    return sum(samples)/4


def test_published_preference_and_destination_mask(native):
    if not (PUBLIC/'five-axis-gate'/'results.json').is_file() or not (PRIVATE/SOURCE/'ledger.sqlite').is_file():
        pytest.skip('Requires the published tangent study and its original aligned score maps')
    evidence_design.parent('five-axis-gate')
    _, p = native
    field, grid = p.field, 'overlap'
    directory, packet = matrix_trial.committed(SOURCE, {'predict'})['predict', MARKED[field]['group'], field]
    assert packet['field'] == field
    scores = []
    for arm in ('acquired', 'transpose', 'mean'):
        path = directory/(key(arm, grid)+'.npy')
        assert sha256(path) == packet['products'][grid]['arms'][arm]['map']
        scores.append(np.load(path, allow_pickle=False, mmap_mode='r'))
    acquired, transpose, mean = scores
    np.testing.assert_array_equal(mean, (acquired+transpose)/2)
    choice = gate.choose(p, acquired, transpose)
    counts = p.counts(choice)
    assert counts['unsupported'] == counts['border']+counts['undirected']
    assert counts['weak']+counts['coherent'] == counts['supported'] == choice.size-counts['unsupported']
    assert counts['tied'] == counts['weak_tied']+counts['coherent_tied']
    assert counts['coherent'] == sum(counts['coherent_'+k] for k in ('acquired', 'transpose', 'tied'))
    for y, x in _locations(p):
        a, t = (_bilinear_average(score, p, y, x) for score in (acquired, transpose))
        assert choice[y, x] == np.sign(a-t)
    shifts = gate.offsets(field)
    for offset in ((0, 0), shifts[0], shifts[-1]):
        actual = gate.apply(*scores, choice, p.coherent, offset)
        assert actual.dtype == np.float32
        # Independently invert the translation in row strips. Only preferences move.
        dy, dx = offset
        h, w = gate.SHAPE
        cols = (np.arange(w)-dx) % w
        for start in range(0, h, 64):
            rows = np.arange(start, min(h, start+64))
            src = choice[np.ix_((rows-dy) % h, cols)]
            valid = p.coherent[rows]
            expected = np.where(valid & (src == 1), acquired[rows],
                                np.where(valid & (src == -1), transpose[rows], mean[rows]))
            np.testing.assert_array_equal(actual[rows], expected)
