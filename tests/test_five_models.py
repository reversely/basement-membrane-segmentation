"""Compare independent direct predictions on real original and half-stride views."""
import numpy as np
import pytest

from nomad_harness import encoder, five_models, grid_features, head_models, methods, trial_measure
from nomad_harness.trial_control import PRIVATE, PUBLIC, ROOT, read


def test_queue_order_comes_from_both_unrounded_comparisons():
    from nomad_harness.five_policy import priorities, screen
    from nomad_harness.cycle import PLANS
    plan = read(PLANS/'model-investigations'/'plan.json')
    measured = [screen(parent) for parent in plan['seeds'] if (PUBLIC/parent/'results.json').exists()]
    expected = {r['parent'] for r in measured if all(v>0 for v in r['gains'].values())}
    ordered = priorities(measured)
    assert set(ordered)==expected
    assert ordered==priorities(list(reversed(measured)))
    scores = {r['parent']:min(r['gains'].values()) for r in measured}
    assert ordered==sorted(expected,key=lambda k:(-scores[k],k))


def test_full_assignment_matches_every_source_fold():
    from nomad_harness.data import GROUPS, MARKED
    from nomad_harness.five_trial import setup
    if not (ROOT/'.nomad/overlap01').is_dir():
        pytest.skip('Requires the original local experiments')
    for p in PUBLIC.glob('five-*/design.json'):
        d,root,config,b,assignment = setup(p.parent.name)
        assert set(b['plan']['folds'])==set(GROUPS)
        assert sorted(f for r in b['plan']['folds'].values() for f in r['test'])==sorted(MARKED)
        assert assignment['screening']['minimum_gain']>0


def test_dual_grid_projection_matches_dense_reference_on_real_field():
    folder = ROOT/'.nomad'/'overlap01'
    if not folder.is_dir():
        pytest.skip('Requires the original local experiments')
    field = 'T05'
    config = read(folder/'config.json')
    p = read(folder/'overlap/results.json')
    config.update(stride=p['plan']['stride'],matched_features=p['outputs']['T01']['features'],
                  grid_sources=[folder/'overlap/features',ROOT/'.nomad/inner01/grid/features'])
    files = (PRIVATE/'nonlinear-head'/'work'/'fit').glob('*/*/tanh/*/*/artifacts/state.npz')
    path = next(path for path in files if field in read(path.with_name('head.json'))['validation_fields'])
    model = head_models.load(path)
    image,pitch = trial_measure.clean(config,field)
    o,d,_ = five_models.features(config,field,image)
    scores = five_models.both(image,pitch,o,d,model,'tanh',config['stride'])
    reference = head_models.score(o,image,pitch,model,'tanh')
    np.testing.assert_allclose(scores['original'],reference,atol=2e-5,rtol=2e-5)
    # Probe the first, interior and partial edge views with the actual trained network.
    points = np.array([[0,0],[110,115],[112,112],[223,225],[2047,2047],[802,1767]])
    native = methods._native(image,pitch,'W')[tuple(points.T)]
    partial = [[] for _ in points]
    for i,(y,x) in enumerate(grid_features.origins(image.shape,0,config['stride'])):
        local = points-[y,x]
        covered = ((local>=0)&(local<encoder.CORE)).all(axis=1)
        if covered.any():
            tokens = encoder.interpolate_points(d[i],*local[covered].T)
            values = head_models.direct(np.column_stack((native[covered],tokens)),model,'tanh')
            for j,v in zip(np.where(covered)[0],values):
                partial[j].append(v)
    np.testing.assert_allclose(scores['overlap'][tuple(points.T)],[np.mean(v) for v in partial],atol=2e-5,rtol=2e-5)
