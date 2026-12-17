"""Check the intervention on the actual five-fold centerline training archive."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import json

import numpy as np
import pytest

from nomad_harness import encoder, frontier_weights, matrix_trial, objective_fitting, objective_trial
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.ledger import digest_bytes
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


@pytest.fixture(scope='module')
def training():
    name = 'centerline-joint-t28-0'
    if not (PUBLIC/name/'results.json').is_file() or not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('The released centerline matrix and its training ledger are required')
    design = read(PUBLIC/name/'design.json')
    joint = read(PUBLIC/design['source_trial']/'design.json')
    required = [design['source_trial'], design['objective'], *(v['trial'] for v in joint['sources'].values())]
    if any(not (PRIVATE/source/'ledger.sqlite').is_file() for source in required):
        pytest.skip('The original single-factor and joint ledgers are required')
    reg, question, _, _ = objective_trial.setup(name)
    assert reg == read(PUBLIC/name/'registration.json')
    data = objective_fitting.Training(question)
    data.support = {(g,f):row for (_,g,f),row in matrix_trial.committed(name, {'support'}).items()}
    return data


def _check_order(values, hard, ids, groups):
    # The teacher's hard weights preserve score order and ties. Count strictly
    # lower and tied rows independently of the production percentile routine.
    assignment = []
    for rows in groups:
        local = sorted(hard[i] for i in rows)
        for i in rows:
            position = bisect_left(local, hard[i])+bisect_right(local, hard[i])
            assignment.append((position/(2*len(rows)), hard[i], ids[i], i))
    order = [row[-1] for row in sorted(assignment)]
    np.testing.assert_array_equal(values[order], np.sort(hard))


@pytest.mark.parametrize('g', GROUPS)
def test_real_training_allocation(training, g):
    arrays, record = frontier_weights.prepare(training, g)
    assert json.loads(json.dumps(record, allow_nan=False)) == record
    assert set(arrays) == {'spatial', 'ordered'}
    fp = training.folds[g]
    assert record['train_fields'] == list(record['fields']) == fp['train']
    assert record['coordinate_digest'] == fp['coordinate_digest']
    source = training.joint['fits'][g][training.d['plan']['champion']]
    assert record['weights']['parent'] == source['weights']
    for arm, array in arrays.items():
        assert array.dtype == np.float64 and array.ndim == 1
        assert record['weights'][arm] == digest_bytes(array.astype('<f8').tobytes())

    start = 0
    for f in fp['train']:
        assert MARKED[f]['group'] != g
        folder, _ = training.model.inputs[g,f]
        with np.load(folder/'rows.npz', allow_pickle=False) as data:
            painted = data['labels']
            ids = data['indices'][~painted]
            old = data['course'] * data['examples']
        stop = start+len(old)
        by_core = defaultdict(list)
        width = MANIFEST['shape_yx'][1]
        for i, pixel in enumerate(ids):
            y, x = divmod(int(pixel), width)
            by_core[y//encoder.CORE, x//encoder.CORE].append(i)
        cores = [by_core[c] for c in sorted(by_core)]
        sizes = [len(c) for c in cores]
        assert sizes == record['fields'][f]['core_sizes']
        boundaries = np.cumsum([0, *sizes])
        ordered = [range(a,b) for a,b in zip(boundaries[:-1], boundaries[1:], strict=True)]
        for arm, groups in [('spatial', cores), ('ordered', ordered)]:
            values = arrays[arm][start:stop]
            np.testing.assert_array_equal(values[painted], old[painted])
            _check_order(values[~painted], old[~painted], ids, groups)
            unmarked = values[~painted]
            deviation = sum(abs(unmarked[core].sum()-len(core)) for core in cores)
            assert record['fields'][f]['concentration'][arm] == pytest.approx(deviation/(2*len(ids)))
        start = stop
    assert all(len(v) == start for v in arrays.values())
    means = record['concentration']
    for k in ('parent', 'spatial', 'ordered'):
        assert means[k] == pytest.approx(np.mean([v['concentration'][k] for v in record['fields'].values()]))
    assert record['passed'] == (len(set(record['weights'].values())) == 3
                                and means['spatial'] < min(means['parent'], means['ordered']))
    assert record['passed'] == (not record['reasons'])
    print(g, 'passed', record['passed'], 'mean core concentration', means,
          'weighted teacher logit', record['weighted_mean_logit'], flush=True)
