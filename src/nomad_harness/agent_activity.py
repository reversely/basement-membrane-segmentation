"""Read local Codex turn lifecycle metadata for this repository."""

from contextlib import closing
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sqlite3
from threading import Lock
import time

import psutil


LIFECYCLE = {'task_started': 'active', 'task_complete': 'finished', 'turn_aborted': 'interrupted'}
EVENT_NAMES = tuple(json.dumps(kind).encode() for kind in LIFECYCLE)
TIMESTAMP = re.compile(rb'\s*\{\s*"timestamp"\s*:\s*"([^"]+)"')
QUIET_SECONDS = 15 * 60
OUTPUT_LIMIT = 32_000
_logs = {}
_lock = Lock()


def workspace_key(path):
    path = path or ''
    if os.name == 'nt':
        if path.startswith('\\\\?\\UNC\\'):
            path = '\\\\' + path[8:]
        else:
            path = path.removeprefix('\\\\?\\')
    return os.path.normcase(os.path.normpath(path))


def scoped_threads(database, project):
    with closing(sqlite3.connect(database.as_uri()+'?mode=ro', uri=True, timeout=.25)) as db:
        db.create_function('workspace_key', 1, workspace_key)
        db.row_factory = sqlite3.Row
        return db.execute("""
            WITH RECURSIVE workspace(id) AS (
                SELECT id FROM threads WHERE archived=0 AND workspace_key(cwd)=?
                UNION
                SELECT edge.child_thread_id FROM thread_spawn_edges AS edge
                JOIN workspace AS parent ON parent.id=edge.parent_thread_id
            )
            SELECT t.id,t.rollout_path,t.name,t.agent_nickname,t.agent_path,
                   edge.parent_thread_id,edge.status AS relationship
            FROM workspace AS w JOIN threads AS t ON t.id=w.id
            LEFT JOIN thread_spawn_edges AS edge ON edge.child_thread_id=t.id
            WHERE t.archived=0
        """, (workspace_key(str(project.resolve())),)).fetchall()


def read_lifecycle(path):
    """Resume from the last complete line and retain the latest turn event and final reply."""
    with path.open('rb') as stream:
        metadata = os.fstat(stream.fileno())
        identity = (metadata.st_dev, metadata.st_ino)
        previous, offset, event, seen = _logs.get(path, (None, 0, None, 0))
        if previous != identity or offset > metadata.st_size:
            offset, event, seen = 0, None, 0
        stream.seek(offset)
        timestamp = None
        for line in stream:
            if not line.endswith(b'\n'):
                break
            offset += len(line)
            match = TIMESTAMP.match(line)
            if match:
                timestamp = match[1]
            if b'"event_msg"' not in line or not any(kind in line for kind in EVENT_NAMES):
                continue
            try:
                row = json.loads(line)
                payload = row['payload']
                if row['type'] == 'event_msg' and payload.get('type') in LIFECYCLE:
                    output = payload.get('last_agent_message') if payload['type']=='task_complete' else None
                    event = (LIFECYCLE[payload['type']], datetime.fromisoformat(row['timestamp']).timestamp(),
                             output[:OUTPUT_LIMIT] if isinstance(output, str) else '',
                             isinstance(output, str) and len(output)>OUTPUT_LIMIT)
            except (AttributeError, KeyError, TypeError, ValueError):
                continue
        if timestamp:
            try:
                seen = datetime.fromisoformat(timestamp.decode('ascii')).timestamp()
            except ValueError:
                pass
        _logs[path] = (identity, offset, event, seen)
    return event, seen or (event[1] if event else 0)


def investigators(project):
    """Include the harness's scoped CLI turns. Their temporary workspaces sit outside this repo."""
    for path in (project/'.nomad'/'cycles').glob('*/state.json'):
        try:
            state = json.loads(path.read_text(encoding='utf-8'))
            active = state.get('agent')
            if not active or state['status']!='running' or 'pid' not in active:
                continue
            scope = active.get('allocation')
            owner = state[scope] if scope else state
            task = active['task']
            lease = owner['attempts'][task][-1]
            if (lease['status']!='leased' or lease['attempt']!=active['attempt']
                    or lease['started']!=active['started'] or path.parent.name!=state['id']):
                continue
            process = psutil.Process(active['pid'])
            if process.create_time()!=active['created'] or not process.is_running():
                continue
            started = datetime.fromisoformat(lease['started']).timestamp()
            yield dict(id=active.get('thread') or lease['request'],name=task.replace('-',' '),
                       kind='investigator',role=(scope or 'research').replace('-',' ')+' investigator',
                       parent=state['id'],state='active',changed=started,seen=started,has_output=False)
        except (psutil.Error, OSError, KeyError, TypeError, IndexError, ValueError):
            continue


def agent_activity(project, codex_home=None, output_for=None):
    home = Path(codex_home or os.environ.get('CODEX_HOME') or Path.home()/'.codex').resolve()
    databases = [(int(match[1]), path) for path in home.glob('state_*.sqlite')
                 if (match := re.fullmatch(r'state_(\d+)\.sqlite', path.name))]
    leased = [] if output_for is not None else list(investigators(project))
    if not databases:
        return {'available': False, 'agents': leased}
    try:
        rows = scoped_threads(max(databases)[1], project)
    except (OSError, sqlite3.Error):
        return {'available': False, 'agents': leased}
    names = {row['id']: row['name'] or 'Workspace session' for row in rows}
    # SQLite can return an extended Windows path for a resumed thread.
    # Compare resolved paths with the same path namespace on both sides.
    directory = Path(workspace_key(str((home/'sessions').resolve())))
    now = time.time()
    agents = []
    with _lock:
        for row in rows:
            if output_for is not None and row['id'] != output_for:
                continue
            if not row['rollout_path']:
                continue
            path = Path(row['rollout_path']).resolve()
            if not Path(workspace_key(str(path))).is_relative_to(directory):
                continue
            try:
                event, seen = read_lifecycle(path)
            except OSError:
                continue
            if not event:
                continue
            state, changed, output, truncated = event
            if output_for is not None:
                return {'output': output, 'truncated': truncated} if state=='finished' and output else {}
            if state == 'active' and row['relationship'] == 'closed':
                state = 'interrupted'
            elif state == 'active' and now-seen > QUIET_SECONDS:
                state = 'unconfirmed'
            role = (row['agent_path'] or '').rsplit('/', 1)[-1].replace('_', ' ')
            parent = row['parent_thread_id']
            agents.append({'id': row['id'], 'name': row['agent_nickname'] or names[row['id']],
                           'role': role, 'parent': names.get(parent), 'kind': 'worker' if parent else 'session',
                           'state': state, 'changed': changed, 'seen': seen,
                           'has_output': state=='finished' and bool(output)})
    if output_for is not None:
        return {}
    # A CLI process can also be in the project-scoped thread set.
    by_id = {a['id']:a for a in agents}
    by_id.update({a['id']:a for a in leased})
    agents = list(by_id.values())
    active = [agent for agent in agents if agent['state'] == 'active']
    recent = sorted((agent for agent in agents if agent['state'] != 'active'),
                    key=lambda agent: agent['changed'], reverse=True)
    return {'available': True, 'agents': sorted(active, key=lambda agent: agent['changed'])+recent[:6]}
