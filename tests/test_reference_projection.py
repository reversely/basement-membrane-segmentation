"""Projection arithmetic on the released TEM features, with no query drawing access."""
from collections import Counter, defaultdict
import json
from math import fsum

import numpy as np
import pytest

from interplane import reference_projection as projection
from nomad_harness import encoder, grid_features, head_models
from nomad_harness.data import MANIFEST, MARKED
from nomad_harness.trial_control import digest, sha256
from test_frontier_models import _product, _release


SHAPE = tuple(MANIFEST['shape_yx'])
STRIDE = encoder.CORE//2


@pytest.fixture(scope='module')
def material():
    reg, result = _release('five-joint-t28-0')
    source = reg['design']['sources']['depth']
    layer, _ = _release(source['trial'])
    assert digest(layer) == source['registration'] and source['arm'] == 'middle'
    query = 'T05'
    fold = MARKED[query]['group']
    path, receipt = _product(layer, 'feature', fold, query, source['arm']+'.npy')
    assert sha256(path) == receipt['hashes'][source['arm']]
    tokens = np.load(path, mmap_mode='r', allow_pickle=False)
    # One source in T24 and two in T32 makes pooling over fields observably
    # different from the required equal weighting of acquisition groups.
    rows, banks, groups = {}, {}, {}
    for field in ('T26', 'T38', 'T39'):
        assert field in reg['inputs'][fold]['train'] and MARKED[field]['group'] != fold
        path, proof = _product(reg, 'prepare', fold, field, 'rows.npz')
        assert result['fits'][fold]['course-depth-examples-head']['inputs'][field] == proof
        with np.load(path, allow_pickle=False) as data:
            indices, labels = data['indices'], data['labels']
            features = data['depth'][:, head_models.NATIVE:].copy()
        pitch = MARKED[field]['image']['axis_i_step_nm']
        rows[field] = indices, labels, features, path
        banks[field] = projection.make_bank(field, SHAPE, pitch, indices, labels, features)
        groups[field] = MARKED[field]['group']
    assert sorted(Counter(groups.values()).values()) == [1, 2]
    return rows, banks, groups, tokens


def test_prototypes_preserve_class_core_and_every_training_coordinate(material, tmp_path):
    rows, banks, _, _ = material
    for field, bank in banks.items():
        indices, labels, features, _ = rows[field]
        y, x = np.unravel_index(indices, SHAPE)
        unit = features.astype(np.float64)
        unit /= np.linalg.norm(unit, axis=1, keepdims=True)
        np.testing.assert_array_equal(np.sort(bank.indices), np.sort(indices))
        for p, (top, left) in enumerate(bank.cores):
            select = ((y >= top) & (y < top+encoder.CORE) & (x >= left) & (x < left+encoder.CORE)
                      & (labels == bank.labels[p]))
            members = bank.indices[bank.offsets[p]:bank.offsets[p+1]]
            np.testing.assert_array_equal(members, np.sort(indices[select]))
            mean = unit[select].mean(axis=0)
            np.testing.assert_allclose(bank.vectors[p], mean/np.linalg.norm(mean), rtol=1e-6, atol=1e-8)
        path = tmp_path/(field+'.npz')
        projection.save_bank(bank, path)
        restored = projection.load_bank(path)
        reordered = projection.make_bank(field, SHAPE, bank.pitch_nm, indices[::-1], labels[::-1], features[::-1])
        for comparable in (restored, reordered):
            assert (comparable.field, comparable.shape, comparable.pitch_nm) == (field, SHAPE, bank.pitch_nm)
            for key in ('labels', 'cores', 'vectors', 'offsets', 'indices'):
                array = getattr(comparable, key)
                assert not array.flags.writeable
                np.testing.assert_array_equal(array, getattr(bank, key))


@pytest.fixture(scope='module')
def projected(material, tmp_path_factory):
    _, banks, groups, tokens = material
    trace = tmp_path_factory.mktemp('nearest')
    return *projection.project(tokens, SHAPE, STRIDE, banks, groups, trace), trace


def _direct(tokens, banks, groups, y, x):
    """Independent scalar cosine lookup and field-then-group averaging per token."""
    views = []
    for i, (top, left) in enumerate(grid_features.origins(SHAPE, 0, STRIDE)):
        if not (0 <= y-top < encoder.CORE and 0 <= x-left < encoder.CORE):
            continue
        pos = np.array([y-top, x-left], dtype=np.float32)
        uv = (pos+encoder.HALO+.5)*np.float32(1/grid_features.TOKEN)-.5-encoder.RECIPE['token_crop'][0]
        iy, ix = np.floor(uv).astype(int)
        dy, dx = uv-[iy, ix]
        value = np.zeros(2)
        for j, wy in enumerate((1-dy, dy)):
            for k, wx in enumerate((1-dx, dx)):
                raw = tokens[i, :, iy+j, ix+k].astype(float)
                query = raw/np.linalg.norm(raw)
                by_region = defaultdict(list)
                for field, bank in banks.items():
                    cos = np.einsum('ij,j->i', bank.vectors, query)
                    painted, other = cos[bank.labels], cos[~bank.labels]
                    by_region[groups[field]].append([painted.max()-other.max(), painted.mean()-other.mean()])
                means = [np.mean(fields, axis=0) for fields in by_region.values()]
                value += wy*wx*np.mean(means, axis=0)
        views.append(value)
    return np.mean(views, axis=0)


