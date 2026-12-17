import numpy as np

from nomad_harness.proposals import ordered, suppress, tensor_normal
from nomad_harness.review import assign, distances
from nomad_harness.retrieval import survivors, nearby
from scipy.spatial import cKDTree


def test_distance_to_segment_and_prefix_competition():
    middle = np.array([[0.,0.],[0.,100.]])
    assert distances(np.array([5.,50.]),middle[None])[0] == 5.
    intervals = [dict(id='a',middle=middle,low=False,normals={}),
                 dict(id='b',middle=middle,low=True,normals={})]
    points = [dict(point=[5.,50.])]*3
    result = assign(points,intervals,1.,None)
    assert [r['interval'] for r in result['matches']]==['a','b',None]
    assert result['summary']['Q5']['unmatched']==1
    assert result['summary']['Q10']['empty']==7
    assert result['summary']['Q20']['value']==1
    assert assign([],intervals,1.,None)['summary']['Q10']['value']==0
    assert assign([],[],1.,None)['summary']['Q10']['value'] is None


def test_ranking_keeps_pool_and_suppresses_in_physical_units():
    pool = [dict(point=[0,i*100],score=i,contrast=i,chain=i//2) for i in range(4)]
    assert [i['score'] for i in ordered(pool,'diverse')]==[0,2,1,3]
    assert [i['score'] for i in suppress(pool,'contrast',5)]==[0,2]
    assert [i['score'] for i in suppress(pool,'score',5)]==[3,1]
    assert len(pool)==4
    for mode in ('score','contrast','diverse'):
        assert survivors(pool, mode, 5)==suppress(pool, mode, 5)
    assert survivors([], 'score', 5)==[]


def test_middle_polyline_includes_exact_radius_and_repeated_vertices():
    line = np.array([[0.,0.],[0.,0.],[0.,100.]])
    points = cKDTree([[20.,50.],[20.001,50.],[0.,120.],[0.,121.]])
    assert sorted(nearby(points,line,5))==[0,2]
    assert nearby(cKDTree(np.empty((0,2))),line,5)==[]


def test_tensor_rejects_ties_and_returns_normal_perpendicular_to_tangent():
    point = np.array([0.,0.])
    def normal(a,b,c):
        return tensor_normal(tuple(np.array([[v]],float) for v in (a,b,c)),point)
    assert normal(1,0,1) is None
    np.testing.assert_array_equal(normal(3,0,1),[1,0])
    np.testing.assert_array_equal(normal(1,0,3),[0,1])
    np.testing.assert_allclose(normal(2,-1,2),np.array([1,-1])/np.sqrt(2))
