"""Directional pooling contracts on the authenticated NOMAD images and training draws."""
from pathlib import Path

import numpy as np
import pytest
from scipy import ndimage as ndi
from threadpoolctl import threadpool_limits

from nomad_harness import directional_support as support, encoder, methods
from nomad_harness.data import ROOT, study_field
from nomad_harness.trial_control import read


@pytest.fixture(scope='module')
def config():
    path = ROOT / '.nomad/inner01/config.json'
    if not path.exists():
        pytest.skip('Requires the local audited NOMAD export')
    return read(path)


def direct(image, pitch, variant, indices):
    """Independent eigenvectors and exhaustive support, including reflected corners."""
    dr, dc = [ndi.gaussian_filter(image.astype(float), 20/pitch, order=order, mode='reflect')
              for order in ((1, 0), (0, 1))]
    rr, rc, cc = [ndi.gaussian_filter(t, 100/pitch, mode='reflect') for t in (dr*dr, dr*dc, dc*dc)]
    radius = int(500/pitch)
    dy, dx = np.mgrid[-radius:radius+1, -radius:radius+1]
    result = []
    for y, x in zip(*np.unravel_index(indices, image.shape), strict=True):
        eigen, vectors = np.linalg.eigh([[rr[y, x], rc[y, x]], [rc[y, x], cc[y, x]]])
        if eigen[0] == eigen[1]:
            included = (dx*dx + dy*dy) * pitch**2 <= 500*100
        else:
            uy, ux = vectors[:, 0 if variant == 'along' else 1]
            included = ((uy*dy + ux*dx) * pitch / 500)**2 + ((ux*dy - uy*dx) * pitch / 100)**2 <= 1
        values = ndi.map_coordinates(image, [y + dy[included], x + dx[included]], order=0, mode='reflect')
        result.append((values.mean()/255, values.std()/255))
    return np.asarray(result, dtype=np.float32)


@pytest.mark.parametrize('field', ['T05', 'T11', 'T17'])
def test_all_native_pitches_rotation_and_boundaries(config, field):
    source, _, pitch = study_field(field, Path(config['data_root']))
    # Include the real top and left acquisition edges and two non-square crop edges.
    image = source[:157, :189]
    ids = np.array([image.size-1, 0, image.shape[1]-1, image.size-image.shape[1],
                    *range(0, image.size, 997), image.size-1], dtype=np.intp)
    outputs = {}
    for arm in support.VARIANTS:
        dense = outputs[arm] = support.moments(image, pitch, arm)
        selected = support.moments(image, pitch, arm, ids)
        np.testing.assert_array_equal(selected, dense.reshape(-1, 2)[ids])
        np.testing.assert_array_equal(selected, direct(image, pitch, arm, ids))
        rotated = support.moments(np.rot90(image), pitch, arm)
        np.testing.assert_array_equal(rotated, np.rot90(dense))
    assert np.any(outputs['along'] != outputs['transverse'])


def test_measured_constant_patch_uses_equal_area_circle(config):
    image, _, pitch = study_field('T05', Path(config['data_root']))
    # Select a constant patch directly from a measured field.
    same = ((image[:-1, :-1] == image[:-1, 1:]) & (image[:-1, :-1] == image[1:, :-1])
            & (image[:-1, :-1] == image[1:, 1:]))
    y, x = np.unravel_index(np.argmax(same), same.shape)
    patch = image[y:y+2, x:x+2]
    assert np.ptp(patch) == 0
    for arm in support.VARIANTS:
        _, span, cross = support._shape(patch, pitch, arm, None)
        assert np.all(span == (500 / pitch) * (100 / pitch)) and not cross.any()
        values = support.moments(patch, pitch, arm)
        np.testing.assert_array_equal(values[..., 0], patch.astype(np.float32)/255)
        assert not values[..., 1].any()


def test_fixed_native_columns_and_paired_rows(config):
    image, mask, pitch = study_field('T05', Path(config['data_root']))
    ids = methods.sample_indices(mask, 'study', 5)
    unchanged = methods._native(image, pitch, 'W-no500').reshape(-1, 7)[ids]
    a, b = [support.sample_features(image, pitch, v, ids) for v in support.VARIANTS]
    np.testing.assert_array_equal(a[:, :7], unchanged)
    np.testing.assert_array_equal(b[:, :7], unchanged)
    assert a.dtype == b.dtype == np.float32 and not np.array_equal(a[:, 7:], b[:, 7:])
    with pytest.raises(ValueError, match='positions'):
        support.moments(image, pitch, 'along', ids + image.size)
    with pytest.raises(ValueError, match='variant'):
        support.moments(image, pitch, 'W')
    with threadpool_limits(limits=2, user_api='blas'):
        fitted = methods.fit([(b, mask.ravel()[ids].astype(int))], 'W')
        region = image[:173, :201]
        rows = support.native(region, pitch, 'transverse')
        scores = support.predict(region, pitch, 'transverse', fitted)
        expected = fitted.head.decision_function(fitted.scaler.transform(rows.reshape(-1, 9)))
        np.testing.assert_array_equal(scores.ravel(), expected.astype(np.float32))


def test_dense_encoder_projection_matches_original_training_draw(config):
    image, mask, pitch = study_field('T05', Path(config['data_root']))
    tokens, _ = encoder.open_cache(config['encoder_cache'], image, config['encoder_identity'])
    ids = methods.sample_indices(mask, 'study', 5)
    rows = support.sample_features(image, pitch, 'along', ids, tokens=tokens)
    np.testing.assert_array_equal(rows[:, 9:], encoder.sample_features(tokens, image.shape, ids))
    with threadpool_limits(limits=2, user_api='blas'):
        fitted = methods.fit([(rows, mask.ravel()[ids].astype(int))], 'W+E')
        expected = fitted.head.decision_function(fitted.scaler.transform(rows))
        prediction = support.predict(image, pitch, 'along', fitted, tokens=tokens)
    assert prediction.shape == image.shape and prediction.dtype == np.float32
    np.testing.assert_allclose(prediction.ravel()[ids], expected, atol=2e-5, rtol=2e-5)
