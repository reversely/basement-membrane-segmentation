import numpy as np
import pytest

from nomad_harness.encoder import interpolate_points, sample_features, tile_origins, predict_from_tokens
from nomad_harness.methods import fit, features_dim
from nomad_harness.model_state import save_fitted, load_fitted


def test_cropped_tokens_match_full_torch_interpolation():
    torch = pytest.importorskip('torch')
    rng = np.random.default_rng(51)
    full = rng.normal(size=(1, 5, 32, 32)).astype(np.float32)
    expected = torch.nn.functional.interpolate(torch.from_numpy(full), size=(448, 448),
                                               mode='bilinear', align_corners=False).numpy()[0, :, 112:336, 112:336]
    ys, xs = np.indices((224, 224))
    actual = interpolate_points(full[0, :, 7:25, 7:25], ys.ravel(), xs.ravel())
    np.testing.assert_allclose(actual.T.reshape(expected.shape), expected, atol=1e-5, rtol=1e-5)


@pytest.mark.parametrize('method', ['E', 'W+E'])
def test_projection_matches_explicit_feature_head_and_state(tmp_path, method):
    from nomad_harness.methods import _native
    rng = np.random.default_rng(51)
    image = rng.integers(0, 256, (231, 229), dtype=np.uint8)
    tokens = rng.normal(size=(len(tile_origins(image.shape)), 384, 18, 18)).astype(np.float32)
    indices = np.r_[rng.choice(image.size, 200, replace=False), 0, 223, 224, image.size-1]
    explicit = sample_features(tokens, image.shape, indices)
    if method == 'W+E':
        explicit = np.column_stack((_native(image, 5.5, 'W').reshape(-1, 9)[indices], explicit))
    fitted = fit([(explicit, np.arange(len(indices)) % 2)], method)
    state = tmp_path / 'model.npz'
    save_fitted(state, fitted)
    restored = load_fitted(state, 'study')
    actual = predict_from_tokens(tokens, image, 5.5, restored).ravel()[indices]
    expected = fitted.head.decision_function(fitted.scaler.transform(explicit))
    np.testing.assert_allclose(actual, expected, atol=3e-5, rtol=1e-5)
    assert len(restored.scaler.scale_) == features_dim(method, 'study')
