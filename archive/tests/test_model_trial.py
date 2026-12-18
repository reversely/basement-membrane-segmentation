"""Check the new model decisions against the committed field measurements and trial plans."""
import pytest

from nomad_harness.model_trial import decide, options
from nomad_harness.trial_control import PUBLIC, bind, read


@pytest.mark.parametrize('trial', ('nonlinear-head','encoder-depth','example-selection'))
def test_complete_pair_is_registered(trial):
    record = read(PUBLIC/trial/'registration.json')
    d = record['design']
    operator,methods,arms,endpoint = options(d['operator'])
    assert arms==d['arms'] and endpoint==record['additional_endpoint']
    assert record['review']==bind(trial,{})['review']
    assert len(record['inputs'])*len(arms)==d['limits']['max_fits']
    for group,item in record['inputs'].items():
        assert group!=d['search'] and not set(item['receipt']['train_fields']) & item['receipt']['fields'].keys()


def test_positive_dice_cannot_substitute_for_a_declared_mechanism():
    pairs = read(PUBLIC/'course-weighting'/'results.json')['results']['comparisons']
    assert decide(pairs,None)==dict(mask_gain=True,mechanism_gain=None,prediction_met=True)
    assert not decide(pairs,'precision')['prediction_met']
    with pytest.raises(ValueError,match='controls'):
        decide({'parent':pairs['parent']},None)
