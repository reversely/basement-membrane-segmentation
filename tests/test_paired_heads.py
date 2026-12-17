"""Archived M/F replay and independent schedule checks. No fitting or trial dispatch."""
import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from interplane import paired_heads
from nomad_harness import frontier_fitting, frontier_prediction, frontier_trial
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


DEPTH = 'five-split-depth'


@pytest.fixture(scope='module')
def training():
    pytest.importorskip('torch')
    reg = read(PUBLIC/DEPTH/'registration.json')
    if not (PRIVATE/reg['design']['source_trial']/'ledger.sqlite').is_file():
        pytest.skip('Local released joint centerline fits and row caches required')
    with threadpool_limits(limits=2, user_api='blas'):
        actual, question, _, root, parent = frontier_trial.setup(DEPTH)
        assert actual == reg
        patch = read(root/'implementations'/question['implementation']/'submission.json')['patch']
        yield frontier_fitting.Training(reg['design'], question, patch, parent)


def test_paired_stream_order_and_identity():
    # Exercise the derivation on an existing replication policy, independently
    # of any proposed future draws. This does not replay that policy's PCG64.
    policy = read(PUBLIC.parent/'cycles'/'paired-draws'/'plan.json')['policy']
    reg = read(PUBLIC/DEPTH/'registration.json')
    namespace, count = policy['seed_namespace'], policy['draws']
    seeds = paired_heads.seeds(namespace, reg, policy, count)
    assert seeds == paired_heads.seeds(namespace, digest(reg), policy, count)
    key = digest(dict(namespace=namespace, registration=digest(reg), policy=digest(policy)))
    children = np.random.SeedSequence(int(key, 16)).spawn(2*count)
    flat = [seed for pair in seeds for seed in pair]
    assert flat == [int(child.generate_state(1)[0]) for child in children]
    assert len(set(flat)) == 2*count and reg['recipe']['seed'] not in flat


def test_original_and_redrawn_schedules_are_distinct(training):
    # A real earlier replication used different rows but the same row count,
    # tanh architecture and permutation procedure. Only its schedule is reused.
    data, fold = training, 'T01'
    earlier = read(PUBLIC/'paired-draws-1'/'results.json')['results']['fits'][fold]['centerline']
    seed = earlier['seed']
    proofs = []
    for arm in (data.primary, data.other):
        parent = data.parent['fits'][fold][arm]
        proof = paired_heads.prepare(data, fold, arm, seed).proof
        assert proof['prior'] == parent['fitted_state_hash']
        assert proof['coordinate_digest'] != earlier['coordinate_digest']
        assert proof['recipe']['weighted'] is True and proof['recipe']['seed'] == seed
        for key in ('training_hashes', 'inputs', 'weights', 'coordinate_digest', 'source', 'revision',
                    'train_fields', 'validation_fields', 'iterations'):
            assert proof[key] == parent[key]
        for key in ('seed', 'initialization', 'permutations'):
            assert proof[key] == earlier[key] and proof[key] != parent[key]
        proofs.append(proof)
    middle, final = proofs
    for key in ('rows', 'initialization', 'permutations', 'iterations', 'native', 'weights', 'coordinate_digest'):
        assert middle[key] == final[key]
    assert middle['training_hashes']['x'] != final['training_hashes']['x']
    assert middle['training_hashes']['sites'] != final['training_hashes']['sites']
    directory, original = data.committed['fit', fold, data.primary]
    with pytest.raises(ValueError, match='original schedule'):
        paired_heads.prepare(data, fold, data.primary, original['seed'])
    with pytest.raises(ValueError, match='scheduled training proof'):
        paired_heads.restore(data, fold, data.primary, seed, directory, original)


@pytest.mark.parametrize('role', ['primary', 'other'])
def test_archived_depth_projection_matches_held_maps_and_training_rows(training, role):
    data, fold = training, 'T01'
    arm = getattr(data, role)
    head = paired_heads.parent(data, fold, arm)
    archived = data.parent['fits'][fold][arm]
    assert head.receipt == {k:v for k,v in archived.items() if k != 'calibration'}
    assert all(not value.flags.writeable for value in head.state.values())
    original = paired_heads.schedule(head.seed, sum(
        len_indices(data.model.inputs[fold, f][0]) for f in archived['train_fields']))
    assert all(archived[k] == v for k,v in original.items())
    field = archived['train_fields'][0]
    _, feature, error = paired_heads.project(data, head, field, True)
    assert error == archived['calibration']['projection_errors'][field]
    assert feature == archived['inputs'][field]['depth' if role == 'primary' else 'original']
    test = archived['validation_fields'][0]
    with pytest.raises(ValueError, match='projection role'):
        paired_heads.project(data, head, test, True)
    maps, feature, error = paired_heads.project(data, head, test, False)
    expected, previous, _ = frontier_prediction.source(data, fold, arm, test, False)
    assert error is None and feature == previous
    assert maps.keys() == expected.keys() == {'original', 'overlap'}
    for grid in maps:
        assert maps[grid].dtype == expected[grid].dtype == np.float32
        assert maps[grid].shape == expected[grid].shape
        assert maps[grid].tobytes() == expected[grid].tobytes()


def len_indices(directory):
    with np.load(directory/'rows.npz', allow_pickle=False) as data:
        return len(data['indices'])
