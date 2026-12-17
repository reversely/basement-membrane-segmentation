"""Published evidence only. No reprojection, fits or measurement jobs."""
from contextlib import closing
import gzip
import json
import sqlite3

import pytest

from interplane import gap_inventory
from nomad_harness import objective_design
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read, sha256


def test_assignment_and_calibration_are_recoverable():
    reg, results = objective_design.released('five-split-depth')
    proof = gap_inventory.routing(reg,results)
    assert proof['assignment'] == reg['design']['commission']
    assert set(proof['models']) == {'split','reversed','early'}
    assert not results['assignments']
    for g in GROUPS:
        fold = proof['folds'][g]
        assert digest(fold['states']) == results['calibration'][g]['late']['fitted_state_hash']
        for arm,fit in results['fits'][g].items():
            assert fit['model'] == dict(routing=arm,assignment='parent')
            assert fit['weights'] == fold['weights']
            assert fit['training_hashes']['mass'] == fold['mass']
    parent = objective_design.released(proof['parent'])[1]
    with pytest.raises(ValueError, match='representation release'):
        gap_inventory.routing(reg,parent)


def test_released_gap_products():
    name = 'late-gap-inventory'
    root = PUBLIC/name
    ledger = PRIVATE/name/'ledger.sqlite'
    if not (root/'results.json').is_file() or not ledger.is_file():
        pytest.skip('Requires a released gap inventory and local span records')
    reg, release = (read(root/(k+'.json')) for k in ('registration','results'))
    result = release['results']
    assert release['registration'] == digest(reg) and release['result_digest'] == digest(result)
    trial = Trial(name,reg)
    with closing(sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory = sqlite3.Row
        assert tuple(db.execute('SELECT state,manifest_hash FROM study').fetchone()) == ('complete',digest(reg))
        jobs = {(r['phase'],r['fold'],r['method']):r for r in db.execute('SELECT * FROM jobs')}
    proof = gap_inventory.routing(*objective_design.released('five-split-depth'))
    assert result['routing'] == proof
    target = reg['design']['settings']['target']
    checked = gap_inventory.summarize(proof,result['coverage'],target)
    assert all(result[k] == v for k,v in checked.items())
    training = {}
    for g,roles in result['coverage'].items():
        for role,rows in roles.items():
            for f,grids in rows.items():
                assert (MARKED[f]['group'] == g) == (role == 'evaluation')
                key = ('training',g,'late') if role == 'training' else ('evaluate',g,f)
                folder, payload = trial.validated(jobs[key])
                if role == 'training':
                    training[g] = payload
                    assert payload['fields'][f] == grids
                else:
                    assert payload == grids
                assert set(grids) == set(GRIDS)
                for k,item in grids.items():
                    assert item['product'] == f+'-'+k+'.json.gz'
                    path = folder/item['product']
                    assert sha256(path) == item['sha256']
                    report = json.loads(gzip.decompress(path.read_bytes()))
                    assert report.pop('receipt') == item['receipt'] == digest(report)
                    assert [report[x] for x in ('fold','field','grid','role')] == [g,f,k,role]
                    assert report['source']['state'] == digest(proof['folds'][g]['states'])
                    if role == 'evaluation':
                        assert report['source']['training_barrier'] == result['training_barrier']
                    else:
                        assert 'prediction' not in report['source']
                    spans = {s['span_id'] for c in report['chains'] for s in c['spans']
                             if s['kind'] == 'internal' and s['before'] != s['after']}
                    assert len(spans) == item['distinct_bounded_spans']
                    if result['confirmed'] and f == target:
                        assert spans
    assert digest(training) == result['training_barrier']
