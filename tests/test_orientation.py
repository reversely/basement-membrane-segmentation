"""Use real held groups and frozen native data to check an exact encoder axis exchange."""
import numpy as np
import pytest

from interplane import orientation_design as design, orientation_projection as projection
from interplane import serial, transfer_heads, verified_panel
from nomad_harness import encoder, five_models, fixed_board, grid_features, trial_measure
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read

SEED = 'five-split-depth'


def test_numerical_trigger_preserves_repeated_recall_and_omission_losses():
    reg,r = design.evidence_design.parent(SEED)
    proof = design.motivation(reg,r)
    assert proof['eligible'] and proof['joint_gains']==sorted(GROUPS)
    assert proof['losses']==['T01','T28']
    for grid in reg['design']['grids']:
        a,b = [grid+'-'+k for k in ('late',reg['design']['baseline'])]
        control = fixed_board.paired(r['fields'],a,b)
        assert proof['against_middle'][grid]['delta']==control['delta']
        assert proof['against_middle'][grid]['omission_nm']>0
        assert all(control['regions'][g]['delta']['recall']<0 for g in proof['losses'])


def test_view_identity_includes_every_native_origin():
    shape = tuple(MANIFEST['shape_yx'])
    reg = read(PUBLIC/SEED/'registration.json')
    for f,meta in MARKED.items():
        record = projection.identity(f,reg['encoder'])
        positions,subset = projection.layout(shape)
        assert positions==grid_features.origins(shape,0,encoder.CORE//2)
        assert [positions[i] for i in subset]==encoder.tile_origins(shape)
        assert record['image']==meta['image']['sha256_uint8_c_order']
        assert record['views']==len(positions) and record['original']==len(subset)
        assert record['origins']==digest(positions) and record['original_indices']==digest(subset)


def test_encoder_support_and_exact_acquired_tokens_for_interior_overlap_and_partial_core():
    if not (PRIVATE/SEED/'ledger.sqlite').is_file():
        pytest.skip('Requires the released acquisition, original caches and pretrained encoder')
    import torch

    panel,result,context = verified_panel.load(SEED)
    d = panel['design']
    frozen = transfer_heads.bind(d['source_trial'],dict(zip(serial.BLOCKS,(d['baseline'],d['alternate']),strict=True)))
    assert frozen.identity['release']==panel['outcome'] and frozen.identity['encoder']==panel['encoder']
    data = verified_panel.training(panel,context)
    field = next(iter(result['fields']))
    image,pitch = trial_measure.clean(data.config,field)
    positions,subset = projection.layout(image.shape)
    padded = projection.reflected(image)
    assert projection.identity(field,frozen.encoder_digest)['pitch']==pitch
    m6,m6dense,_ = data.model.depth(field)
    m12,m12dense,_ = five_models.features(data.config,field,image)
    model = encoder.load_encoder(frozen.encoder_path,frozen.encoder_digest)
    pad = encoder.CORE+encoder.HALO
    source = np.pad(image,pad,mode='reflect')
    for i in [0,1,subset[len(subset)//2],len(positions)-1]:
        y,x = positions[i]
        start_y,start_x = y+pad-encoder.HALO,x+pad-encoder.HALO
        crop = source[start_y:start_y+encoder.TILE,start_x:start_x+encoder.TILE]
        np.testing.assert_array_equal(crop,padded.T[x:x+encoder.TILE,y:y+encoder.TILE].T)
        with torch.inference_mode():
            raw = serial._tokens(model,padded,[(y,x)])
        for b,original,dense in ((6,m6,m6dense),(12,m12,m12dense)):
            np.testing.assert_array_equal(raw[b][0],dense[i])
            if i in subset:
                np.testing.assert_array_equal(dense[i],original[subset.index(i)])