def test_real_maps_match_scalar_cosines_at_seams_overlaps_and_partial_cores(material, projected):
    _, banks, groups, tokens = material
    nearest, mean, _ = projected
    assert all(a.dtype == np.float32 and a.shape == SHAPE and np.isfinite(a).all() for a in (nearest, mean))
    assert not np.array_equal(nearest, mean)
    for y, x in ((0, 0), (STRIDE, STRIDE-1), (encoder.CORE-1, encoder.CORE),
                 (SHAPE[0]-1, SHAPE[1]-1)):
        expected = _direct(tokens, banks, groups, y, x)
        np.testing.assert_allclose([nearest[y, x], mean[y, x]], expected, atol=2e-6, rtol=0)
    replay = projection.project(tokens, SHAPE, STRIDE, dict(reversed(list(banks.items()))), groups)
    for old, new in zip((nearest, mean), replay, strict=True):
        np.testing.assert_array_equal(old, new)


def test_pixel_trace_reconstructs_native_score_and_identifies_real_members(material, projected):
    _, banks, groups, tokens = material
    nearest, _, trace = projected
    views = grid_features.origins(SHAPE, 0, STRIDE)
    for y, x in ((0, 0), (STRIDE, STRIDE), (SHAPE[0]-1, SHAPE[1]-1)):
        rows = projection.trace_pixel(trace, banks, groups, SHAPE, STRIDE, y, x)
        assert rows == json.loads(json.dumps(rows, allow_nan=False))
        assert np.float32(fsum(r['contribution'] for r in rows)) == nearest[y, x]
        tied = defaultdict(list)
        for row in rows:
            field = row['field']
            bank, p = banks[field], row['prototype']
            ty, tx = row['token']
            raw = tokens[views.index(tuple(row['view'])), :, ty, tx].astype(float)
            cos = np.einsum('ij,j->i', bank.vectors, raw/np.linalg.norm(raw))
            assert bank.labels[p] == (row['class'] == 'painted') == (row['weight'] > 0)
            assert row['similarity'] == pytest.approx(cos[p], abs=2e-6)
            assert row['similarity'] == pytest.approx(cos[bank.labels == bank.labels[p]].max(), abs=2e-6)
            assert row['contribution'] == row['weight']*row['similarity']
            assert row['group'] == groups[field] and row['pitch_nm'] == bank.pitch_nm
            assert row['token_pitch_nm'] == grid_features.TOKEN*bank.pitch_nm
            assert row['core'] == bank.cores[p].tolist()
            assert row['indices'] == bank.indices[bank.offsets[p]:bank.offsets[p+1]].tolist()
            assert row['coordinates'] == [list(divmod(idx, bank.shape[1])) for idx in row['indices']]
            tied[tuple(row['view']), ty, tx, field, row['class']].append(row)
        for records in tied.values():
            assert len(records) == len({r['prototype'] for r in records}) == records[0]['ties']
            assert len({(r['similarity'], r['weight']) for r in records}) == 1
        for field, group in groups.items():
            positive = fsum(r['weight'] for r in rows if r['field'] == field and r['class'] == 'painted')
            assert positive == pytest.approx(1/(len(set(groups.values()))*Counter(groups.values())[group]))


def test_reject_incomplete_and_unrelated_real_material(material, projected):
    rows, banks, groups, tokens = material
    _, _, trace = projected
    field = next(iter(banks))
    indices, labels, features, path = rows[field]
    with pytest.raises(ValueError, match='schema'):
        projection.load_bank(path)
    with pytest.raises(ValueError, match='painted and unmarked'):
        projection.make_bank(field, SHAPE, banks[field].pitch_nm, indices[labels], labels[labels], features[labels])
    with pytest.raises(ValueError, match='complete dense'):
        projection.project(tokens[:-1], SHAPE, STRIDE, banks, groups)
    subset = {f: b for f, b in banks.items() if f != field}
    with pytest.raises(ValueError, match='exactly'):
        projection.project(tokens, SHAPE, STRIDE, subset, groups)
    with pytest.raises(ValueError, match='Trace'):
        projection.trace_pixel(trace, subset, {f: groups[f] for f in subset}, SHAPE, STRIDE, 0, 0)
