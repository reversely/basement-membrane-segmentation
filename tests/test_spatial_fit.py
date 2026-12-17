"""Exercise the supervision contract without fitting a candidate or opening a pending trial."""
import pytest

from interplane import spatial_fit, verified_panel
from nomad_harness import frontier_fitting, loss_fitting
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read

PANEL = 'five-split-depth'


def test_residual_uses_the_released_optimizer_and_worker_dependencies():
    panel = read(PUBLIC/PANEL/'registration.json')
    sources = spatial_fit.sources()
    assert sources[loss_fitting.WORKER.name] == panel['sources'][loss_fitting.WORKER.name]
    assert all(panel['sources'][k] == v for k, v in sources.items() if k in panel['sources'])
    assert panel['recipe'] == loss_fitting.recipe(panel['design'])
    assert panel['design']['sites'] == 'centerline'


def test_verified_fold_matches_both_frozen_depth_supervisions():
    if not (PRIVATE/PANEL/'ledger.sqlite').is_file():
        pytest.skip('Requires the original sampled rows and centerline receipts')
    panel, _, context = verified_panel.load(PANEL)
    data = verified_panel.training(panel, context)
    fold = next(iter(panel['inputs']))
    batch, proof = spatial_fit.supervision(data, fold)
    assert proof['registration'] == digest(panel)
    assert proof['source'] == digest(data.patch)
    assert proof['recipe'] == {k: v for k, v in panel['recipe'].items() if k != 'width'}
    assert proof['sites'] == batch['lengths'].sum()
    assert proof['rows'] == len(batch['y']) == len(batch['mass'])
    assert len(batch['lengths']) == len(proof['train_fields'])
    for name in (data.primary, data.other):
        ref = data.parent['fits'][fold][name]
        assert proof['parents'][name] == ref['fitted_state_hash']
        for k in ('seed', 'iterations', 'permutations', 'weights', 'coordinate_digest'):
            assert proof[k] == ref[k]
        for k, h in frontier_fitting.fingerprint(batch).items():
            assert ref['training_hashes'][k] == h

    from interplane import spatial_projection
    from nomad_harness.data import MARKED
    previous = read(PUBLIC/PANEL/'results.json')['results']
    field = data.folds[fold]['train'][0]
    assert spatial_projection.parent(data,previous,fold,field,True)==proof['parents']
    with pytest.raises(ValueError,match='Foreign'):
        spatial_projection.parent(data,previous,MARKED[field]['group'],field,True)
    with pytest.raises(ValueError,match='Foreign'):
        spatial_projection.parent(data,previous,fold,field,False)


def test_sparse_columns_match_dense_native_pixels_at_sites_seams_and_borders():
    import numpy as np
    from interplane import paired_scoring, spatial_projection as spatial
    from interplane.paths import locations
    from nomad_harness import encoder, geometry, matrix_trial
    from nomad_harness.data import MARKED, study_field
    from nomad_harness.five_trial import GRIDS

    name = 'depth-pair-cost'
    if not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Requires the released training-only cost measurement')
    result = read(PUBLIC/name/'results.json')
    assert result['registration']==digest(read(PUBLIC/name/'registration.json'))
    assert result['result_digest']==digest(result['results'])
    m = result['results']['measurement']
    f = m['field']
    root = locations()['data']
    if not all((root/MARKED[f][k]['path']).is_file() for k in ('image','drawing')):
        pytest.skip('Requires the recorded training image and drawing')
    folder,packet = matrix_trial.committed(name,{'pilot'})['pilot',m['fold'],'training']
    assert m==packet
    _,mask,pitch = study_field(f,root)
    r = spatial.spacing(f)['radius']
    assert r==round(spatial.OFFSET_NM/pitch)
    step = encoder.CORE//2
    selection = geometry.thin(mask).copy()
    selection[::step,:] = True
    selection[:,::step] = True
    selection[[-1,0],:] = True
    selection[:,[-1,0]] = True
    ids = np.flatnonzero(selection)
    for grid in GRIDS:
        maps = paired_scoring.read_pilot(m,grid,folder)
        pair = maps['m'],maps['f']
        assert spatial.score(pair,f,'late',{}).tobytes()==maps['late'].tobytes()
        for arm in spatial_fit.ARMS:
            full = spatial.columns(pair,r,arm)
            subset = spatial.columns(pair,r,arm,ids)
            np.testing.assert_array_equal(subset,np.column_stack([x.ravel()[ids] for x in full]))
            initial = dict(weights=np.zeros(4),intercept=0.)
            z = spatial.residual(full,initial)
            assert z.tobytes()==maps['late'].tobytes()
            cutoff = m['arms']['late']['thresholds'][grid]
            np.testing.assert_array_equal(z>=cutoff,maps['late']>=cutoff)
