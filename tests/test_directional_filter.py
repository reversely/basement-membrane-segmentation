"""Implementation checks on released middle-block scores. No drawings or evaluation outcomes."""
from contextlib import closing
import json
import math
from pathlib import Path
import sqlite3

import numpy as np
import pytest
from scipy import ndimage as ndi
from scipy.integrate import quad_vec

from nomad_harness import directional_filter as kernel, proposals, smoothing
from nomad_harness.data import MANIFEST, ROOT, _read_array
from nomad_harness.encoder import sha256
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


RELEASE = 'encoder-depth-repeat'


def _field(field):
    private, public = PRIVATE/RELEASE, PUBLIC/RELEASE
    ledger = private/'ledger.sqlite'
    config = ROOT/'.nomad'/'inner01'/'config.json'
    if not (ledger.is_file() and config.is_file() and (public/'results.json').is_file()):
        pytest.skip('Requires the released encoder-depth-repeat score objects and original clean inputs')
    with closing(sqlite3.connect(ledger.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        assert db.execute('SELECT id,state FROM study').fetchone() == (RELEASE, 'complete')
        key, attempt, identity, recorded = db.execute(
            "SELECT key,attempt,artifact_hash,receipt FROM jobs WHERE phase='predict' AND state='committed' "
            "AND method=?", ('middle-'+field,)).fetchone()
    directory = private/'work'/key/str(attempt)
    receipt = read(directory/'receipt.json')
    assert receipt == json.loads(recorded) and sha256(directory/'receipt.json') == identity
    assert receipt['registration'] == digest(read(public/'registration.json'))
    assert receipt['key'] == key and receipt['result']['field'] == field
    path = directory/'artifacts'/'score.npy'
    assert sha256(path) == receipt['products']['score.npy'] == receipt['result']['score_hash']
    spec = MANIFEST['fields'][field]['image']
    image = _read_array(Path(read(config)['data_root']), spec, tuple(MANIFEST['shape_yx']))
    score = np.load(path, allow_pickle=False)
    assert score.shape == image.shape and spec['axis_i_step_nm'] == spec['axis_j_step_nm']
    return image, score, spec['axis_i_step_nm'], int(field[1:])


@pytest.fixture(scope='module', params=('T05', 'T11', 'T17'))
def crop(request):
    image, score, pitch, seed = _field(request.param)
    # Use the same central physical scene in each pair of clean and score arrays.
    y, x = np.array(image.shape)//2
    half = min(image.shape)//8
    window = np.s_[y-half:y+half, x-half:x+half]
    return image[window], score[window], pitch, seed


def _centre(confidence):
    active = np.argwhere(confidence > 0)
    assert len(active) and len(active) < confidence.size
    return tuple(active[len(active)//2])


def _bilinear(plane, point):
    r, c = np.floor(point).astype(int)
    dr, dc = point - (r, c)
    return ((1-dr)*((1-dc)*plane[r,c]+dc*plane[r,c+1])
            + dr*((1-dc)*plane[r+1,c]+dc*plane[r+1,c+1]))


def _angular(planes, point, radius):
    """Independent adaptive quadrature on the bilinearly interpolated source pixels."""
    def sample(t):
        xy = point+radius*np.array([math.sin(t), math.cos(t)])
        return np.array([_bilinear(plane, xy) for plane in planes])
    crossing = np.arccos(np.arange(-math.floor(radius), math.floor(radius)+1)/radius)
    cuts = np.unique(np.r_[crossing, 2*np.pi-crossing, (crossing+np.pi/2)%(2*np.pi),
                           (np.pi/2-crossing)%(2*np.pi)])
    return quad_vec(sample, 0, 2*np.pi, points=cuts)[0]/(2*np.pi)


def test_tensor_minor_axis_and_permuted_angles_preserve_confidence(crop):
    image, _, pitch, seed = crop
    geometry = kernel.prepare(image, pitch, seed=seed)
    rr, rc, cc = proposals.tensor_components(image, pitch)
    tensor = np.stack((rr, rc, rc, cc), axis=-1).reshape(*image.shape, 2, 2)
    eigen, bases = np.linalg.eigh(tensor)
    low, high = eigen[..., 0], eigen[..., 1]
    trusted = high > 4*low
    assert np.array_equal(geometry.confidence > 0, trusted)
    expected = (high[trusted]-low[trusted]) / (high[trusted]+low[trusted])
    np.testing.assert_allclose(geometry.confidence[trusted], expected)
    tangent = bases[..., 0][trusted]
    axes = (tangent[:,0]+1j*tangent[:,1])**2
    np.testing.assert_allclose(geometry.orientation[trusted], expected*axes)
    shuffled = np.random.Generator(np.random.PCG64(seed)).permutation(axes)
    np.testing.assert_allclose(geometry.shuffled[trusted], expected*shuffled)
    np.testing.assert_allclose(np.abs(geometry.shuffled), geometry.confidence)
    assert not np.array_equal(geometry.shuffled, geometry.orientation)


@pytest.mark.parametrize('radius_nm', kernel.SCALES_NM)
def test_common_weight_and_independent_antipodal_and_ring_votes(crop, radius_nm):
    image, score, pitch, seed = crop
    geometry = kernel.prepare(image, pitch, seed=seed)
    aligned = kernel.propagate(geometry, score, radius_nm, arms=('aligned',))
    assert 'contrast' not in vars(geometry)
    full = kernel.propagate(geometry, score, radius_nm)
    assert tuple(full.neighbors) == kernel.ARMS
    assert np.array_equal(full.confidence, aligned.confidence)
    assert np.array_equal(full.neighbors['aligned'], aligned.neighbors['aligned'])
    radius = radius_nm/pitch
    border = math.ceil(radius)
    assert not (full.confidence[:border].any() or full.confidence[-border:].any()
                or full.confidence[:,:border].any() or full.confidence[:,-border:].any())
    point = _centre(full.confidence)
    inactive = full.confidence == 0
    for arm, neighbors in full.neighbors.items():
        assert np.array_equal(full.mix(arm, 0), score)
        mixed = full.mix(arm, 1)
        assert np.array_equal(mixed[inactive], score[inactive])
        assert np.array_equal(neighbors[inactive], score[inactive])
        assert np.array_equal(mixed, ((1-full.confidence)*score + full.confidence*neighbors).astype(np.float32))
        assert np.any(mixed != score)
        assert mixed.dtype == score.dtype and np.isfinite(mixed).all()
    for arm in ('aligned', 'perpendicular', 'shuffled'):
        field = geometry.shuffled if arm == 'shuffled' else geometry.orientation
        angle = np.angle(field[point])/2
        if arm == 'perpendicular':
            angle += np.pi/2
        axis = np.array([np.cos(angle), np.sin(angle)])
        sides = [point + v*radius*axis for v in (-1, 1)]
        # Independent probability of axial agreement given the four neighboring tensors.
        donor = np.angle(field)/2
        if arm == 'perpendicular':
            donor += np.pi/2
        agreement = (1-geometry.confidence)/2 + geometry.confidence*np.cos(donor-angle)**2
        weights = [_bilinear(agreement, x) for x in sides]
        expected = np.average([_bilinear(score, x) for x in sides], weights=weights)
        np.testing.assert_allclose(full.neighbors[arm][point], expected, rtol=np.finfo(np.float32).eps)
    assert not np.array_equal(full.neighbors['aligned'], full.neighbors['perpendicular'])
    smooth = ndi.gaussian_filter(image.astype(np.float64), 10/pitch, mode='reflect')
    interior = _centre(kernel.propagate(geometry, score, max(kernel.SCALES_NM), arms=('aligned',)).confidence)
    side, = _angular([smooth], interior, 100/pitch)
    np.testing.assert_allclose(geometry.contrast[interior], max(1, abs(side-smooth[interior])))
    contrast = geometry.contrast
    mean, numerator, denominator = _angular([score, score*contrast, contrast], point, radius)
    for m, value in (('isotropic', mean), ('contrast', numerator/denominator)):
        np.testing.assert_allclose(full.neighbors[m][point], value, rtol=np.finfo(np.float32).eps)


def test_rotation_and_rejection_of_unregistered_inputs(crop):
    image, score, pitch, seed = crop
    radius = max(kernel.SCALES_NM)
    geometry = kernel.prepare(image, pitch, seed=seed)
    original = kernel.propagate(geometry, score, radius)
    rotated = kernel.propagate(kernel.prepare(np.rot90(image), pitch, seed=seed), np.rot90(score), radius)
    for m in ('aligned', 'perpendicular', 'isotropic', 'contrast'):
        np.testing.assert_allclose(rotated.mix(m, 1), np.rot90(original.mix(m, 1)),
                                   atol=np.finfo(np.float32).eps*np.max(np.abs(score)))
    with pytest.raises(ValueError, match='strength'):
        original.mix('aligned', -1)
    with pytest.raises(ValueError, match='matching'):
        kernel.propagate(geometry, score[1:], radius)
    with pytest.raises(ValueError, match='radius'):
        kernel.propagate(geometry, score, pitch)
    with pytest.raises(ValueError, match='registered arms'):
        kernel.propagate(geometry, score, radius, arms=('aligned', 'aligned'))


def test_full_native_calibration_and_control_bank_match_bit_for_bit():
    assert kernel.SCALES_NM == smoothing.SCALES
    image, score, pitch, seed = _field('T11')
    geometry = kernel.prepare(image, pitch, seed=seed)
    alone = kernel.propagate(geometry, score, max(kernel.SCALES_NM), arms=('aligned',))
    all_arms = kernel.propagate(geometry, score, max(kernel.SCALES_NM))
    assert np.array_equal(alone.mix('aligned', 1), all_arms.mix('aligned', 1))
    assert np.array_equal(all_arms.score, score) and np.array_equal(geometry.image, image)
    assert all(np.isfinite(all_arms.mix(arm, 1)).all() for arm in kernel.ARMS)
