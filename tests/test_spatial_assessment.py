"""Recompute both grid contrasts from a real release without exposing new predictions."""
from statistics import mean

import pytest

from interplane import spatial_assessment as assessment
from nomad_harness import fixed_board
from nomad_harness.data import GROUPS
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, read


@pytest.mark.parametrize('grid', GRIDS)
def test_field_contrasts_and_leave_one_out_reproduce_the_released_split(grid):
    results = read(PUBLIC/'five-split-depth'/'results.json')['results']
    fields = results['fields']
    split, late = key('split', grid), key('late', grid)
    controls = results if grid == 'overlap' else results['original']
    before, after, distances = {}, {}, {}
    for f, row in fields.items():
        assessment._check_controls(row, row, grid)
        before[f] = row['metrics'][late]['whole']
        after[f] = row['metrics'][split]['whole']
        distances[f] = row['extra'][split] - row['extra'][late]
    contrast = assessment._contrast(before, after)
    assert contrast['estimate'] == controls['comparisons'][late]['estimate']
    for group in GROUPS:
        kept = {f: row for f, row in fields.items() if assessment.MARKED[f]['group'] != group}
        remaining = fixed_board.paired(kept, split, late, set(GROUPS) - {group})
        assert contrast['without'][group] == pytest.approx(remaining['delta']['dice'], abs=1e-14)
    assert assessment._length(distances)['mean'] == mean(
        mean(distances[f] for f in fields if assessment.MARKED[f]['group'] == g) for g in GROUPS)
    with pytest.raises(ValueError, match='Frozen field'):
        assessment._check_controls(fields['T28'], fields['T46'], grid)


def test_released_fields_on_a_single_grid_cannot_support_advancement():
    fields = read(PUBLIC/'five-split-depth'/'results.json')['results']['fields']
    with pytest.raises(ValueError, match='each grid'):
        assessment.summarize({f: {'overlap': row} for f, row in fields.items()}, None)
