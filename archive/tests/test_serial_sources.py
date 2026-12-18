"""Replay the actual released SBF-SEM stack, its one held face and the earlier detector."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3

import numpy as np
import pytest

from interplane import serial_sources as sources
from interplane import serial_evaluation as evaluation
from interplane.paths import locations


@pytest.fixture(scope='module')
def acquisition():
    root = locations()['microscopy']
    if not (root/'workspace.sqlite').is_file():
        pytest.skip('Requires the original microscopy workspace')
    release = json.loads(sources.RELEASE.read_text(encoding='utf-8'))['join3']
    records = sources.inventory(root, release['batch'])
    return root, release, records


def test_clean_stack_is_portable_without_evaluation_files(acquisition, tmp_path):
    root, release, records = acquisition
    assert records['workspace'] == release['workspace']
    assert records['batch'] == release['batch'] and records['operator'] == release['operator']
    assert json.loads(json.dumps(records, allow_nan=False)) == records
    with closing(sqlite3.connect((root/'workspace.sqlite').as_uri()+'?mode=ro', uri=True)) as db:
        # A consistent read-only copy captures the manifest and detector receipt
        # even if the live desk has newer changes in its write-ahead log.
        with closing(sqlite3.connect(tmp_path/'workspace.sqlite')) as copy:
            db.backup(copy)
        manifest, = db.execute('SELECT manifest FROM collections WHERE id=?', (release['workspace'],)).fetchone()
    collection = json.loads(manifest)
    serial = sorted((r for r in collection['records'] if r['kind'] == 'SBF-SEM'), key=lambda r:int(r['name']))
    assert records['step_nm'] == collection['step_nm'] is None
    assert [v['index'] for v in records['planes']] == [int(r['name']) for r in serial]
    assert [r['name'] for r in serial if r.get('drawing')] == [records['held']['name']]
    # No drawing, baseline mask, image cache or other modality in the relocated input tree.
    for relative in [v['path'] for v in records['planes']] + [records['baseline']['receipt_path']]:
        assert not Path(relative).is_absolute() and '..' not in Path(relative).parts
        (tmp_path/relative).parent.mkdir(exist_ok=True)
        shutil.copyfile(root/relative, tmp_path/relative)
    assert not (tmp_path/records['held']['path']).exists()
    assert not (tmp_path/records['baseline']['path']).exists()
    assert sources.inventory(tmp_path, release['batch']) == records
    for record, source in zip(records['planes'], serial, strict=True):
        raw = sources.plane(tmp_path, record)
        assert record['name'] == source['name'] and record['pitch_nm'] == source['pitch']
        assert record['sha256'] == source['file_sha256']
        assert raw.dtype == np.uint8 and list(raw.shape) == record['shape']
        assert hashlib.sha256(raw).hexdigest() == record['array_sha256']
        native = np.load(root/'arrays'/source['array']/'0.npy', mmap_mode='r', allow_pickle=False)
        np.testing.assert_array_equal(raw, native, strict=True)
    with pytest.raises(ValueError, match='clean acquisition'):
        sources.plane(tmp_path, records['held'])


def test_post_lock_evaluation_reproduces_the_released_prior(acquisition):
    root, release, records = acquisition
    target = records['held']
    expected = release['masks'][target['name']]
    assert records['baseline']['sha256'] == expected['prediction']
    drawing = sources.truth(root, records)
    prior = sources.baseline(root, records)
    assert drawing.dtype == prior.dtype == np.bool_
    assert drawing.shape == prior.shape == tuple(target['shape'])
    native = np.load(root/'arrays'/expected['drawing']/'0.npy', mmap_mode='r', allow_pickle=False)
    np.testing.assert_array_equal(drawing, native > 0)
    intersection = int(np.count_nonzero(drawing & prior))
    painted = int(drawing.sum())
    predicted = int(prior.sum())
    assert predicted == records['baseline']['pixels']
    assert 2*intersection/(painted+predicted) == expected['dice']
    assert intersection/predicted == expected['precision']
    assert intersection/painted == expected['recall']
    verified = evaluation.scores(drawing,prior)
    assert verified['tp']==intersection and verified['fp']==predicted-intersection
    assert verified['fn']==painted-intersection
    assert all(verified[k]==expected[k] for k in ('dice','precision','recall'))


def test_no_unsealed_evaluation(acquisition):
    root, _, records = acquisition
    with pytest.raises(ValueError, match='before revealing'):
        evaluation.evaluate(root,records,{'held':records['held']['name']},{},{})
