import json
import time
import hashlib
from pathlib import Path

from nomad_harness.coding_agent import codex_turn, _record_usage
from nomad_harness.supervision import controller_running, lock_controller
from test_research import setup_store


def test_controller_lock_released_on_close(tmp_path):
    assert not controller_running(tmp_path)
    with (tmp_path/'controller.lock').open('a+b') as owner:
        lock_controller(owner)
        assert controller_running(tmp_path)
    assert not controller_running(tmp_path)


def test_setup_failure_records_usage_and_closes_lease(tmp_path):
    store, session, _, _ = setup_store(tmp_path)
    root = tmp_path/'occupied'
    root.write_text('existing file')
    result = codex_turn(session, root)
    assert result['state'] == 'blocked'
    assert root.read_text() == 'existing file'
    assert store.db.execute('SELECT state FROM briefs').fetchone()[0] == 'blocked'
    records = store.db.execute("SELECT payload FROM history WHERE kind='agent_usage'").fetchall()
    assert len(records) == 1
    usage = json.loads(records[0][0])
    assert usage['reported_tokens'] == 0 and usage['event_log_sha256'] is None
    assert usage['wall_seconds'] >= 0
    store.close()


def test_private_tool_failure_has_a_line_reference_and_usage(tmp_path):
    store, session, _, _ = setup_store(tmp_path)
    log = tmp_path/'events'
    log.write_bytes(b'noise\n{"type":"item.completed","item":{"status":"failed","message":"private"}}\n'
                    b'{"type":"turn.completed","usage":{"input_tokens":13,"output_tokens":5}}\n')
    assert _record_usage(session, 'B-01', time.monotonic(), log) == (18, 2)
    payload = store.db.execute("SELECT payload FROM history WHERE kind='agent_usage'").fetchone()[0]
    assert 'private' not in payload
    assert json.loads(payload)['event_log_sha256'] == hashlib.sha256(log.read_bytes()).hexdigest()
    store.close()
