"""Private scheduler and G release checks using the original inner01 maps and grid results."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from nomad_harness import (encoder_triggers, evidence, grid_evaluation, study_build,
                           study_encoder_plan as planner, study_evidence, study_policy, study_products)
from nomad_harness.data import study_field
from nomad_harness.ledger import digest_bytes
from nomad_harness.research import digest
from nomad_harness.study_recipe import Procedure
from nomad_harness.study_roles import Split, verify
from nomad_harness.trial_control import read
from test_encoder_triggers import inputs as archived_inputs, records
from test_study_evidence import LOCAL, SEARCH, inputs
from test_study_policy import archive


def _grid(records, decision, routes=None):
    """Read committed job rows and measured grid fields. No extraction or fitting."""
    search = decision['search']
    config = read(LOCAL/'config.json')
    fields = records['grid'][search+'/results.json']['fields']
    jobs, tokens, partitions = {}, {}, {}
    with closing(sqlite3.connect((LOCAL/'ledger.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
        db.row_factory = sqlite3.Row
        for g, ids in decision['folds'].items():
            jobs[g], tokens[g], partitions[g] = {}, {}, {}
            for m in encoder_triggers.METHODS:
                job = jobs[g][m] = dict(db.execute('SELECT * FROM jobs WHERE key=?',
                                                   (decision['heads'][g][m]['key'],)).fetchone())
                if routes is not None:
                    path = study_products.verify_archive(LOCAL, job['artifact_hash'])
                    with np.load(path, allow_pickle=False) as maps:
                        job['score_hashes'] = {f: digest_bytes(maps[f].tobytes()) for f in ids}
            for f in ids:
                tokens[g][f] = grid_evaluation.token_sources(LOCAL, config, f)
                if routes is not None:
                    partitions[g][f] = routes[g][f]['partition']
                else:
                    image, truth, pitch = study_field(f, Path(config['data_root']))
                    ref = evidence.reference(image, truth, pitch)
                    zones = grid_evaluation.partition(ref, image.shape)
                    partitions[g][f] = encoder_triggers._partition(f, truth, ref, zones)
    result = planner._checked_grid(decision, fields, tokens, partitions, jobs)
    if routes is not None:
        hashes = jobs['T40']['E']['score_hashes']
        hashes['T46'], hashes['T44'] = hashes['T44'], hashes['T46']
        with pytest.raises(ValueError, match='field differs'):
            planner._checked_grid(decision, fields, tokens, partitions, jobs)
    return result


def test_private_assessment_becomes_a_paired_frozen_grid_and_then_closes(inputs, records, archive):
    native = inputs['native']
    diagnostic = study_evidence.diagnose(SEARCH, **inputs)
    response = planner.proposals(SEARCH, diagnostic, native=native)
    verify(json.loads(json.dumps(response, allow_nan=False)))
    brief, = response['briefs']
    plan = response['plans'][brief['id']]
    assert plan['stage'] == 'grid' and plan['fits'] == 0
    assert {v['cause']: v['regions'] for v in brief['support']} == {
        'R_alignment_Q10': ['T40'], 'F_alignment_Q10': ['T40']}
    assert set(plan['arms']) == {'E@7', 'E@14', 'W+E@7', 'W+E@14'}
    assert response['excluded'][0]['family'] == 'N'
    specs = planner.jobs(plan)
    assert len(specs) == 16
    for item in specs:
        arm, split = item['method'], Split(**item['split'])
        recipe = Procedure(**item['procedure'])
        assert item['reuse'] == f'inner/{SEARCH}/{split.fold}/{recipe.method}/0'
        assert split.accepts_frozen(Split(SEARCH, split.fold).__dict__)
        assert recipe.grids == ((int(arm.split('@')[1]), diagnostic['encoder']['core']),)
        assert digest({k: item[k] for k in ('method', 'procedure', 'build')}) == plan['operations'][arm]
        assert brief['arms'][arm]['kind'] == 'map'
        assert brief['arms'][recipe.method]['receipts'][split.fold] == native[item['reuse']]['receipt_digest']
    scheduled = study_policy.schedule(SEARCH, archive['allocation'], response['briefs'])
    assert scheduled['actions'][brief['id']]['state'] == 'missing_probe_bound'
    assert scheduled['reservation'] is None
    assert response == planner.proposals(SEARCH, diagnostic, native=dict(reversed(native.items())))
    with pytest.raises(ValueError, match='benchmark receipts'):
        planner.proposals(SEARCH, diagnostic, native={k: v for k, v in native.items() if k != specs[0]['reuse']})
    grid = _grid(records, diagnostic['encoder'], diagnostic['routes'])
    assert grid['follow']['actions'] == dict(average=[], overlap=[])
    finished = planner.proposals(SEARCH, diagnostic, native=native, grid=grid)
    assert not finished['plans'] and not finished['briefs']
    assert finished['grid'] == grid['receipt']


def test_measured_both_shift_seam_loss_releases_only_overlap(records):
    if not (LOCAL/'ledger.sqlite').is_file():
        pytest.skip('Requires the original inner01 encoder features and committed jobs')
    search = 'T28'
    original = archived_inputs(records, search)
    decision = encoder_triggers.eligibility(search, **original)
    shifts, capacity = planner._support(decision)
    assert shifts and not capacity
    grid = _grid(records, decision)
    assert grid['follow']['actions'] == dict(average=[], overlap=['T32'])
    eligible = planner._follow(decision, grid)
    assert list(eligible) == ['overlap']
    build = study_build.identity(study_build.package())
    brief, plan = planner._comparison(decision, original['native'], build, 'overlap',
                                       eligible['overlap'], {}, grid['follow']['receipt'])
    config = read(LOCAL/'config.json')
    assert study_policy._validate(search, brief, config['worker_timeout_seconds'])['affected'] == ['T32']
    specs = planner.jobs(plan)
    assert len(specs) == 4 and plan['fits'] == 0
    for item in specs:
        assert item['method'] == 'W+E@overlap'
        assert item['reuse'] == f"inner/{search}/{item['split']['fold']}/W+E/0"
        assert Procedure(**item['procedure']).grids == ((0, 112),)
    with pytest.raises(ValueError, match='does not belong'):
        planner._follow(encoder_triggers.eligibility(SEARCH, **archived_inputs(records, SEARCH)), grid)
