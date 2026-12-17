"""Only actual signed proposals can authorize a study using acquired evidence."""
import pytest

from interplane import successor
from nomad_harness.cycle_records import ordered_programs
from nomad_harness.trial_control import digest, read


def proposals():
    for root,plan in ordered_programs():
        for branch,spec in plan['policy'].get('experiments',{}).items():
            folder = root/branch
            report = folder/'followup'/'review.json'
            if report.is_file() and read(report)['review']['action']=='propose':
                yield folder,spec['trial'],read(report)


def test_proposals_link_to_the_measurement_and_the_experimental_question():
    for folder,name,report in proposals():
        v,prompt,schema = successor.binding(folder,name,report)
        assert v==report['review'] and successor.RULE in prompt
        assert set(schema['required'])=={'inputs','reason'}
        if (folder/'followup'/'inputs.json').exists():
            check = successor.verify(folder,name,report)
            assert check['turn']==digest(dict(schema=schema,instructions=prompt))
            assert all(item['evidence'] in v[item['section']] for item in check['classification']['inputs'])
            if check['decision']=='eligible':
                assert successor.require(folder,name)==digest(check)
            else:
                with pytest.raises(PermissionError):
                    successor.require(folder,name)
        else:
            with pytest.raises(FileNotFoundError):
                successor.require(folder,name)


def test_imposed_image_competitor_cannot_authorize_an_experiment():
    trials = {name:(folder,r) for folder,name,r in proposals()}
    if 'native-flank-boundaries' not in trials:
        pytest.skip('No native profile review yet')
    folder,report = trials['native-flank-boundaries']
    if not (folder/'followup'/'inputs.json').is_file():
        pytest.skip('Awaiting the independent input decision')
    decision = successor.verify(folder,'native-flank-boundaries',report)
    assert decision['decision']=='exclude'
    with pytest.raises(PermissionError):
        successor.require(folder,'native-flank-boundaries')
    for other,n,_ in proposals():
        if n!='native-flank-boundaries':
            with pytest.raises(ValueError):
                successor.verify(other,n,report)
