"""Read the real published reference trace, without training or projecting."""
from collections import Counter, defaultdict
import json
from math import fsum
from pathlib import Path

import numpy as np
import pytest

from interplane.reference_inspector import inspect_pixel
from nomad_harness import image_progress
from nomad_harness.data import MANIFEST, MARKED, ROOT
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


PLAN = read(PUBLIC.parent/'cycles'/'training-references'/'plan.json')
NAME = PLAN['policy']['experiments']['references']['trial']
FIELD = next(iter(MARKED))


def test_inspector_rejects_foreign_comparisons_fields_and_coordinates():
    with pytest.raises(PermissionError):
        inspect_pixel(ROOT, PLAN['seeds'][0], FIELD, 0, 0)
    unmarked = next(field for field in MANIFEST['fields'] if field not in MARKED)
    with pytest.raises(PermissionError):
        inspect_pixel(ROOT, NAME, unmarked, 0, 0)
    h, w = MANIFEST['shape_yx']
    for y,x in ((-1,0),(0,w),(h,0),(False,0),(0,0.5)):
        with pytest.raises(ValueError, match='native acquisition'):
            inspect_pixel(ROOT, NAME, FIELD, y, x)


def test_inspector_preserves_publication_barrier():
    if (PUBLIC/NAME/'results.json').is_file() and (PRIVATE/NAME/'ledger.sqlite').is_file():
        pytest.skip('The original study has been released on this machine')
    with pytest.raises(PermissionError, match='published local result'):
        inspect_pixel(ROOT, NAME, FIELD, 0, 0)


def test_released_native_overlap_pixel():
    if not (PUBLIC/NAME/'results.json').is_file() or not (PRIVATE/NAME/'ledger.sqlite').is_file():
        pytest.skip('Requires the published reference comparison and its local ledger')
    root, design, record, identity = image_progress.release(ROOT, NAME)
    config = ROOT/'.nomad'/design['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the original acquisition configuration')
    inputs = Path(read(config)['data_root'])
    results = record['results']
    # A genuine held query with no same-pitch training source exercises
    # physical calibration in addition to the overlap interpolation.
    field = next(f for f,q in results['queries'].items() if not q['matched_pitch'])
    query = results['queries'][field]
    for f in [field, *query['sources']]:
        if not all((inputs/MARKED[f][k]['path']).is_file() for k in ('image','drawing')):
            pytest.skip('Missing original TEM images or drawings for '+f)
    y = x = query['stride']
    payload = inspect_pixel(ROOT, NAME, field, y, x)
    assert payload == json.loads(json.dumps(payload, allow_nan=False))
    assert payload['registration'] == identity
    assert payload['trace_sha256'] == query['trace']
    assert payload['pitch_nm'] == MARKED[field]['image']['axis_i_step_nm']
    assert payload['fold'] == MARKED[field]['group']
    assert set(payload['arms']) == {'overlap-nearest','overlap-local'}
    _,_,directory = image_progress.prediction_receipt(root,design,identity,field,'nearest')
    for label, arm in payload['arms'].items():
        stored = np.load(directory/(label+'.npy'), mmap_mode='r', allow_pickle=False)
        assert arm['score'] == float(stored[y,x])
        assert arm['cutoff'] == query['thresholds'][label]
        assert arm['selected'] == bool(stored[y,x] >= arm['cutoff'])
    rows = payload['contributions']
    assert payload['nearest_sum'] == fsum(row['contribution'] for row in rows)
    assert float(np.float32(payload['nearest_sum'])) == payload['arms']['overlap-nearest']['score']
    assert set(payload['totals']) == set(query['groups']) == {row['field'] for row in rows}
    counts = Counter(query['groups'].values())
    tied = defaultdict(list)
    for row in rows:
        source = row['field']
        assert row['pitch_nm'] == MARKED[source]['image']['axis_i_step_nm'] != payload['pitch_nm']
        assert row['group'] == query['groups'][source] != payload['fold']
        assert row['coordinates'] == [list(divmod(i, payload['shape'][1])) for i in row['indices']]
        assert row['contribution'] == row['weight']*row['similarity']
        tied[source, row['class'], tuple(row['view']), tuple(row['token'])].append(row)
    for choices in tied.values():
        assert len({r['prototype'] for r in choices}) == len(choices) == choices[0]['ties']
    for f,total in payload['totals'].items():
        reference = results['references'][payload['fold']][f]
        assert digest(reference) == query['sources'][f]
        assert total['bank_sha256'] == reference['bank']
        terms = [r for r in rows if r['field'] == f]
        assert total['records'] == len(terms)
        assert total['contribution'] == fsum(r['contribution'] for r in terms)
        for cls, sign in (('painted',1),('unmarked',-1)):
            group = [r for r in terms if r['class'] == cls]
            assert total[cls] == fsum(r['contribution'] for r in group)
            assert fsum(r['weight'] for r in group) == pytest.approx(sign/(len(counts)*counts[total['group']]))
