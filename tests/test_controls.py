import numpy as np
import pytest

from nomad_harness.controls import alignment, half_roll


def test_half_roll_uses_both_spatial_axes():
    a = np.arange(24).reshape(4,6)
    assert half_roll(a)[2,3] == a[0,0]
    np.testing.assert_array_equal(half_roll(half_roll(a)),a)
    with pytest.raises(ValueError):
        half_roll(a[:3])


def test_partial_alignment_loss_keeps_two_explanations_and_requires_recurrence():
    methods = {'W':{'P':.6,'0.02':{'F':.1,'R':.2}},'W+E':{'P':.5,'0.02':{'F':.5,'R':.4}}}
    shifted = {'shift_E':{'F':.3,'R':.1}}
    original = {'a':{'one':methods,'two':methods},'b':{'three':methods}}
    controls = {'a':{'one':shifted,'two':shifted},'b':{'three':shifted}}
    assert alignment(original,controls)['recurring']=={'N':['a','b'],'G':['a','b']}
    original['b']['three'] = {**methods,'W':{**methods['W'],'P':None}}
    assert not alignment(original,controls)['recurring']
