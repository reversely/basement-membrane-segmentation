"""A bounded Codex implementation turn in a private source workspace.

The controller obtains the lease, exposes authorized evidence, collects edits,
then submits them through the same API as a built-in operator. Candidate builds
retain their separate, network-denied numeric boundary.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .isolation import sandbox_command
from .research import canonical, digest


def source_turn(lane,session,row,check_source):
    """Exchange one scoped revision through the investigator channel and the research API.

    The prompt does not include the bearer token. An interrupted publication can recover
    the exact accepted answer from the turn ledger after the database commit.
    """
    from .investigator import choice, record, string
    from .research import revision_digest

    brief = json.loads(row['payload'])
    budget = json.loads(row['reservation'])
    task = 'implement-'+session.search
    if row['state']=='ready':
        leased = session.lease_next(session.search,lease_seconds=lane.limits['turn_seconds']*
                                   lane.limits['attempts_per_review']+120)
        if leased.get('brief_id')!=row['id']:
            raise ValueError('Implementation brief unavailable')
        token = leased['lease']
    elif row['state']=='leased':
        token = row['token']
        session._leased(token)
    elif row['state'] in ('submitted','accepted') and task in lane.state['attempts']:
        token = None
    else:
        raise ValueError('No active source lease for '+row['state'])
    evidence = [session.inspect(i) for i in brief['evidence_ids']]
    packet = dict(brief=brief,observations=evidence,reserved=budget)
    prompt = (
        'You are the implementation agent for one authorized fixed lung TEM objective. Read the '
        'observations and implement the exact contract. Return complete UTF-8 Python texts in source '
        '(penalty.py) and tests (tests/test_penalty.py). No fences, shell or tools. Import only torch '
        'in the source and torch, pytest or from penalty import penalty in tests. Define only penalty(fields) '
        'in the source. Use ordinary pytest functions requesting training_logits. Test the value, finite '
        'and correct gradients, empty drawings and all-empty input. Do not construct artificial examples. '
        'Use the real logits and their slices only, cloning before requires_grad_(True). A trusted '
        'separate process will run your tests and independently check values and gradients. Do not run '
        'code or claim a result. Return blocked with a concrete cause and no code if impossible. '
        'On submission leave cause empty. No filesystem, environment, device or network access.\n'+
        canonical(packet))
    schema = record(action=choice(['submit','blocked']),source=string,tests=string,cause=string)
    def validate(v):
        if v['action']=='blocked':
            if v['source'] or v['tests'] or not 0<len(v['cause'].strip())<=2000:
                raise ValueError('Invalid implementation blocker')
            return
        if v['cause'] or v['source']==brief['parent_files']['penalty.py']:
            raise ValueError('No source change')
        try:
            check_source(v['source'])
            check_source(v['tests'],test=True)
        except SyntaxError as error:
            raise ValueError('Invalid Python source') from error

    answer,_ = lane.turn(task,prompt,schema,validate)
    response = answer['response']
    if response['action']=='blocked':
        if token:
            session.report_blocker(token,response['cause'],brief['evidence_ids'])
        raise ValueError(response['cause'])
    patch,tests = {'penalty.py':response['source']},{'tests/test_penalty.py':response['tests']}
    estimate = dict(budget,agent_tokens=sum(answer['usage'][k] for k in ('input_tokens','output_tokens')))
    revision = revision_digest(row['id'],brief,patch,tests)
    if token:
        received = session.submit(token,patch,tests,estimate)
        if received['revision']!=revision:
            raise ValueError('Implementation revision changed at submission')
    elif revision!=row['revision']:
        raise ValueError('Recovered answer does not match submitted revision')
    return dict(scope=session.search,revision=revision,patch=patch,tests=tests,estimate=estimate,
                evidence=[e['digest'] for e in evidence],response_digest=answer['response_digest'],
                turn=answer['request'],usage=answer['usage'],completed=answer['ended'])


_PROCESS_PROBE = """
import os
import subprocess
import termios
from pathlib import Path

