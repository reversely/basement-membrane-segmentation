import numpy as np

from nomad_harness.mechanisms import corridors, interpret, loss_counts


def test_displacement_and_rank_are_distinct():
    ref = dict(pitch=10., centres=np.array([[30,30],[31,30]]), normals=np.array([[0,1],[0,1]]),
               ids=['a','b'], strata=np.array(['low','low']), contrast100=np.array([2.,3.]))
    score = np.zeros((65,65))
    score[30,45] = 1.
    score[31,45] = .5
    peak, extended, distance = corridors(score, ref)
    observation = {'0.02': {'cutoff':.5}}
    loss = loss_counts((observation, np.ones(2), None, None),
                       (observation, peak, extended, distance), ref)
    assert loss['rank'] == loss['displaced'] == 1
    assert loss['sites'][0]['offset_nm'] == 150.


def test_area_reversal_and_geometry_gate():
    row = dict(dice=.1, recall=.1, P=-.1, high_bend_P=-.2, low_overlap_P=None, shifted_P=-.2,
               rank_fraction=.5, areas={k:dict(F=-.1,R=.1) for k in ('0.01','0.02','0.04')})
    assert interpret(row,'W')['actions'] == ['B','D']
    row['areas']['0.04']['F'] = .1
    assert not interpret(row,'W')['actions']
    row['low_overlap_P'] = -.1
    assert interpret(row,'W+E')['actions'] == ['D','G']
