import numpy as np

from nomad_harness.repeats import joint_routes


def test_both_translated_paths_must_fit_and_ties_survive():
    image = np.zeros((10,10))
    triples = np.ones((2,3,101,2))
    triples[1,1,0,1] = 9
    result = joint_routes(image,image,triples,np.array([-1,1]))
    assert result['eligible']==1
    assert result['choices']['tie']['tie']==1
