import json

import pytest

from nomad_harness.data import ROOT, GROUPS
from nomad_harness.reproduce import validate_receipts
from nomad_harness.smoothing import ENDPOINTS, check_invariants, paired, placement_trigger


def test_archive_partitions_and_foreign_field():
    archive = ROOT/'artifacts/reports/native02'
    records = json.loads((archive/'receipts.json').read_text())
    methods = json.loads((archive/'config.json').read_text())['methods']
    validate_receipts(records, methods)
    row = next(iter(records.values()))
    row['train_fields'].append(row['validation_fields'][0])
    with pytest.raises(ValueError, match='held-out'):
        validate_receipts(records, methods)


def test_smoothing_pairs_equal_region_means_and_missing_values():
    rows = {}
    for i, group in enumerate(GROUPS[1:]):
        rows[group] = {j: {'a': dict.fromkeys(ENDPOINTS, i/10), 'b': dict.fromkeys(ENDPOINTS, 0.)}
                       for j in range(i+1)}
    assert paired(rows, 'a', 'b')['mean']['dice'] == pytest.approx(.15)
    rows[GROUPS[1]][0]['a']['F'] = None
    result = paired(rows, 'a', 'b')
    assert result['mean']['F'] is None
    assert placement_trigger(result['regions']) == list(GROUPS[2:])
    del rows[GROUPS[1]]
    with pytest.raises(ValueError, match='Incomplete'):
        paired(rows, 'a', 'b')


def test_placement_trigger_and_search_invariants():
    conditions = dict(R=.05, F=None, Err=.01)
    assert placement_trigger({'a':conditions, 'b':{**conditions, 'Err':None}}) == ['a']
    before = dict.fromkeys((*ENDPOINTS, 'area_cutoff', 'reached'), .2)
    check_invariants(before, {**before, 'Err':.1})
    for name in ('R', 'F', 'P', 'dice', 'reached'):
        with pytest.raises(ValueError, match='changed search'):
            check_invariants(before, {**before, name:.3})
