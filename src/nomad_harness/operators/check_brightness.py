"""Tests run inside the numeric sandbox on authorized microscopy patches."""
import os

import numpy as np
import candidate
import parent


def test_keep_parent_coordinates_and_channels():
    with np.load(os.environ['NOMAD_TEST_PATCHES'],allow_pickle=False) as data:
        pitch = data['pitch'].item()
        for key in data.files:
            if key=='pitch':
                continue
            frame = data[key]
            w = parent.features(frame,pitch)
            z = candidate.features(frame,pitch)
            assert z.dtype==np.float32 and z.shape==(*frame.shape,w.shape[-1]+1)
            np.testing.assert_array_equal(z[:,:,:-1],w)
            assert np.isfinite(z).all()
            mean,std = w[:,:,-2],w[:,:,-1]
            expected = (w[:,:,0]-mean)/np.maximum(std,1/255)
            np.testing.assert_allclose(z[:,:,-1],expected,atol=2e-6,rtol=2e-6)
