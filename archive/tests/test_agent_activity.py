from datetime import UTC, datetime
import json
import os
import sqlite3

from nomad_harness.agent_activity import QUIET_SECONDS, agent_activity


def event(kind, timestamp, **extra):
    return json.dumps({'timestamp': datetime.fromtimestamp(timestamp, UTC).isoformat(),
                       'type': 'event_msg', 'payload': {'type': kind, **extra}})+'\n'


def test_agent_activity_scopes_turns_and_observes_completion(tmp_path, monkeypatch):
    project = tmp_path/'study'
    home = tmp_path/'codex'
    sessions = home/'sessions'
    sessions.mkdir(parents=True)
    monkeypatch.setattr('nomad_harness.agent_activity.time.time', lambda: 2000)
    with sqlite3.connect(home/'state_5.sqlite') as db:
        db.executescript("""
            CREATE TABLE threads(id,cwd,archived,rollout_path,name,agent_nickname,agent_path);
            CREATE TABLE thread_spawn_edges(parent_thread_id,child_thread_id,status);
        """)
        for thread, cwd, name, nickname, role, start in [
            ('root', project, 'Controller', None, None, 1980),
            ('child', tmp_path/'worktree', None, 'Researcher', '/root/review', 1990),
            ('quiet', project, 'Quiet session', None, None, 1900-QUIET_SECONDS),
            ('unrelated', tmp_path/'another-repo', 'Private', None, None, 1999),
        ]:
            log = sessions/(thread+'.jsonl')
            log.write_text(event('task_started', start), encoding='utf-8')
            rollout = str(log.resolve())
            if os.name == 'nt' and thread == 'root' and not rollout.startswith('\\\\'):
                rollout = '\\\\?\\' + rollout
            db.execute('INSERT INTO threads VALUES(?,?,?,?,?,?,?)',
                       (thread, str(cwd), 0, rollout, name, nickname, role))
        db.execute("INSERT INTO thread_spawn_edges VALUES('root','child','open')")

    result = agent_activity(project, home)
    assert result['available']
    assert {a['id']: a['state'] for a in result['agents']} == {
        'root': 'active', 'child': 'active', 'quiet': 'unconfirmed'}
    child = next(a for a in result['agents'] if a['id']=='child')
    assert (child['role'], child['parent'], child['name']) == ('review', 'Controller', 'Researcher')

    completion = event('task_complete', 1999, last_agent_message='Private transcript text')
    with (sessions/'child.jsonl').open('a', encoding='utf-8') as log:
        log.write(completion[:-1])
    assert next(a for a in agent_activity(project, home)['agents'] if a['id']=='child')['state']=='active'
    with (sessions/'child.jsonl').open('a', encoding='utf-8') as log:
        log.write('\n')
    result = agent_activity(project, home)
    assert next(a for a in result['agents'] if a['id']=='child')['state']=='finished'
    assert 'Private transcript text' not in json.dumps(result)
    assert agent_activity(project, home, output_for='child') == {
        'output': 'Private transcript text', 'truncated': False}
    assert agent_activity(project, home, output_for='unrelated') == {}


def test_missing_local_codex_store_reports_unavailable(tmp_path):
    assert agent_activity(tmp_path, tmp_path/'missing') == {'available': False, 'agents': []}
