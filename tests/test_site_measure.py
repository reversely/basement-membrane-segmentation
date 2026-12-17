"""Reconstruct grid comparisons using native maps from a complete, blocked aggregation only."""
import sqlite3

import pytest

from nomad_harness import site_measure
from nomad_harness.cycle import PLANS
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read


def test_each_grid_anchors_its_own_pairs(tmp_path):
    checked = 0
    for path in PLANS.glob('*/specificity/*/job.json'):
        root,parent = path.parents[2],path.parent.name
        name = read(path)['name']
        ledger = PRIVATE/name/'ledger.sqlite'
        if not ledger.exists() or (PUBLIC/name/'results.json').exists():
            continue
        with sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True) as db:
            if db.execute('SELECT state FROM study').fetchone()[0]!='blocked':
                continue
        reg,proof,records = site_measure.inspect(root,parent)
        d = site_measure.design(reg,proof)
        assert d['limits']['max_fits']==0 and proof['prior']['registration']==digest(reg)
        if (path.parent/'measurement.json').exists():
            job,verified = site_measure.actual(root,parent)
            assert verified==d and job['name']==d['proposal']
            assert read(PUBLIC/job['name']/'provenance.json')==proof
        check = site_measure.Measurement(Trial(name,reg),records)
        g,f = next((g,f) for p,g,f in records if p=='evaluate')
        arm = d['primary']
        check.predictions = {(g,arm+'-'+f):records['predict',g,arm+'-'+f]}
        for grid in GRIDS:
            directory = tmp_path/name/grid
            directory.mkdir(parents=True)
            row = check.evaluate(g,grid+'-'+f,directory)
            assert set(row['assessment']['losses'])=={
                key(arm,grid)+' vs '+key(other,grid) for other in d['required']}
            assert set(row['scores'])=={key(k,grid) for k in [*d['required'],arm]}
            assert (directory/'details.json.gz').is_file()
        checked += 1
    if not checked:
        pytest.skip('Requires a blocked site ledger with all field receipts')
