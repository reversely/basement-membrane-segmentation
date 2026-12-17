import numpy as np
import pytest

from nomad_harness.sampling import area_image, centers, effects, overlap_weights


def test_area_identity_fractional_cell_mass_and_pitch():
    x = np.arange(25,dtype=np.uint8).reshape(5,5)
    a, pitch = area_image(x,3.,3.)
    np.testing.assert_array_equal(a,x)
    assert pitch == 3.
    w = overlap_weights(5,3)
    np.testing.assert_allclose(w.toarray().sum(axis=1),1.)
    np.testing.assert_allclose(w.toarray().sum(axis=0),3/5)
    b, pitch = area_image(x,3.,5.)
    assert b.shape==(3,3) and pitch==5.
    assert b[1,1] == 12
    with pytest.raises(ValueError):
        area_image(x,5.,3.)


def test_center_interpolation_and_grid_evidence():
    x = np.array([[0,4],[4,8]],dtype=np.float32)
    np.testing.assert_array_equal(centers(x,(2,2)),x)
    assert centers(x,(3,3))[1,1] == 4
    def field(back):
        return {m:{'candidate':{'dice':v},'parent':{'dice':.3}}
                for m,v in [('identity',.6),('coarse',.4),('round_trip',back)]}
    rows = {'a':{'one':field(.6),'two':field(.6)}, 'b':{'three':field(.4)}}
    result = effects(rows,'candidate','parent')
    assert result['triggered']==['a'] and not result['eligible_for_refit']
    assert result['regions']['b']['finding']=='information loss'
    rows['b']['three'] = field(.7)
    assert effects(rows,'candidate','parent')['eligible_for_refit']
