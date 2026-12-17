"""Check the extra native columns against the original real feature tensors."""
import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import joint
from nomad_harness.data import study_field
from nomad_harness.encoder import open_cache, sample_features
from nomad_harness.methods import _native, fit, sample_indices


@pytest.mark.parametrize('method',joint.BRANCHES)
def test_real_joint_features_and_model_round_trip(tmp_path,method):
    root = Path(__file__).resolve().parents[1]/'.nomad/inner01'
    if not (root/'config.json').exists():
        pytest.skip('Requires the real development image and frozen token cache')
    config = json.loads((root/'config.json').read_text())
    image,mask,pitch = study_field('T26',Path(config['data_root']))
    tokens,_ = open_cache(config['encoder_cache'],image,config['encoder_identity'])
    indices = sample_indices(mask,'study',26)
    x = joint.sample(method,tokens,image,pitch,indices)
    raw = _native(image,pitch,'W').reshape(-1,9)[indices]
    np.testing.assert_array_equal(x[:,:9],raw)
    np.testing.assert_array_equal(x[:,10:],sample_features(tokens,image.shape,indices))
    if method=='B-local+E':
        expected = (raw[:,0]-raw[:,7])/np.maximum(raw[:,8],1/255)
    else:
        whole = image.astype(np.float32)/255
        expected = (raw[:,0]-whole.mean())/max(whole.std(),1/255)
    np.testing.assert_array_equal(x[:,9],expected)
    model = fit([(x,mask.ravel()[indices].astype(int))],method)
    path = tmp_path/'model.npz'
    joint.LinearHead.from_model(model).save(path)
    loaded = joint.LinearHead.load(path)
    score = joint.predict(loaded,tokens,image,pitch)
    direct = model.head.decision_function(model.scaler.transform(x))
    np.testing.assert_allclose(score.ravel()[indices],direct,atol=2e-5,rtol=2e-5)
