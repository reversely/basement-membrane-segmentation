"""Only the previously released TEM geometry and original final order are inspected."""
import json

import pytest

from interplane import flank_alignment as alignment
from nomad_harness.data import MANIFEST
from nomad_harness.trial_control import PUBLIC, digest, read


@pytest.fixture(scope='module')
def source():
    folder = PUBLIC/'censored-tem-ranking'
    if not (folder/'results.json').is_file():
        pytest.skip('Requires the released ranking witnesses')
    reg, release = read(folder/'registration.json'), read(folder/'results.json')
    result = release['results']
    assert release['registration'] == digest(reg)
    assert release['result_digest'] == digest(result)
    assert result['seal'] == digest(result['predictions'])
    return reg['inputs'], result


def test_all_registered_strips_exclude_hidden_rows_and_span_the_native_target(source):
    inputs, result = source
    assert inputs.keys() == result['predictions'].keys() == MANIFEST['fields'].keys()
    for field, record in inputs.items():
        packet = result['predictions'][field]
        geo = alignment.geometry(record, packet)
        assert json.loads(json.dumps(geo, allow_nan=False)) == geo
        assert len(geo['sites']) == record['footprint']['eligible']
        hidden = set(record['footprint']['withheld'])
        for key,s in geo['sites'].items():
            support = s['upper'] + s['lower']
            assert len(set(support)) == 2*geo['rows_per_flank']
            assert not hidden.intersection(support)
            assert set(s['rows']) <= hidden
            assert s['columns'][1]-s['columns'][0]+1 == geo['length'] > 1
            if field in result['samples']:
                obs = result['samples'][field][key]
                for k in ('rows','origin','columns'):
                    assert s[k] == obs[k]


def test_released_final_ranking_keeps_coordinate_ties_and_review_budget(source):
    inputs, result = source
    for f,p in result['predictions'].items():
        final = p['rankings']['final']
        order = alignment._order(p['sites'], final['scores'], inputs[f]['footprint']['selected'])
        assert order == final
        assert order['selected'] == order['order'][:4]
        for tie in order['ties']:
            points = [tuple(map(int,k.split('-'))) for k in tie]
            assert points == sorted(points)


def test_reject_pairing_a_released_packet_with_another_field(source):
    inputs, result = source
    f, other, *_ = inputs
    with pytest.raises(ValueError, match='Changed candidate'):
        alignment.geometry(inputs[f],result['predictions'][other])
