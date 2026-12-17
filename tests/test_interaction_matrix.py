"""Exercise the eligibility rule and training-assignment receipt on the actual measured cohort."""
from pathlib import Path

import pytest

from nomad_harness.cycle import PLANS
from nomad_harness.matrix_design import groups, subsets
from nomad_harness.matrix_trial import Matrix, committed
from nomad_harness.trial_control import PRIVATE, ROOT, read


def designs():
    path = PLANS/'model-investigations'
    return groups(read(path/'plan.json'),read(path/'combinations.json'))


def test_matched_interactions_enumerate_every_subset():
    assert designs()
    for v in designs().values():
        count = len(v['factors'])
        assert len(v['cells'])==2**count
        assert list(map(tuple,v['cells'].values()))==list(subsets(v['factors']))
        for r in v['factors'].values():
            assert r['eligible'] and len(r['within'])>=2 and min(r['gains'].values())>0
        assert v['fits']==(2**count-count-1)*len(next(iter(v['factors'].values()))['comparisons']['parent']['regions'])


def test_real_matrix_inputs_match_both_standalone_weight_vectors(tmp_path):
    for group in designs().values():
        root = ROOT/'.nomad'/group['study']
        if not root.exists():
            pytest.skip('Requires the original recorded comparison states')
        op = Matrix(root,read(root/'config.json'),dict(seed_offset=group['offset'],search=group['search']),group)
        op.stored = {k:committed(v['trial'],('feature',)) for k,v in group['factors'].items()}
        fold = sorted(op.parents)[0]
        first = op.parents[fold]['receipt']['train_fields'][0]
        info = op.prepare(fold,first,tmp_path)
        assert set(info)=={'original',*(set(group['factors'])-{'head'})}
        with pytest.raises(ValueError,match='Disallowed'):
            op.prepare(fold,op.folds[fold][0],tmp_path)
