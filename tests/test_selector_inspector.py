"""Use only released TEM windows and their actual local receipts."""
import json

import numpy as np
import pytest

from interplane import context_ranking as ranking
from interplane.paths import locations
from interplane.selector_inspector import windows
from nomad_harness.data import MANIFEST, MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


NAME = 'censored-tem-ranking'
RELEASE = PUBLIC/NAME/'results.json'
FIELDS = MANIFEST['fields']
LOCAL = RELEASE.is_file() and (PRIVATE/NAME/'ledger.sqlite').is_file()


def test_requires_a_named_acquisition_and_local_ranking_release():
    with pytest.raises(ValueError, match='Unknown TEM acquisition'):
        windows(ROOT, NAME, '../'+next(iter(FIELDS)))
    with pytest.raises(PermissionError):
        windows(ROOT, 'native-flank-boundaries', next(iter(MARKED)))
    if not LOCAL:
        with pytest.raises(PermissionError):
            windows(ROOT, NAME, next(iter(FIELDS)))


@pytest.mark.skipif(not LOCAL, reason='Needs the released ranking panel and completed local ledger')
@pytest.mark.parametrize('field', [next(iter(MARKED)), next(f for f in FIELDS if f not in MARKED)])
def test_native_pixels_sampling_order_and_ties_match_the_released_field(field):
    if not (locations()['data']/FIELDS[field]['image']['path']).is_file():
        pytest.skip('Needs the audited native acquisition')
    result = read(RELEASE)['results']
    view = windows(ROOT, NAME, field)
    raw, drawing, _ = study_field(field, locations()['data'])
    assert json.loads(json.dumps(view, allow_nan=False)) == view
    assert view['seal'] == result['seal']
    assert view['summary'] == result['summary']['fields'].get(field)
    assert view['scored'] == (drawing is not None)
    assert view['rankings'] == result['predictions'][field]['rankings']
    assert [w['id'] for w in view['windows']] == view['rankings']['w']['order']
    for w in view['windows']:
        x, y = w['crop_origin']
        h, b = np.shape(w['pixels'])
        assert w['pixels'] == raw[y:y+h, x:x+b].tolist()
        assert not set(w['visible']).intersection(w['withheld'])
        target = w['target']
        assert set(target['rows']) <= set(w['withheld'])
        for arm in ranking.ARMS:
            rank = view['rankings'][arm]
            position = w['arms'][arm]
            assert rank['order'][position['rank']-1] == w['id']
            assert position['selected'] == (w['id'] in rank['selected'])
            assert position['at_cutoff'] == (position['strength'] == rank['cutoff'])
            assert position['cutoff_tie'] == bool(set(rank['at']) - set(rank['selected']))
        if drawing is None:
            assert w['sample'] is w['marks'] is None
            continue
        assert w['marks'] == drawing[y:y+h, x:x+b].tolist()
        left, right = target['columns']
        area = drawing[target['rows'], left:right+1]
        assert w['sample'] == result['samples'][field][w['id']]
        assert w['sample']['pixels'] == area.size
        assert w['sample']['marked'] == int(area.sum())
        assert w['sample']['hit'] == bool(area.any())
