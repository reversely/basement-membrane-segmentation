"""Use the registered factorial and the committed five-region evidence, never artificial scores."""
import pytest

from nomad_harness import five_trial, transfer_design, transfer_measure
from nomad_harness.cycle import PLANS
from nomad_harness.data import GROUPS
from nomad_harness.matrix_design import cell, subsets
from nomad_harness.transfer_trial import Transfer
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


def matrices():
    return [read(r) for r in PUBLIC.glob('joint-*/registration.json')]


def test_full_and_overlapping_subsets_share_one_reservation_each():
    for p in matrices():
        g = p['matrix']
        policy,_ = transfer_design.policy(PLANS/p['design']['cycle'])
        order = [k for k,parts in g['cells'].items() if len(parts)>1]
        a = transfer_design.allocation(g['cells'],order)
        assert a['arms']==sorted(order)
        assert len(order)*len(GROUPS)==a['fits']<=policy['max_fits']
        for k in order:
            parts = set(g['cells'][k])
            assert set(a['controls'][k])=={'archive','linear',*g['factors'],*(cell(parts-{i}) for i in parts)}
            assert k not in a['controls'][k]
        with pytest.raises(ValueError,match='Only combinations'):
            transfer_design.allocation(g['cells'],[g['best_single']])


def test_released_screen_rebuilds_every_accepted_decision_from_counts():
    paths = list(PUBLIC.glob('joint-*/results.json'))
    if not paths:
        pytest.skip('Waiting for the first complete factorial release')
    for path in paths:
        r = read(path)['results']
        s = transfer_design.screen(path.parent.name)
        assert sorted(s['admitted'])==r['accepted']
        assert all(row['minimum']>0 for row in s['eligible'].values())
        assert s['primary']==min(s['eligible'],key=lambda k:(-s['eligible'][k]['minimum'],k),default=None)


def test_common_fold_rows_and_verified_control_receipts(tmp_path):
    for p in matrices():
        g = p['matrix']
        available = {k:'five-'+v['trial'] for k,v in g['factors'].items()
                     if (PUBLIC/('five-'+v['trial'])/'results.json').exists()}
        if len(available)<2 or not all((PRIVATE/name/'ledger.sqlite').exists() for name in available.values()):
            pytest.skip('Requires two real five-region releases and their local ledgers')
        sources = transfer_design.source_inputs(dict(singles=available))
        assignment = transfer_design.allocation(g['cells'],[cell(sources)])
        first = next(iter(available.values()))
        d,_,config,benchmark,_ = five_trial.setup(first)
        worker = Transfer(dict(d,sources=sources,arms=assignment['arms'],limits=dict(max_fits=assignment['fits'])),
                          config,benchmark['plan']['folds'])
        worker.load_sources()
        fold,f = worker.jobs[0]
        for grid in five_trial.GRIDS:
            maps,expected = transfer_measure.existing(worker,fold,f,grid)
            assert set(expected)==set(maps)=={grid+'-'+k for k in ['archive','linear',*sources]}
        training = worker.folds[fold]['train'][0]
        log = worker.prepare(fold,training,tmp_path)
        assert set(log)=={'original',*(set(sources)-{'head'})}
        with pytest.raises(ValueError,match='validation'):
            worker.prepare(fold,f,tmp_path)
