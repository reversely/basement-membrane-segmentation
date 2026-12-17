"""Check frozen transfer numerics against the archived TEM scores and real native views."""
from pathlib import Path

import numpy as np
import pytest

from interplane import serial
from nomad_harness import encoder as vit, five_models, grid_features, head_models, trial_measure
from nomad_harness.data import MARKED, ROOT
from nomad_harness.trial_control import digest, read, sha256
from test_frontier_models import _product, _release


@pytest.fixture(scope='module')
def released():
    pytest.importorskip('torch')
    reg, results = _release('centerline-joint-t28-0')
    config_path = ROOT/'.nomad'/'inner01'/'config.json'
    if not config_path.is_file():
        pytest.skip('Requires the pinned encoder configuration and original acquisitions')
    config = read(config_path)
    checkpoint = Path(config['encoder_checkpoint'])
    field = 'T05'
    if not checkpoint.is_file() or not (Path(config['data_root'])/MARKED[field]['image']['path']).is_file():
        pytest.skip('Requires the genuine frozen encoder and original T05 field')
    expected = config['encoder_identity']
    assert digest(expected) == reg['encoder']
    assert vit.identity(checkpoint, expected['checkpoint_sha256']) == expected
    encoder = vit.load_encoder(checkpoint, expected['checkpoint_sha256'])
    raw, pitch = trial_measure.clean(config, field)
    primary = reg['design']['primary']
    arms = {6: primary, 12: primary.replace('-depth-', '-')}
    states, cutoffs = {}, {}
    for block, arm in arms.items():
        states[block], cutoffs[block] = {}, {}
        for fold in sorted(reg['inputs']):
            path, fit = _product(reg, 'fit', fold, arm, 'state.npz')
            published = results['fits'][fold][arm]
            assert fit == {k: v for k, v in published.items() if k != 'calibration'}
            assert sha256(path) == fit['fitted_state_hash'] == published['calibration']['fitted_state_hash']
            states[block][fold] = head_models.load(path)
            cutoffs[block][fold] = published['calibration']['thresholds']
    return reg, field, raw, pitch, encoder, arms, states, cutoffs


def test_first_native_core_matches_the_released_held_field_on_both_grids(released, tmp_path):
    reg, field, raw, pitch, encoder, arms, states, cutoffs = released
    fold = MARKED[field]['group']
    assert field in reg['inputs'][fold]['test']
    # The top left core sees identical native support and reflected context
    # for every contributing view. The last column exercises a partial core.
    image = raw[:vit.TILE, :vit.TILE+1]
    stride = vit.CORE//2
    completed = []

    def allocate(block, grid, name, shape, dtype):
        path = tmp_path/f'{block}-{grid}-{name}.npy'
        return np.lib.format.open_memmap(path, mode='w+', dtype=dtype, shape=shape)

    result = serial.predict(image, encoder, states, pitch=(pitch, pitch), cutoffs=cutoffs, stride=stride,
                            batch=1, allocate=allocate, progress=lambda n, total: completed.append((n, total)))
    total = len(grid_features.origins(image.shape, 0, stride))
    assert completed == [(i, total) for i in range(1, total+1)]
    assert set(result) == set(arms)
    core = np.s_[:vit.CORE, :vit.CORE]
    for block, arm in arms.items():
        assert set(result[block]) == {'original', 'overlap'}
        for grid, output in result[block].items():
            path, receipt = _product(reg, 'predict', fold, arm+'-'+field, grid+'.npy')
            assert receipt['thresholds'][grid] == cutoffs[block][fold][grid]
            prior = np.load(path, mmap_mode='r', allow_pickle=False)[core]
            i = output['folds'].index(fold)
            np.testing.assert_array_equal(output['scores'][i][core], prior)
            np.testing.assert_array_equal(output['decisions'][i][core], prior >= receipt['thresholds'][grid])
            for key in ('scores', 'decisions', 'mask', 'fraction'):
                a = output[key]
                assert isinstance(a, np.memmap) and a.shape[-2:] == image.shape
                assert a.dtype == (np.float32 if key in ('scores', 'fraction') else np.bool_)


def _direct_grids(image, encoder, stride, batch):
    """Independently materialize complete token grids like the original fixed study."""
    import torch

    positions = grid_features.origins(image.shape, 0, stride)
    index = {p: i for i, p in enumerate(positions)}
    original = [index[p] for p in vit.tile_origins(image.shape)]
    padded = np.pad(image, vit.HALO+vit.CORE, mode='reflect')
    start, stop = vit.RECIPE['token_crop']
    tensors = {6: [], 12: []}
    mean = torch.tensor([.485, .456, .406]).reshape(1, 3, 1, 1)
    std = torch.tensor([.229, .224, .225]).reshape(1, 3, 1, 1)
    with torch.inference_mode():
        for i in range(0, len(positions), batch):
            tiles = []
            for y, x in positions[i:i+batch]:
                y, x = y+vit.CORE, x+vit.CORE
                tiles.append(torch.from_numpy(padded[y:y+vit.TILE, x:x+vit.TILE].copy()))
            pixels = torch.stack(tiles).float()[:, None] / 255
            middle, _, final = encoder.get_intermediate_layers(
                (pixels.expand(-1, 3, -1, -1)-mean)/std, n=[5, 8, 11], norm=True, reshape=True)
            for block, tensor in ((6, middle), (12, final)):
                tensors[block].append(tensor[:, :, start:stop, start:stop].contiguous().numpy())
    for block, parts in tensors.items():
        dense = np.concatenate(parts)
        yield block, dense[original], dense


def test_batched_rectangular_views_match_every_original_readout_and_vote(released):
    _, _, raw, pitch, encoder, _, states, cutoffs = released
    stride = vit.CORE//2
    image = raw[:vit.CORE+stride+1, :vit.CORE+1]
    batch = 5  # crosses row boundaries and leaves a partial final batch
    result = serial.predict(image, encoder, states, pitch=pitch, cutoffs=cutoffs, stride=stride, batch=batch)
    for block, original, dense in _direct_grids(image, encoder, stride, batch):
        folds = tuple(sorted(states[block]))
        for i, fold in enumerate(folds):
            expected = five_models.both(image, pitch, original, dense, states[block][fold], 'tanh', stride)
            for grid, logits in expected.items():
                output = result[block][grid]
                assert output['folds'] == folds
                np.testing.assert_array_equal(output['scores'][i], logits)
                np.testing.assert_array_equal(output['decisions'][i], logits >= cutoffs[block][fold][grid])
        for output in result[block].values():
            votes = np.count_nonzero(output['decisions'], axis=0)
            np.testing.assert_array_equal(output['fraction'], (votes/len(folds)).astype(np.float32))
            np.testing.assert_array_equal(output['mask'], votes > len(folds)//2)


def test_unmatched_spacings_and_incomplete_fold_receipts_are_rejected(released):
    _, _, raw, pitch, encoder, _, states, cutoffs = released
    args = dict(stride=vit.CORE//2, batch=1)
    other_pitch = next(r['image']['axis_i_step_nm'] for r in MARKED.values()
                       if r['image']['axis_i_step_nm'] != pitch)
    with pytest.raises(ValueError, match='Anisotropic'):
        serial.predict(raw, encoder, states, pitch=(pitch, other_pitch), cutoffs=cutoffs, **args)
    incomplete = {block: dict(rows) for block, rows in cutoffs.items()}
    incomplete[12].pop(next(iter(incomplete[12])))
    with pytest.raises(ValueError, match='folds'):
        serial.predict(raw, encoder, states, pitch=pitch, cutoffs=incomplete, **args)
