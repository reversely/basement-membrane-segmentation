import ast
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from nomad_harness import geometry


def frozen_functions():
    source = Path('docs/reference/nomad_design_checks.py').read_text()
    nodes = [node for node in ast.parse(source).body
             if isinstance(node, ast.FunctionDef) and node.name in
             {'thin', 'chains', 'routes', 'average', 'comparison', 'whole'}]
    namespace = {'np': np, 'ndi': ndi}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<frozen-pure-geometry>', 'exec'), namespace)
    return namespace


def test_pure_port_matches_frozen_thinning_chain_order_and_routes():
    reference = frozen_functions()
    mask = np.zeros((64, 64), bool)
    x = np.arange(8, 56)
    y = (30 + 6 * np.sin(x / 8)).astype(int)
    mask[y, x] = True
    mask = ndi.binary_dilation(mask, iterations=2)
    skeleton = geometry.thin(mask)
    np.testing.assert_array_equal(skeleton, reference['thin'](mask))
    actual = list(geometry.chains(skeleton))
    expected = list(reference['chains'](skeleton))
    assert len(actual) == len(expected)
    for a, b in zip(actual, expected):
        np.testing.assert_array_equal(a, b)
    a = np.array(list(geometry.routes(actual, 10, length=100)))
    b = np.array(list(reference['routes'](expected, 10, length=100)))
    assert len(a) > 0
    np.testing.assert_array_equal(a, b)


def test_constant_map_exact_area_and_route_ties():
    score = np.ones((64, 64), dtype=np.float32)
    skeleton = np.zeros(score.shape, bool)
    skeleton[32, 4:60] = True
    for area in (.01, .02, .04):
        assert np.isclose(geometry.whole(score, skeleton, area), area)
    routes = np.array(list(geometry.routes(list(geometry.chains(skeleton)), 10, 100, shape=score.shape)))
    pref, chord = geometry.comparison(score, routes)
    assert len(pref) > 0
    np.testing.assert_array_equal(pref, .5)
    np.testing.assert_array_equal(chord, .5)


def test_explicit_fixture_shape_excludes_out_of_bounds_reflections():
    path = np.array([[4, 2], [20, 10], [4, 20]], dtype=float)
    routes = list(geometry.routes([path], 10, 300, shape=(24, 24)))
    assert routes == []
