import json

import pytest

from nomad_harness import dashboard
from nomad_harness.data import GROUPS
from nomad_harness.ledger import Ledger


def test_dashboard_hides_outer_receipt_and_denies_image(tmp_path, monkeypatch):
    root = tmp_path / '.nomad' / 'sealed'
    ledger = Ledger(root / 'ledger.sqlite')
    ledger.init('sealed', {'profile': 'fixture'})
    ledger.set_state('running')
    for group in GROUPS:
        ledger.lock_decision(group, 'W', 'fallback', {})
    key = ledger.enqueue('outer', 'T01', 'T01', 'W')
    ledger.db.execute("UPDATE jobs SET state='committed',receipt=?,artifact_hash='secret' WHERE key=?",
                      (json.dumps({'fields': {'T05': {'dice': .9}}}), key))
    ledger.db.commit()
    ledger.close()
    monkeypatch.setattr(dashboard, 'PROJECT', tmp_path)
    result = dashboard.read_run('sealed')
    assert not result['released']
    assert result['jobs'][0]['receipt'] is None
    assert result['jobs'][0]['artifact_hash'] is None
    with pytest.raises(PermissionError):
        dashboard.image_bytes('sealed', key, 'T05', 'image')


def test_dashboard_rejects_path_traversal():
    with pytest.raises(ValueError):
        dashboard.read_run('../config')
