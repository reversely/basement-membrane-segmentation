"""Independent checks on the actual published classifier crossing and its archived jobs."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from interplane import transfer_heads
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, sha256


TRIAL = 'centerline-joint-t28-0'


@pytest.fixture(scope='module')
def released():
    directory = PUBLIC/TRIAL
    if not (directory/'results.json').is_file():
        pytest.skip('Requires the released five-region centerline comparison')
    reg = read(directory/'registration.json')
    record = read(directory/'results.json')
    assert digest(reg) == record['registration']
    assert digest(record['results']) == record['result_digest']
    primary = reg['design']['primary']
    arms = {6: primary, 12: primary.replace('-depth-', '-')}
    return reg, record, arms


def test_all_frozen_parameters_cutoffs_and_receipt_bytes_match_the_release(released):
    pytest.importorskip('torch')
    reg, record, arms = released
    d = reg['design']
    parent = read(PUBLIC/d['source_trial']/'registration.json')
    grid = PRIVATE.parent/parent['design']['grid_study']/'config.json'
    ledger = PRIVATE/TRIAL/'ledger.sqlite'
    if not ledger.is_file() or not grid.is_file() or not (PRIVATE.parent/d['study']/'config.json').is_file():
        pytest.skip('Requires the original completed ledger and both registered encoder configurations')
    config = read(grid)
    if not Path(config['encoder_checkpoint']).is_file():
        pytest.skip('Requires the matching frozen encoder checkpoint')
    bound = transfer_heads.bind(TRIAL, arms)
    identity = bound.identity
    assert set(bound.states) == set(bound.cutoffs) == set(arms)
    assert bound.encoder_path == Path(config['encoder_checkpoint'])
    assert bound.encoder_digest == identity['encoder_digest'] == sha256(bound.encoder_path)
    assert identity['encoder'] == reg['encoder'] == digest(config['encoder_identity'])
    assert identity['trial'] == TRIAL and identity['registration'] == record['registration']
    assert identity['release'] == record['result_digest'] and identity['revision'] == d['revision']
    assert identity['provenance']['parent_registration'] == digest(parent) == reg['parent']
    assert identity['arms'] == {str(k): arm for k, arm in arms.items()}
    encoded = json.dumps(identity, sort_keys=True, allow_nan=False)
    assert json.loads(encoded) == identity and '/' not in encoded and '\\' not in encoded
    assert set(identity['folds']) == set(GROUPS)
    receipt_hashes, state_hashes = set(), set()
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro', uri=True)) as db:
        for fold, proof in identity['folds'].items():
            assert proof['train'] == sorted(f for f in MARKED if MARKED[f]['group'] != fold)
            assert proof['test'] == sorted(f for f in MARKED if MARKED[f]['group'] == fold)
            assert proof['coordinate_digest'] == reg['inputs'][fold]['coordinate_digest']
            for b, arm in arms.items():
                pub = record['results']['fits'][fold][arm]
                head = proof['heads'][str(b)]
                assert head['arm'] == arm
                assert head['state'] == pub['fitted_state_hash'] == pub['calibration']['fitted_state_hash']
                assert head['wire'] == pub['wire']
                assert head['thresholds'] == bound.cutoffs[b][fold] == pub['calibration']['thresholds']
                assert set(head['thresholds']) == {'original', 'overlap'}
                assert set(pub['calibration']['projection_errors']) == set(proof['train'])
                state_hashes.add(head['state'])
                for phase in ('fit', 'calibrate'):
                    key = '/'.join((phase, d['search'], fold, arm, str(d['seed_offset'])))
                    attempt, artifact = db.execute(
                        "SELECT attempt,artifact_hash FROM jobs WHERE key=? AND state='committed'", (key,)
                    ).fetchone()
                    folder = PRIVATE/TRIAL/'work'/key/str(attempt)
                    assert sha256(folder/'receipt.json') == artifact == head[phase]
                    receipt_hashes.add(artifact)
                    if phase == 'fit':
                        path = folder/'artifacts'/'state.npz'
                        assert sha256(path) == head['state']
                        assert sha256(folder/'artifacts'/'wire.npz') == head['wire']
                        with np.load(path, allow_pickle=False) as arrays:
                            for name, array in bound.states[b][fold].items():
                                expected = arrays[name]
                                assert not array.flags.writeable and array.strides == expected.strides
                                assert array.dtype == expected.dtype and array.tobytes() == expected.tobytes()
    assert len(state_hashes) == len(arms)*len(GROUPS) and len(receipt_hashes) == 2*len(state_hashes)


def test_only_the_matched_block_pair_is_admissible(released):
    reg, _, arms = released
    other = next(a for a in reg['design']['admitted'] if a not in arms.values())
    for pair in ({6: arms[12], 12: arms[6]}, {6: arms[6], 12: other}):
        with pytest.raises(ValueError, match='matched final-layer'):
            transfer_heads.bind(TRIAL, pair)


def test_another_real_calibration_cannot_be_reused_for_a_different_fit_or_partition(released):
    reg, record, arms = released
    fold, other = sorted(reg['inputs'])[:2]
    fits = record['results']['fits']
    fit = fits[fold][arms[6]]
    for other_fit in (fits[fold][arms[12]], fits[other][arms[6]]):
        with pytest.raises(ValueError, match='grid calibration'):
            transfer_heads._cutoffs(fit, other_fit['calibration'], reg['inputs'][fold]['train'])
    with pytest.raises(ValueError, match='grid calibration'):
        transfer_heads._cutoffs(fit, fit['calibration'], reg['inputs'][other]['train'])
