"""Exercise reporting on released measurements only. No logits, masks or private data needed."""
import pytest

from interplane import evidence_design, field_assessment as assessment, field_centering
from nomad_harness.five_trial import GRIDS, key


@pytest.fixture(scope='module')
def released():
    return evidence_design.parent(field_centering.SOURCE)


@pytest.mark.parametrize('grid', GRIDS)
def test_ratios_reproduce_the_public_field_screen(released, grid):
    reg, results = released
    screen = field_centering.trigger(reg, results)
    for field, row in results['fields'].items():
        counts = {a: row['metrics'][key(a, grid)]['whole'] for a in ('late', 'archive')}
        ratios = assessment._ratios(counts)
        assert ratios['late'] == screen['fields'][field][grid]['ratio']
        assert ratios['archive'] == counts['archive']['predicted'] / counts['archive']['painted']


@pytest.mark.parametrize('grid', GRIDS)
def test_prespecified_fields_report_exact_released_values_even_after_failed_decision(released, grid):
    reg, results = released
    d = reg['design']
    assert not results['prediction_met']
    assert assessment.SENTINELS == {'T38': 'precision', 'T46': 'recall'}
    panel = results if grid == 'overlap' else results['original']
    for f, metric in assessment.SENTINELS.items():
        arms = (d['primary'], d['baseline'], 'late', 'archive')
        item = assessment._sentinel(results['fields'], grid, f, metric, arms, d['primary'], d['baseline'])
        assert item['delta'] == panel['details']['fields'][f][metric]
        assert item['values']['late'] == results['fields'][f]['metrics'][key('late', grid)]['whole'][metric]
        if grid == 'overlap':
            expected = 30697 / 120638 if f == 'T38' else 22737 / 103547
            assert item['values']['late'] == expected


@pytest.mark.parametrize('grid', GRIDS)
def test_reported_units_use_unrounded_parent_dice(released, grid):
    reg, results = released
    panel = results if grid == 'overlap' else results['original']
    effect = panel['comparisons'][key(reg['design']['baseline'], grid)]['estimate']
    omission = panel['details']['omissions']['mean']
    report = assessment._effect(effect['parent'], effect['delta'], omission)
    assert report['relative_dice'] == effect['relative']
    assert report['points']['dice'] == effect['delta']['dice'] * 100
    assert report['omission_nm'] == omission


def test_previous_readouts_cannot_supply_a_calibration_or_partial_release(released):
    _, results = released
    for fold in results['calibration'].values():
        with pytest.raises(ValueError, match='calibration'):
            assessment._policies(fold, fold['late'], 'original')
    with pytest.raises(ValueError, match='both grids'):
        assessment.summarize(results['fields'], results)