master, slave = os.openpty()
try:
    termios.tcgetattr(slave)
    subprocess.run(['/bin/sh', '-c', 'printf probe > .edit && mv .edit .edited && printf ready'],
                   stdin=slave, stdout=slave, check=True, timeout=5)
    if os.read(master, 5) != b'ready' or Path('.edited').read_bytes() != b'probe':
        raise RuntimeError('Terminal output or workspace edit failed verification')
    Path('.edited').unlink()
finally:
    os.close(slave)
    os.close(master)
"""


def _checked_command(command, workspace, agent_home, agent_tmp, timeout):
    root = workspace.parent
    environment = {'PATH': f'{Path(sys.executable).parent}:/opt/homebrew/bin:/usr/bin:/bin',
                   'LANG': 'en_US.UTF-8', 'TMPDIR': str(agent_tmp),
                   'CODEX_HOME': str(agent_home), 'PYTHONNOUSERSITE': '1',
                   'PYTHONDONTWRITEBYTECODE': '1', 'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1'}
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
    # Exercise shell creation, terminal I/O and atomic edits under the
    # exact outer profile before exposing credentials or spending tokens.
    probe = [*wrapped[:3], sys.executable, '-I', '-c', _PROCESS_PROBE]
    with (root/'process-probe.log').open('wb') as diagnostics:
        result = subprocess.run(probe, cwd=workspace, env=environment,
                                stdin=subprocess.DEVNULL, stdout=diagnostics,
                                stderr=subprocess.STDOUT, timeout=min(timeout, 15))
    if result.returncode:
        raise RuntimeError(f'Coding process probe exited {result.returncode}; inspect process-probe.log')
    return wrapped, environment


def _authentication():
    configured_home = Path(os.environ.get('CODEX_HOME', str(Path.home()/'.codex')))
    return configured_home/'auth.json'


def coding_prerequisites():
    issues = []
    executable = shutil.which('codex')
    if not executable:
        issues.append('Install Codex CLI and put codex on PATH.')
    if not shutil.which('git'):
        issues.append('Install Git and put git on PATH.')
    if not _authentication().is_file():
        issues.append('Authenticate Codex with file storage in CODEX_HOME.')
    try:
        with tempfile.TemporaryDirectory(prefix='nomad-coding-') as directory:
            root = Path(directory).resolve()
            paths = [root/name for name in ('workspace', 'agent-runtime', 'tmp')]
            for path in paths:
                path.mkdir(mode=0o700)
            _checked_command([executable, '--version'], *paths, timeout=15)
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        issues.append(f'Coding isolation unavailable. {exc}')
    return issues


def _run_backend(session, brief, workspace, agent_home, log, timeout):
    started = time.monotonic()
    root = workspace.parent
    process = None
    owns_runtime = False
    try:
        executable = shutil.which('codex')
        if executable is None:
            raise RuntimeError('Configured Codex backend is unavailable; install the Codex CLI')
        workspace.mkdir(parents=True, exist_ok=False)
        agent_home.mkdir(mode=0o700)
        owns_runtime = True
        agent_tmp = root/'tmp'
        agent_tmp.mkdir(mode=0o700)
        for name, source in brief['parent_files'].items():
            path = workspace/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source)
        payload = {'brief': brief, 'evidence': [session.inspect(identifier) for identifier in brief['evidence_ids']]}
        (workspace/'brief.json').write_text(canonical(payload))
        subprocess.run(['git', '-C', str(workspace), 'init', '--quiet'], check=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        protected = (workspace/'brief.json').read_bytes()
        prompt = ('Read brief.json. Implement only the authorized source change and meaningful tests in tests/test_*.py. '
                  'Keep the question, parent, feature recipe, controls and acceptance criteria fixed. '
                  'Do not edit brief.json or add dependencies. Run tests with pytest -p no:cacheprovider. '
                  'The trusted harness independently validates your output and runs all fits; do not train here. '
                  'Do not claim validation you did not run. If blocked, write blocker.json with a short cause. '
                  'Otherwise leave candidate.py and tests ready for the controller to collect. Keep the final response concise.')
        command = [executable, 'exec', '--ignore-user-config', '--ignore-rules', '--ephemeral',
                   '--skip-git-repo-check', '--sandbox', 'workspace-write', '--json', '-C', str(workspace), prompt]
        wrapped, environment = _checked_command(command, workspace, agent_home, agent_tmp, timeout)
        # Copy only authentication into a new per-search runtime. No conversation,
        # global instructions, tool connections or research history is inherited.
        auth = _authentication()
        if not auth.is_file():
            raise RuntimeError('Codex file authentication is unavailable; authenticate the configured CLI first')
        shutil.copyfile(auth, agent_home/'auth.json')
        (agent_home/'auth.json').chmod(0o600)
        with log.open('wb') as output:
            process = subprocess.Popen(wrapped, cwd=workspace, env=environment, stdin=subprocess.DEVNULL,
                                       stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            while process.poll() is None:
                if time.monotonic()-started > timeout:
                    raise TimeoutError('Coding-agent turn exceeded its wall-time reservation')
                if log.stat().st_size > 8*1024**2:
                    raise ValueError('Coding-agent output exceeded 8 MiB')
                time.sleep(.2)
        return process.returncode, protected
    finally:
        try:
            if process is not None and process.poll() is None:
                from .engine import terminate_worker
                terminate_worker(process)
        finally:
            if owns_runtime:
                (agent_home/'auth.json').unlink(missing_ok=True)


def _record_usage(session, brief_id, started, log):
    checksum = hashlib.sha256()
    tokens = 0
    failure_line = None
    if log.is_file():
        with log.open('rb') as events:
            for number, line in enumerate(events, 1):
                checksum.update(line)
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict):
                    continue
                item = event.get('item') or {}
                if event.get('type') in ('error', 'turn.failed') or (
                        isinstance(item, dict) and item.get('status') == 'failed'):
                    failure_line = number
                if event.get('type') == 'turn.completed':
                    usage = event.get('usage', {})
                    tokens += usage.get('input_tokens', 0) + usage.get('output_tokens', 0)
    with session.store.db:
        session.store.record(session.search, 'agent_usage', {
            'brief': brief_id, 'backend': 'codex', 'wall_seconds': time.monotonic()-started,
            'reported_tokens': tokens, 'event_log_sha256': checksum.hexdigest() if log.is_file() else None,
            'last_failure_line': failure_line})
    return tokens, failure_line


def codex_turn(session, root, timeout=300):
    leased = session.lease_next(session.search, lease_seconds=timeout+30)
    if 'terminal_reason' in leased:
        return leased
    lease, brief = leased['lease'], leased['brief']
    root = Path(root).resolve()/digest({'lease': lease})[:20]
    workspace = root/'workspace'
    started = time.monotonic()
    log = root/'agent-events.jsonl'
    try:
        try:
            code, protected = _run_backend(session, brief, workspace, root/'agent-runtime', log, timeout)
        finally:
            tokens, failure_line = _record_usage(session, leased['brief_id'], started, log)
        if code:
            raise RuntimeError(f'Codex exited {code}; inspect the private agent event log')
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
            relative = path.relative_to(workspace).as_posix()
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
        if not patch:
            detail = f'; see agent-events.jsonl line {failure_line}' if failure_line else ''
            raise ValueError('Missing submission: no source changes' + detail)
        reservation = json.loads(session.store.db.execute('SELECT reservation FROM briefs WHERE id=?',
                                                         (leased['brief_id'],)).fetchone()[0])
        if tokens > reservation['agent_tokens']:
            raise RuntimeError('Coding-agent token usage exceeded its reservation; candidate not admitted')
        submitted = session.submit(lease, patch, tests, reservation)
        return {**submitted, 'workspace': str(workspace), 'backend': 'codex', 'reported_tokens': tokens}
    except Exception as exc:
        try:
            session.report_blocker(lease, (str(exc).strip() or type(exc).__name__)[:2000], [])
        except PermissionError:
            pass
        return {'state': 'blocked', 'reason': str(exc), 'workspace': str(workspace)}
