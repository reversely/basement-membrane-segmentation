"""A bounded Codex implementation turn in a private source workspace.

The controller obtains the lease, exposes authorized evidence, collects edits,
then submits them through the same API as a built-in operator. Candidate builds
retain their separate, network-denied numeric boundary.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .isolation import sandbox_command
from .research import canonical, digest


def codex_turn(session, root, timeout=300):
    executable = shutil.which('codex')
    if executable is None:
        raise RuntimeError('Configured Codex backend is unavailable: install the Codex CLI and authenticate it')
    leased = session.lease_next(session.search, lease_seconds=timeout+30)
    if 'terminal_reason' in leased:
        return leased
    lease, brief = leased['lease'], leased['brief']
    root = Path(root).resolve()/digest({'lease': lease})[:20]
    workspace = root/'workspace'
    workspace.mkdir(parents=True, exist_ok=False)
    agent_home = root/'agent-runtime'
    agent_home.mkdir(mode=0o700)
    agent_tmp = root/'tmp'
    agent_tmp.mkdir(mode=0o700)
    # Copy only authentication into a new per-search runtime. No conversation,
    # global instructions, tool connections or research history is inherited.
    configured_home = Path(os.environ.get('CODEX_HOME', str(Path.home()/'.codex')))
    auth = configured_home/'auth.json'
    if not auth.is_file():
        session.report_blocker(lease, 'Codex file authentication is unavailable; authenticate the configured CLI first', [])
        return {'state': 'blocked', 'reason': 'Codex authentication unavailable'}
    shutil.copyfile(auth, agent_home/'auth.json')
    (agent_home/'auth.json').chmod(0o600)
    for name, source in brief['parent_files'].items():
        path = workspace/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    payload = {'brief': brief, 'evidence': [session.inspect(identifier) for identifier in brief['evidence_ids']]}
    (workspace/'brief.json').write_text(canonical(payload))
    subprocess.run(['git', '-C', str(workspace), 'init', '--quiet'], check=True,
                   stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    protected = (workspace/'brief.json').read_bytes()
    environment = {'PATH': f'{Path(sys.executable).parent}:/opt/homebrew/bin:/usr/bin:/bin',
                   'LANG': 'en_US.UTF-8', 'TMPDIR': str(agent_tmp),
                   'CODEX_HOME': str(agent_home), 'PYTHONNOUSERSITE': '1',
                   'PYTHONDONTWRITEBYTECODE': '1', 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1'}
    prompt = ('Read brief.json. Implement only the authorized source change and meaningful tests in tests/test_*.py. '
              'Keep the question, parent, feature recipe, controls and acceptance criteria fixed. '
              'Do not edit brief.json or add dependencies. Run tests with pytest -p no:cacheprovider. '
              'The trusted harness independently validates your output and runs all fits; do not train here. '
              'Do not claim validation you did not run. If blocked, write blocker.json with a short cause. '
              'Otherwise leave candidate.py and tests ready for the controller to collect. Keep the final response concise.')
    command = [executable, 'exec', '--ignore-user-config', '--ignore-rules', '--ephemeral',
               '--skip-git-repo-check', '--sandbox', 'workspace-write', '--json', '-C', str(workspace), prompt]
    # The implementation process needs the model service. Its filesystem stays
    # scoped; numeric build/fit processes never receive this network grant.
    wrapped = sandbox_command(command, [workspace, '/opt/homebrew', '/Library/Managed Preferences'],
                              [workspace, agent_home, agent_tmp])
    wrapped[2] += ('\n(allow network* mach-lookup)\n'
                   '(allow ipc-posix-shm-read* (ipc-posix-name-prefix "apple.cfprefs."))\n'
                   '(allow pseudo-tty)\n'
                   '(allow file-read* file-write* file-ioctl (literal "/dev/ptmx"))\n'
                   '(allow file-read* file-write* (require-all (regex #"^/dev/ttys[0-9]+") (extension "com.apple.sandbox.pty")))\n'
                   '(allow file-ioctl (regex #"^/dev/ttys[0-9]+"))\n'
                   '(allow signal process-info* (target same-sandbox))\n')
    started = time.monotonic()
    process = None
    log = root/'agent-events.jsonl'
    try:
        with log.open('wb') as output:
            process = subprocess.Popen(wrapped, cwd=workspace, env=environment, stdin=subprocess.DEVNULL,
                                       stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            while process.poll() is None:
                if time.monotonic()-started > timeout:
                    raise TimeoutError('Coding-agent turn exceeded its wall-time reservation')
                if log.stat().st_size > 8*1024**2:
                    raise ValueError('Coding-agent output exceeded 8 MiB')
                time.sleep(.2)
        if process.returncode:
            raise RuntimeError(f'Codex exited {process.returncode}; inspect the private agent event log')
        if (workspace/'brief.json').read_bytes() != protected:
            raise PermissionError('Agent changed its authorization brief')
        if (workspace/'blocker.json').exists():
            blocker = json.loads((workspace/'blocker.json').read_text())
            session.report_blocker(lease, blocker['cause'], brief['evidence_ids'])
            return {'state': 'blocked', 'reason': blocker['cause'], 'workspace': str(workspace)}
        patch, tests = {}, {}
        for path in workspace.rglob('*'):
            if path.is_symlink():
                raise PermissionError('Agent workspace contains a symbolic link')
            if not path.is_file():
                continue
            relative = str(path.relative_to(workspace))
            if relative.startswith('.git/'):
                continue
            if relative == 'brief.json':
                continue
            if relative in brief['write_scope']:
                content = path.read_text()
                if content != brief['parent_files'][relative]:
                    patch[relative] = content
            elif relative.startswith('tests/test_') and relative.endswith('.py'):
                tests[relative] = path.read_text()
            elif relative in brief['parent_files'] and path.read_text() == brief['parent_files'][relative]:
                continue
            else:
                raise PermissionError(f'Agent wrote outside the authorized scope: {relative}')
        tokens = 0
        for line in log.read_text(errors='replace').splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('type') == 'turn.completed':
                usage = event.get('usage', {})
                tokens += usage.get('input_tokens', 0)+usage.get('output_tokens', 0)
        reservation = json.loads(session.store.db.execute('SELECT reservation FROM briefs WHERE id=?',
                                                         (leased['brief_id'],)).fetchone()[0])
        with session.store.db:
            session.store.record(session.search, 'agent_usage', {'brief': leased['brief_id'], 'backend': 'codex',
                                 'wall_seconds': time.monotonic()-started, 'reported_tokens': tokens,
                                 'event_log_sha256': __import__('hashlib').sha256(log.read_bytes()).hexdigest()})
        if tokens > reservation['agent_tokens']:
            raise RuntimeError('Coding-agent token usage exceeded its reservation; candidate not admitted')
        submitted = session.submit(lease, patch, tests, reservation)
        return {**submitted, 'workspace': str(workspace), 'backend': 'codex', 'reported_tokens': tokens}
    except Exception as exc:
        if process is not None and process.poll() is None:
            from .engine import terminate_worker
            terminate_worker(process)
        try:
            session.report_blocker(lease, str(exc), [])
        except PermissionError:
            pass
        return {'state': 'blocked', 'reason': str(exc), 'workspace': str(workspace)}
    finally:
        (agent_home/'auth.json').unlink(missing_ok=True)
