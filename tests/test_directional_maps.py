"""Partition and code-path checks only. Never run the prospective intervention here."""
import ast
from inspect import getsource
from textwrap import dedent

import pytest

from nomad_harness import directional_maps as maps
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read


def test_original_draw_partitions_are_disjoint_and_not_interchangeable():
    folder = PUBLIC.parent/'cycles'/'model-investigations'/'refinements'/'encoder-depth-repeat'
    jobs = read(folder/'jobs.json')
    for name in jobs['order']:
        reg = read(PUBLIC/name/'registration.json')
        assert digest(reg) == jobs['jobs'][name]
        search, inputs = reg['design']['search'], reg['inputs']
        for g, original in inputs.items():
            row = original['receipt']
            groups = maps._partition(search, g, row['train_fields'], row['validation_fields'])
            assert set(groups) == set(GROUPS)-{g, search}
            assert all(groups[k] == sorted(f for f,r in MARKED.items() if r['group'] == k) for k in groups)
            for other, item in inputs.items():
                if other != g:
                    with pytest.raises(ValueError, match='field membership'):
                        maps._partition(search, g, item['receipt']['train_fields'], row['validation_fields'])


def _calls(function):
    tree = ast.parse(dedent(getsource(function)))
    return [ast.unparse(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)]


def test_clean_prediction_path_stays_separate_from_calibration():
    # Inspect transitive local calls. The signed controller alone may run prospective maps.
    functions = {node.name for node in ast.parse(getsource(maps)).body if isinstance(node, ast.FunctionDef)}
    reached, pending, calls = set(), ['predict'], []
    while pending:
        name = pending.pop()
        if name in reached:
            continue
        reached.add(name)
        local = _calls(getattr(maps, name))
        calls.extend(local)
        pending.extend(functions.intersection(local))
    assert not reached.intersection({'calibrate', '_field', '_candidate', '_mean'})
    forbidden = {'study_field', 'matched', 'calibration', 'train', 'fit', 'evaluate'}
    assert not forbidden.intersection({k.split('.')[-1] for k in calls})
    assert calls.count('guidance.prepare') == 1
    assert {'draw.replay', 'draw.reference', 'trial_measure.clean', 'guidance.propagate', 'np.save'} <= set(calls)
    assert 'directional_measure.matched' in _calls(maps._field)
    assert 'draw.calibration' in _calls(maps.calibrate)
