"""Use the recorded training split, real clean volume and published measurements."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from nomad_harness import study_build, study_dispatch, study_process, study_products, study_queue, study_roles as roles
from nomad_harness.engine import verify_committed_artifacts
from nomad_harness.data import ROOT, study_field
from nomad_harness.metrics import binary_metrics
from nomad_harness.ledger import Ledger, digest_bytes
from nomad_harness.smoothing import smooth
from nomad_harness.study_recipe import Procedure
from nomad_harness.study_runtime import provision


ARCHIVE = ROOT/'.nomad'/'inner01'


def original(key):
    if not (ARCHIVE/'ledger.sqlite').exists():
        pytest.skip('Needs a committed real development split')
    with closing(sqlite3.connect((ARCHIVE/'ledger.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
        row = db.execute("SELECT receipt,artifact_hash FROM jobs WHERE key=? AND state='committed'",
                         (key,)).fetchone()
    if not row:
        pytest.skip('Missing original development job')
    config = json.loads((ARCHIVE/'config.json').read_text(encoding='utf-8'))
    archive = ARCHIVE/'objects'/(row[1]+'.npz')
    assert digest_bytes(archive.read_bytes()) == row[1]
    with np.load(archive, allow_pickle=False) as maps:
        return config, json.loads(row[0]), {f:maps[f] for f in maps.files}


def test_build_omits_evaluation_storage_and_reference_access(tmp_path):
    bundle = study_build.package()
    identity = study_build.identity(bundle)
    assert all('from .data import' not in source and 'from .ledger import' not in source
               and 'study_field(' not in source and 'load_encoder(' not in source
               for source in bundle.values())
    with pytest.raises(ValueError, match='Changed numeric build'):
        study_build.stage(tmp_path, {k:v for k,v in bundle.items() if k != 'policy/metrics.py'}, identity)
    with pytest.raises(ValueError):
        roles.Split('T01', 'T01')
    with pytest.raises(ValueError):
        roles._check_scope(roles.Split('T01', 'T01', 'outer'), None)
    with pytest.raises(ValueError):
        Procedure('W', grid='overlap')


@pytest.fixture
def encoded_grants(tmp_path):
    with provision(tmp_path, 1+len(roles.Split('T01','T28').targets)) as grants:
        yield grants


def test_isolated_encoded_split_reproduces_native_controls(tmp_path, encoded_grants):
    config, parent, maps = original('inner/T01/T28/W+E/0')
    config['measurement_version'] = config['runtime']['files'][str(Path('src/nomad_harness/metrics.py'))]
    split = roles.Split('T01', 'T28')
    procedure = Procedure('W+E')
    identity = study_build.identity(study_build.package())
    ledger = Ledger(tmp_path/'ledger.sqlite')
    ledger.init(tmp_path.name, config)
    ledger.set_state('running')
    queue = study_queue.Queue(ledger, config)
    spec = study_queue.procedure(split, procedure.method, procedure, identity)
    inputs = ('encoded-replay', split.search, split.phase, roles.digest(parent), [spec])
    assert queue.admit(*inputs)
    assert not queue.admit(*inputs)
    abandoned = queue.lease()
    assert queue.lease() is None
    ledger.close()
    ledger = Ledger(tmp_path/'ledger.sqlite')
    queue = study_queue.Queue(ledger, config)
    study_process.reconcile(queue)
    fit_lease = queue.lease()
    assert fit_lease['id'] == abandoned['id'] and fit_lease['fence'] != abandoned['fence']
    assert not queue.heartbeat(abandoned,study_queue.empty_cost())

    def run(lease):
        data = study_dispatch.request(queue, lease)
        runtime = next(encoded_grants) if lease['role'] in ('infer','fit') else None
        result = study_process.perform(queue, lease, data, runtime=runtime)
        attempt = ledger.db.execute("SELECT * FROM attempts WHERE fence=?",(lease['fence'],)).fetchone()
        cost = json.loads(attempt['usage'])
        assert attempt['state'] == 'committed' and attempt['pid'] and attempt['created']
        assert cost['cpu_seconds'] >= result['cpu_seconds'] and cost['wall_seconds'] >= result['seconds']
        print(lease['role'],'accounted',cost)
        assert not queue.commit(lease, result, cost)
        return result

    report = run(fit_lease)
    ledger.set_state('pausing')
    assert queue.lease() is None
    ledger.close()
    ledger = Ledger(tmp_path/'ledger.sqlite')
    queue = study_queue.Queue(ledger, config)
    ledger.set_state('running')
    assert queue.fit(fit_lease['job']) == report
    assert parent['train_fields'] == report['train_fields'] == list(split.training)
    assert report['coordinate_digest'] == roles.digest(parent['training_coordinates'])
    assert report['iterations'] == parent['iterations']
    assert report['threshold'] == parent['threshold']
    with pytest.raises(ValueError, match='outside the granted'):
        roles.infer(config, tmp_path, report, split.training[0])
    with pytest.raises(ValueError, match='outside the granted'):
        roles.infer(config, tmp_path, report, 'T05')
    with pytest.raises(ValueError, match='Modified numeric receipt'):
        roles.infer(config, tmp_path, dict(report, train_fields=[]), 'T28')
    for field, expected in maps.items():
        lease = queue.lease()
        assert lease['role'] == 'infer' and lease['field'] == field
        result = run(lease)
        score = roles.load(tmp_path, result['score'])
        mask = roles.load(tmp_path, result['mask'], kind=np.bool_)
        assert np.array_equal(score, expected)
        assert np.array_equal(mask, expected >= parent['threshold'])
        _, truth, _ = study_field(field, Path(config['data_root']))
        assert binary_metrics(mask, truth) == parent['fields'][field]
        assert not np.array_equal(score, roles.load(tmp_path, result['displaced']))
        print('Checked', field, 'fit and inference', report['usage'], result['usage'])
    evaluation = run(queue.lease())
    compact = study_products.compact(evaluation)
    assert compact['fields'] == parent['fields']
    assert compact['feature_cache_hashes'] == parent['feature_cache_hashes']
    assert queue.lease()['role'] == 'assess'
    assert list(queue.audit()) == ['encoded-replay']
    verify_committed_artifacts(ledger)
    ledger.close()


def test_recalibrate_a_registered_smoothed_map_with_the_same_fit(tmp_path):
    config, parent, maps = original('inner/T01/T28/W/0')
    path = ROOT/'artifacts/reports/inner01/smoothing-evidence.json'
    reference = json.loads(path.read_text(encoding='utf-8'))['T01/W/comparison.json']
    split = roles.Split('T01', 'T28')
    build = study_build.identity(study_build.package())
    with provision(tmp_path, 2+len(split.targets)) as grants:
        _verify_calibration(tmp_path, config, parent, maps, reference, split, build, grants)
    assert not (tmp_path/'staging/runtime.json').exists()


def _verify_calibration(tmp_path, config, parent, maps, reference, split, build, grants):
    fit = roles.train(config, tmp_path, split, Procedure('W'), build=build, runtime=next(grants))
    assert fit['threshold'] == parent['threshold']
    procedure = Procedure('W', smooth_nm=50)
    with pytest.raises(ValueError, match='must reuse'):
        roles.train(config, tmp_path, split, procedure, build=build)
    with pytest.raises(ValueError, match='Wrong source'):
        roles.train(config, tmp_path, roles.Split('T01', 'T40'), procedure, build=build, reuse=fit)
    adaptive = roles.Split(split.search,split.fold,'adaptive')
    assert adaptive.accepts_frozen(fit['split'])
    assert not roles.Split(split.search,split.fold,'confirmation',10000).accepts_frozen(fit['split'])
    adjustment = roles.train(config, tmp_path, adaptive, procedure, build=build, reuse=fit, runtime=next(grants))
    assert adjustment['split']['phase'] == 'adaptive'
    assert adjustment['frozen_from'] == fit['receipt']
    assert adjustment['state'] == fit['state']
    for field, unsmoothed in maps.items():
        expected = reference['fields'][split.fold][field]['50']
        assert adjustment['threshold'] == expected['threshold']
        result = roles.infer(config, tmp_path, adjustment, field, runtime=next(grants))
        print('Isolated role seconds', fit['seconds'], adjustment['seconds'], result['seconds'])
        _, truth, pitch = study_field(field, Path(config['data_root']))
        assert np.array_equal(roles.load(tmp_path, result['score']), smooth(unsmoothed, pitch, 50))
        counts = binary_metrics(roles.load(tmp_path, result['mask'], kind=np.bool_), truth)
        assert counts == {k:expected[k] for k in counts}
