"""Check archived evidence and role boundaries without re-fitting or predicting."""
import json
from pathlib import Path
from statistics import mean

import pytest

from nomad_harness.course_trial import fit, longest_missed, partition, predict
from nomad_harness.data import GROUPS, ROOT, study_field
from nomad_harness.grid_inference import verified_score


def test_training_and_validation_partitions_match_saved_parent():
    records = json.loads((ROOT/'artifacts'/'reports'/'inner01'/'inner-receipts.json').read_text())
    for fold in GROUPS:
        if fold == 'T28':
            with pytest.raises(ValueError):
                partition('T28', fold)
            continue
        parent = records[f'inner/T28/{fold}/W+E/0']
        training, validation = partition('T28', fold)
        assert training == parent['train_fields']
        assert validation == parent['validation_fields']
        assert set(training).isdisjoint(validation)


def test_length_measure_reproduces_both_draws():
    run = ROOT/'.nomad'/'inner01'
    if not (run/'grid-repeat'/'T28'/'overlap'/'results.json').exists():
        pytest.skip('Requires local saved grid score maps')
    directory = ROOT/'docs'/'progress'/'literature'/'morphology'/'rounds'/'missed-course'
    lengths = json.loads((directory/'lengths.json').read_text())
    data = Path(json.loads((run/'config.json').read_text())['data_root'])
    for phase, path, key in [('inner','grid-actions','calibration'),('confirmation','grid-repeat','outputs')]:
        original = json.loads((run/path/'T28'/'overlap'/'results.json').read_text())[key]
        for group, fold in original.items():
            prior = lengths['draws'][phase]['regions'][group]['fields']
            for field, source in fold['fields'].items():
                _, truth, pitch = study_field(field, data)
                mask = verified_score(run, field, source) >= fold['threshold']
                assert longest_missed(mask, truth, pitch) == mean(prior[field]['overlap']['per_chain_longest_nm'])


def test_unknown_assignment_and_sealed_inference_are_denied(tmp_path):
    config = dict(scope='development')
    with pytest.raises(ValueError, match='assignment'):
        fit(config, 'T28', 'T01', 'uniform', 0, None, tmp_path, print)
    parent = json.loads((ROOT/'artifacts'/'reports'/'inner01'/'inner-receipts.json').read_text())[
        'inner/T28/T01/W+E/0']
    (tmp_path/'model.json').write_text(json.dumps(dict(parent, search='T28', variant='course')))
    with pytest.raises(ValueError, match='outside'):
        predict(config, 'T28', tmp_path, None, tmp_path)
