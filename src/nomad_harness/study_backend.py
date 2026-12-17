"""Controller-owned Phase 5 B implementation turns and verified source grants."""
from contextlib import closing, contextmanager
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

import psutil

from . import (candidate_build, coding_agent, encoder, investigator, mechanisms, operator_build,
               study_native_plan, study_process, study_queue, study_roles as roles, study_runtime)
from .data import GROUPS, MANIFEST, MARKED, _read_array
from .research import AgentSession, ResearchStore, canonical, checked_cost, digest
from .study_recipe import BRIGHTNESS, Procedure


_DISABLED = ('shell_tool', 'shell_snapshot', 'unified_exec', 'unified_exec_tty', 'plugins', 'remote_plugin',
             'multi_agent', 'multi_agent_v2', 'apps', 'browser_use', 'browser_use_external',
             'browser_use_full_cdp_access', 'in_app_browser', 'code_mode', 'code_mode_host',
             'computer_use', 'goals', 'hooks', 'image_generation', 'view_image', 'memories',
             'unbounded_connection_retries', 'system_proxy_fallback', 'mcp_connection_sharing',
             'skill_mcp_dependency_install', 'sleep_tool', 'tool_suggest', 'command_sessions_world_state')
_FLAGS = [flag for feature in _DISABLED for flag in ('--disable', feature)]
_CONTEXT = [*_FLAGS, '-c', 'web_search="disabled"', '-c', 'sandbox_mode="read-only"',
            '-c', 'approval_policy="never"', '-c', 'model_reasoning_effort="low"']
_SCHEMA = investigator.record(action=investigator.choice(['submit', 'blocked']),
                              source=investigator.string, tests=investigator.string,
                              cause=investigator.string)


def _arguments(schema):
    return [*_CONTEXT, 'exec', '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules',
            '--ephemeral', '--sandbox', 'read-only', '--json', '--output-schema', str(schema)]


def _executable():
    path = shutil.which('codex')
    if not path or Path(path).suffix.lower() != '.exe' or os.name != 'nt':
        raise RuntimeError('Configure the native Windows Codex CLI on PATH')
    return Path(path).resolve(strict=True)


@contextmanager
def _workspace():
    """Disposable application identity. The CLI cannot inherit a repository or user home."""
    from . import windows_numeric as win
    executable = _executable()
    with tempfile.TemporaryDirectory(prefix='nomad-source-') as directory, win.identity() as (sid, text):
        root = Path(directory).resolve()
        win.grant(root, text, 'RX')
        cli, work, home = root/'codex.exe', root/'work', root/'home'
        work.mkdir()
        home.mkdir()
        win.grant(home, text, 'M')
        shutil.copyfile(executable, cli)
        if encoder.sha256(executable) != encoder.sha256(cli):
            raise ValueError('CLI changed during staging')
        environment = {k: os.environ[k] for k in ('SystemRoot', 'windir', 'SystemDrive')}
        environment.update(PATH=str(root), TEMP=str(home), TMP=str(home), USERPROFILE=str(home),
                           LOCALAPPDATA=str(home), APPDATA=str(home), CODEX_HOME=str(home), NO_COLOR='1')
        yield cli, work, home, sid, environment


def _visible_tools(output):
    """Require an explicit model-visible tool inventory. A missing list cannot attest to zero tools."""
    rows = json.loads(output, object_pairs_hook=_object)
    if not isinstance(rows, list) or any(type(row) is not dict for row in rows):
        raise RuntimeError('Unreadable model-visible prompt')
    groups = [r['tools'] for r in rows if r.get('type') == 'additional_tools']
    if not groups or any(not isinstance(v, list) for v in groups):
        raise RuntimeError('The CLI did not expose its model-visible tool declarations')

    def names(tools, prefix=''):
        for tool in tools:
            if not isinstance(tool, dict) or 'type' not in tool:
                raise RuntimeError('Unreadable model-visible tool')
            if tool.get('type') == 'namespace' and isinstance(tool.get('tools'), list):
                yield from names(tool['tools'], prefix+tool['name']+'.')
            else:
                yield prefix+tool.get('name', tool['type'])
    return sorted(set(name for group in groups for name in names(group)))


def _metadata(meter=None):
    """Inspect feature switches and effective tool declarations with no credential or network."""
    from . import windows_numeric as win
    with _workspace() as (cli, work, home, sid, environment):
        result = {}
        for name, args in [('version', ['--version']), ('help', [*_arguments(work/'schema.json'), '--help']),
                           ('features', [*_CONTEXT, 'features', 'list']),
                           ('prompt', [*_CONTEXT, 'debug', 'prompt-input'])]:
            log = cli.parent/(name+'.log')
            timeout = 15
            if meter:
                meter.check(cli.parent)
                timeout = min(timeout, meter.limits['turn_seconds']-meter.usage['wall_seconds'])
            usage = win.execute([str(cli), *args], work, sid, environment, timeout, log, study_runtime.MAX_LOG_BYTES)
            if meter:
                meter.children[name] = usage['cpu_seconds']
                meter.check(cli.parent)
            output = log.read_text(encoding='utf-8')
            if usage['returncode']:
                raise RuntimeError('Codex CLI metadata failed for '+name+' '+output[-500:])
            result[name] = output
        flags = {row[0]:row[-1] for line in result['features'].splitlines() if (row := line.split())}
        enabled = [name for name in _DISABLED if flags.get(name) != 'false']
        missing = [k for k in ('--json', '--output-schema', '--ephemeral') if k not in result['help']]
        return dict(version=result['version'].strip(), executable=encoder.sha256(cli),
                    enabled=enabled, missing=missing, context=digest(_CONTEXT),
                    tools=_visible_tools(result['prompt']), schema=digest(_SCHEMA))


def _require_clean(metadata):
    if metadata['tools']:
        raise RuntimeError(metadata['version']+' still declares model tools under the restricted profile. '+
                           ', '.join(metadata['tools']))
    if metadata['enabled'] or metadata['missing']:
        raise RuntimeError(f"Unverified CLI restrictions {metadata['enabled']}. Missing arguments {metadata['missing']}")


def preflight(config):
    """Fail closed. Never switch a configured agent to a built-in implementation."""
    if config['agent_backend'] == 'builtin':
        return []
    if config['agent_backend'] != 'codex':
        return ['Unknown study implementation backend']
    issues = []
    if not coding_agent._authentication().is_file():
        issues.append('Codex file authentication is unavailable in CODEX_HOME')
    try:
        _require_clean(_metadata())
    except (RuntimeError, ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        issues.append(str(exc))
    return issues


@contextmanager
def _transport_capability(win, sid):
    """Only the trusted HTTPS client needs internetClient. Never give it to submitted code."""
    c, w = win.c, win.w

    class Group(c.Structure):
        _fields_ = [('sid', win.P), ('attributes', w.DWORD)]

    class Groups(c.Structure):
        _fields_ = [('count', w.DWORD), ('first', Group)]

    convert = win.api(win.security, 'ConvertStringSidToSidW', w.BOOL, w.LPCWSTR, c.POINTER(win.P))
    net = win.P()
    win.check(convert('S-1-15-3-1', c.byref(net)))
    try:
        group = Group(net, 4)  # SE_GROUP_ENABLED
        caps = win.Capabilities(sid, c.addressof(group), 1, 0)

        def verify(process):
            token = w.HANDLE()
            win.check(win.open_token(process, 8, c.byref(token)))
            try:
                def query(kind):
                    size = w.DWORD()
                    win.token_info(token, kind, None, 0, c.byref(size))
                    value = c.create_string_buffer(size.value)
                    win.check(win.token_info(token, kind, value, size, c.byref(size)))
                    return value
                capabilities = query(30)
                if (w.DWORD.from_buffer(query(29)).value != 1
                        or not win.equal_sid(win.P.from_buffer(query(31)), sid)
                        or w.DWORD.from_buffer(capabilities).value != 1
                        or not win.equal_sid(Groups.from_buffer(capabilities).first.sid, net)):
                    raise RuntimeError('Different transport token, application or network capability')
            finally:
                win.close(token)

        yield caps, verify
    finally:
        win.free(net)


def _transport(workspace, arguments, prompt, event, progress):
    """Start suspended in the one-process job. Check the token before releasing stdin."""
    from . import windows_numeric as win
    c, w = win.c, win.w
    cli, work, home, sid, environment = workspace
    request, stdout, stderr = (cli.parent/name for name in ('stdin', 'stdout', 'stderr'))
    request.write_bytes(prompt.encode('utf-8'))
    with (win.job_container() as job, _transport_capability(win, sid) as (caps, verify),
          request.open('rb') as source, stdout.open('wb') as messages, stderr.open('wb') as errors):
        handles = (w.HANDLE*3)(*(win.msvcrt.get_osfhandle(x.fileno()) for x in (source, messages, errors)))
        size = win.SIZE()
        win.init(None, 3, 0, c.byref(size))
        attrs = c.create_string_buffer(size.value)
        win.check(win.init(attrs, 3, 0, c.byref(size)))
        process = win.Process()
        try:
            jobs = (w.HANDLE*1)(job)
            for number, data in ((0x20009, caps), (0x20002, handles), (0x2000D, jobs)):
                win.check(win.set_attr(attrs, 0, number, c.byref(data), c.sizeof(data), None, None))
            info = win.Startup(cb=c.sizeof(win.Startup), flags=0x100, stdin=handles[0],
                               stdout=handles[1], stderr=handles[2], attributes=c.addressof(attrs))
            command = c.create_unicode_buffer(subprocess.list2cmdline([str(cli), *arguments]))
            block = c.create_unicode_buffer('\0'.join(f'{k}={v}' for k,v in sorted(environment.items()))+'\0')
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            win.check(win.create(str(cli), command, None, None, True, 0x80000|0x400|0x4, block, str(work),
                                 c.byref(info), c.byref(process)))
        finally:
            for handle in handles:
                os.set_handle_inheritable(handle, False)
            win.clear(attrs)
        try:
            verify(process.process)
            event('started', dict(pid=process.pid, created=psutil.Process(process.pid).create_time()))
            win.check(win.resume(process.thread) != 0xffffffff)
            times = [c.c_uint64() for _ in range(4)]
            while True:
                status = win.wait(process.process, 150)
                win.check(status in (0, 258))
                win.check(win.process_times(process.process, *(c.byref(t) for t in times)))
                if stdout.stat().st_size + stderr.stat().st_size > study_runtime.MAX_LOG_BYTES:
                    raise ValueError('CLI output allowance exhausted')
                progress((times[2].value+times[3].value)/10**7, home, stdout, status == 0)
                if status == 0:
                    break
            code = w.DWORD()
            win.check(win.exit_code(process.process, c.byref(code)))
            if code.value:
                raise RuntimeError('Codex CLI exited with status '+str(code.value))
        finally:
            if win.wait(process.process, 0) != 0:
                win.check(win.kill_job(job, 1))
                win.wait(process.process, 5000)
            win.close(process.thread)
            win.close(process.process)
    return stdout.read_text(encoding='utf-8')


def _request(brief, observations, reservation):
    """No real fold names, ledger locations, session tokens or evaluation material."""
    packet = dict(brief=brief, observations=observations, reserved=reservation)
    prompt = (
        'Implement the one authorized B-local brightness operator in candidate.py. '
        'Return complete UTF-8 source and tests/test_local.py text. Use no tools or markdown. '
        'Import only numpy and from support import moments in the source. Keep the same '
        'features(image,pitch) interface as the supplied W parent and preserve its nine float32 '
        'channels, coordinates and reflected borders. Append one float32 channel equal to '
        '(normalized intensity - 500 nm local mean) / maximum(500 nm local standard deviation, 1/255). '
        'Do not change the frozen global control, the support module or the training method. '
        'Write pytest tests using numpy, candidate, parent and os only. Read actual image patches '
        'with np.load(os.environ["NOMAD_TEST_PATCHES"], allow_pickle=False). pitch is a scalar '
        'in the archive and every other key is a native uint8 plane. Check all supplied planes, '
        'channel preservation, dtype, shape, finiteness and the new channel. No fabricated data. '
        'Do not read any other files, inspect the environment, use a network or run commands. '
        'The independent controller will run the tests and check numeric outputs. For action '
        'submit leave cause empty. For blocked give a concrete cause with empty source and tests.\n'
        + canonical(packet))
    return dict(instructions=prompt, schema=_SCHEMA)


def _object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('Duplicate implementation response property')
    return dict(pairs)


class _Reply:
    """Parse complete JSONL events incrementally so a second turn or a tool call terminates the job."""
    def __init__(self, limits, event, account):
        self.limits, self.event, self.account = limits, event, account
        self.offset = 0
        self.state = 'initial'
        self.text = None

    def update(self, path, done):
        with path.open('rb') as stream:
            stream.seek(self.offset)
            for line in stream:
                if not done and not line.endswith(b'\n'):
                    break
                self.offset += len(line)
                self._accept(json.loads(line, object_pairs_hook=_object))

    def _accept(self, msg):
        kind = msg['type']
        if self.state == 'initial' and kind == 'thread.started':
            self.state = 'thread'
            self.event('thread', dict(thread=msg['thread_id']))
        elif self.state == 'thread' and kind == 'turn.started':
            self.state = 'turn'
            self.event('turn', {})
        elif self.state == 'turn' and kind in ('item.started', 'item.updated', 'item.completed'):
            item = msg['item']
            if item['type'] not in ('agent_message', 'reasoning'):
                raise ValueError('An implementation turn attempted an unapproved tool')
            if kind == 'item.completed' and item['type'] == 'agent_message':
                if (self.text is not None or type(item['text']) is not str
                        or len(item['text']) > self.limits['max_response_chars']):
                    raise ValueError('Duplicate or oversize implementation response')
                self.text = item['text']
        elif self.state == 'turn' and kind == 'turn.completed':
            usage = {k:msg['usage'][k] for k in ('input_tokens', 'output_tokens')}
            if any(type(v) is not int or v < 0 for v in usage.values()):
                raise ValueError('Invalid CLI usage')
            self.state = 'complete'
            self.account['reported_tokens'] = sum(usage.values())
            self.account['token_breakdown'] = usage
            self.event('usage', usage)
            if any(v > self.limits['max_'+k] for k,v in usage.items()):
                raise ValueError('Implementation input or output token allowance exhausted')
        else:
            raise ValueError('Invalid or incomplete single-turn CLI event sequence')

    def result(self):
        if self.state != 'complete' or not self.text:
            raise ValueError('Missing implementation answer or final CLI usage')
        result = json.loads(self.text, object_pairs_hook=_object)
        if (type(result) is not dict or set(result) != set(_SCHEMA['properties'])
                or any(type(v) is not str for v in result.values())):
            raise ValueError('Invalid structured coding response')
        return result


def _limits(config, reservation, overrides):
    tokens = int(reservation['agent_tokens'])
    limits = dict(turn_seconds=min(7200, config['worker_timeout_seconds'], reservation['wall_seconds']),
                  max_input_tokens=tokens, max_output_tokens=tokens, max_response_chars=2*128*1024)
    for key, value in (overrides or {}).items():
        if (key not in limits or isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or value <= 0 or (key != 'turn_seconds' and type(value) is not int)):
            raise ValueError('Invalid implementation turn limit')
        limits[key] = min(limits[key], value)
    if not limits['turn_seconds'] or not reservation['cpu_seconds'] or not reservation['storage_bytes']:
        raise ValueError('No resource allowance for an implementation')
    if config['agent_backend'] == 'codex' and not tokens:
        raise ValueError('No agent tokens reserved for a Codex turn')
    return limits


class _Meter:
    """Meter a single implementation independently of the reserved training jobs."""
    def __init__(self, root, config, reservation, limits, on_event):
        self.root, self.reservation, self.limits = root, reservation, limits
        self.on_event = on_event
        self.period = config['heartbeat_seconds']
        self.start = self.heartbeat = time.monotonic()
        self.cpu = time.process_time()
        self.before = study_process.directory_size(root)
        self.children = {}
        self.usage = study_queue.empty_cost()
        self.account = dict(reported_tokens=0, token_breakdown=None)

    def event(self, kind, values):
        if self.on_event is not None:
            self.on_event(kind, values)

    def measure(self, scratch=None):
        used = self.usage
        used['wall_seconds'] = time.monotonic()-self.start
        used['cpu_seconds'] = time.process_time()-self.cpu+sum(self.children.values())
        size = study_process.directory_size(self.root)-self.before
        if scratch:
            size += study_process.directory_size(scratch)
        used['storage_bytes'] = max(used['storage_bytes'], size)
        tokens = self.account['reported_tokens']
        used['agent_tokens'] = self.reservation['agent_tokens'] if tokens is None else tokens
        return dict(used)

    def check(self, scratch=None):
        usage = self.measure(scratch)
        for key in ('wall_seconds', 'cpu_seconds', 'agent_tokens', 'storage_bytes'):
            if usage[key] > self.reservation[key]:
                raise study_process.LimitExceeded('Implementation exhausted '+key)
        if usage['wall_seconds'] > self.limits['turn_seconds']:
            raise TimeoutError('Implementation deadline reached')
        if time.monotonic()-self.heartbeat >= self.period:
            self.event('heartbeat', dict(usage=usage))
            self.heartbeat = time.monotonic()


def _codex(request, meter):
    metadata = _metadata(meter)
    meter.account['cli'] = metadata
    _require_clean(metadata)
    reply = _Reply(meter.limits, meter.event, meter.account)
    with _workspace() as workspace:
        cli, work, home, _, _ = workspace
        if encoder.sha256(cli) != metadata['executable']:
            raise ValueError('Configured CLI changed after capability verification')
        schema = work/'response.json'
        study_runtime.atomic(schema, request['schema'])
        meter.check(cli.parent)

        def progress(cpu, home, stdout, done):
            meter.children['transport'] = cpu
            reply.update(stdout, done)
            meter.check(cli.parent)

        def started(kind, values):
            meter.account['reported_tokens'] = None
            meter.event(kind, values)

        # Only the application receives a disposable credential. Never put a credential,
        # inherited environment, lease token, transcript or CLI error log in a research record.
        auth = home/'auth.json'
        try:
            shutil.copyfile(coding_agent._authentication(), auth)
            _transport(workspace, [*_arguments(schema), '-'], request['instructions'], started, progress)
        finally:
            auth.unlink(missing_ok=True)
    return reply.result()


def _validate_child():
    """Trusted validator host. The candidate only runs in candidate_build's numeric sandbox."""
    message = json.loads(sys.stdin.buffer.readline())
    roles.verify(message)
    search = message['search']
    if search not in GROUPS:
        raise ValueError('Unknown validation scope')
    field = min(f for f, row in MARKED.items() if row['group'] != search)
    spec = MARKED[field]['image']
    image = _read_array(Path(message['data_root']), spec, tuple(MANIFEST['shape_yx']))
    directory = Path(message['directory'])
    with closing(ResearchStore(message['database'])) as store:
        result = candidate_build.validate_submission(store, message['revision'], directory/'builds',
                                                     image=image, pitch=spec['axis_i_step_nm'])
    result.pop('log', None)
    response = roles.seal(dict(request=message['receipt'], result=result, field=field,
                               image=spec['sha256_uint8_c_order'], pitch=spec['axis_i_step_nm']))
    study_runtime.atomic(directory/'validation.json', response)


def _validate(config, root, directory, database, task, revision, meter):
    """Bound the full trusted host and its four isolated children, including failed validation."""
    message = roles.seal(dict(search=task['search'], data_root=str(config['data_root']), database=str(database),
                              directory=str(directory), revision=revision))
    command = [sys.executable, '-B', '-u', '-m', 'nomad_harness.study_backend']
    log = directory/'validator.log'
    with log.open('xb') as stream, subprocess.Popen(command, stdin=subprocess.PIPE, stdout=stream,
                                                      stderr=subprocess.STDOUT) as worker:
        try:
            with study_process._process_group(worker, psutil.Process(worker.pid)) as cpu:
                meter.event('validating', dict(pid=worker.pid, revision=revision))
                meter.check()
                worker.stdin.write((canonical(message)+'\n').encode('utf-8'))
                worker.stdin.close()
                try:
                    while worker.poll() is None:
                        meter.children['validator'] = cpu()
                        meter.check()
                        if log.stat().st_size > study_runtime.MAX_LOG_BYTES:
                            raise study_process.LimitExceeded('Validator log allowance exhausted')
                        try:
                            worker.wait(timeout=0.25)
                        except subprocess.TimeoutExpired:
                            pass
                finally:
                    meter.children['validator'] = cpu()
        finally:
            if worker.poll() is None:
                worker.kill()
                worker.wait(timeout=10)
    meter.check()
    if worker.returncode or not (directory/'validation.json').is_file():
        raise RuntimeError('Independent validator stopped without a receipt')
    response = _read(directory/'validation.json')
    result = response['result']
    if response['request'] != message['receipt'] or result['revision'] != revision:
        raise ValueError('Mismatched validator receipt')
    if result['passed'] is not True or result['stage'] != 'verified':
        raise ValueError('Independent validator failed at '+result['stage'])
    artifact = directory/'builds'/revision
    if Path(result['artifact']).resolve() != artifact or not artifact.is_dir():
        raise ValueError('Changed validator output location')
    result['artifact'] = artifact.relative_to(root).as_posix()
    return result


def _read(path):
    result = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_object)
    roles.verify(result)
    return result


def _scope(task):
    roles.verify(task)
    search = task['search']
    groups = sorted(set(GROUPS)-{search})
    arms = [m+task['parent'].removeprefix('W') for m in BRIGHTNESS]
    if (search not in GROUPS or task['folds'] != groups or task['parent'] not in ('W', 'W+E')
            or task['arms'] != arms or task['fits'] != len(arms)*len(groups)
            or len(task['trigger']) != 64 or set(task['trigger']) - set('0123456789abcdef')
            or task['id'] != '-'.join(('native', search, 'B', task['trigger']))):
        raise ValueError('Not a complete private B assignment')
    proof = task['observation']
    if (set(proof) != {'support', 'rank_loss'} or not set(proof['support']) <= set(groups)
            or not set(proof['rank_loss']) <= set(proof['support'])):
        raise ValueError('Unscoped private observations')
    reasons = {}
    comparisons = {a+' vs '+b for a,b in mechanisms.PAIRS if a == task['parent']}
    for g, items in proof['support'].items():
        ranks = {}
        for v in proof['rank_loss'].get(g, []):
            key = v['comparison'], v['cause']
            if (key in ranks or set(v) != {'comparison', 'cause', 'fraction'}
                    or type(v['fraction']) not in (int, float) or not 0 <= v['fraction'] <= 1):
                raise ValueError('Invalid private rank observation')
            ranks[key] = v['fraction']
        for row in items:
            key = row['comparison'], row['cause']
            zero = key == ('L and W', 'zero_faint') and task['parent'] == 'W'
            ranked = (row['comparison'] in comparisons and row['cause'] in ('recall_rank', 'faint_rank')
                      and ranks.pop(key, None) is not None)
            if set(row) != {'comparison', 'cause'} or not (zero or ranked):
                raise ValueError('Missing signed rank or zero-faint observation')
            reasons.setdefault(key, set()).add(g)
        if ranks or not items:
            raise ValueError('Unmatched private evidence')
    if not reasons or any(len(v) < 2 for v in reasons.values()):
        raise ValueError('A single region cannot fund a B implementation')


def _submit(session, lease, evidence, reservation, request, meter, backend):
    if backend == 'codex':
        answer = _codex(request, meter)
    elif backend == 'builtin':
        answer = dict(action='submit', source=operator_build.files('brightness_local')['candidate.py'],
                      tests=(operator_build.DIRECTORY/'check_brightness.py').read_text(encoding='utf-8'), cause='')
    else:
        raise ValueError('Unsupported implementation backend')
    meter.check()
    meter.account['answer'] = digest(answer)
    source, tests, cause = (answer[k] for k in ('source', 'tests', 'cause'))
    if answer['action'] == 'blocked' and not source and not tests:
        session.report_blocker(lease, cause, evidence)
        raise RuntimeError('The implementation agent reported a blocker. See the private brief history.')
    if answer['action'] != 'submit' or cause or not source.strip() or not tests.strip():
        raise ValueError('Expected either a complete revision or an explicit blocker')
    estimate = dict(reservation, agent_tokens=meter.account['reported_tokens'])
    result = session.submit(lease, {'candidate.py':source}, {'tests/test_local.py':tests}, estimate)
    return result['revision']


def _previous(directory, database, task, policy):
    if not (directory/'result.json').is_file():
        raise RuntimeError('Unsettled implementation. No automatic second turn is permitted.')
    assignment = _read(directory/'assignment.json')
    result = _read(directory/'result.json')
    if (assignment['task'] != task or assignment['policy'] != policy
            or result['assignment'] != assignment['receipt'] or result['id'] != task['id']
            or result['backend'] != policy['backend']):
        raise ValueError('Implementation grant or budget changed')
    if result['state'] == 'accepted':
        if not database.is_file():
            raise ValueError('Missing implementation database')
        with closing(ResearchStore(database)) as store:
            actual = study_native_plan.accepted_source(task, store, assignment['binding'])
            if actual != result['accepted'] or actual['backend'] != result['backend']:
                raise ValueError('Implementation differs from its source grants')
    elif result['state'] != 'blocked' or result['accepted'] is not None:
        raise ValueError('Unrecognized implementation state')
    return result


def turn(config, root, task, *, reservation, limits=None, on_event=None):
    """Hold the controller's complete two-arm reservation. This call cannot dispatch any fit."""
    _scope(task)
    checked_cost(reservation)
    backend = config['agent_backend']
    if reservation['fits'] != task['fits'] or backend not in ('codex', 'builtin'):
        raise ValueError('Wrong backend or incomplete B reservation')
    limits = _limits(config, reservation, limits)
    policy = dict(backend=backend, reservation=reservation, limits=limits)
    root = Path(root).resolve()
    area = root/'implementation'
    directory, database = area/digest(task['id']), area/'research.sqlite'
    if directory.exists():
        return _previous(directory, database, task, policy)
    scope = secrets.token_hex(16)
    splits = {secrets.token_hex(16):g for g in task['folds']}
    binding, brief = study_native_plan.assignment(task, scope, splits)
    assignment = roles.seal(dict(task=task, policy=policy, binding=binding))
    meter = _Meter(area, config, reservation, limits, on_event)
    directory.mkdir(parents=True, exist_ok=False)
    study_runtime.atomic(directory/'assignment.json', assignment)
    identifier = binding['id']
    accepted = reason = revision = None
    with closing(ResearchStore(database)) as store:
        store.add_search(scope, reservation)
        store.publish_evidence(brief['evidence_ids'][0], scope, binding['evidence'])
        store.add_brief(identifier, scope, brief, reservation)
        session = AgentSession(store, scope)
        lease = session.lease_next(scope, lease_seconds=limits['turn_seconds'])
        if lease.get('brief_id') != identifier or lease['brief'] != brief:
            raise ValueError('Unexpected private implementation lease')
        try:
            observations = [session.inspect(i) for i in brief['evidence_ids']]
            request = _request(brief, observations, reservation)
            meter.account['request'] = digest(request)
            meter.event('leased', dict(id=task['id'], backend=backend, request=digest(request)))
            meter.check()
            revision = _submit(session, lease['lease'], brief['evidence_ids'], reservation, request, meter, backend)
            validation = _validate(config, root, directory, database, task, revision, meter)
            meter.check()
            with store.db:
                store.record(scope, 'agent_usage', dict(brief=identifier, backend=backend,
                                                       revision=revision, **meter.account, **meter.usage))
            store.accept(revision, validation)
            accepted = study_native_plan.accepted_source(task, store, binding)
        except Exception as exc:
            reason = (type(exc).__name__+' '+str(exc))[:600]
            with store.db:
                store.db.execute("UPDATE briefs SET state='failed',token=NULL WHERE id=? AND state!='blocked'",
                                 (identifier,))
                store.record(scope, 'implementation_failure', dict(brief=identifier, reason=reason,
                             backend=backend, revision=revision, **meter.account, **meter.measure()))
    state = 'accepted' if accepted is not None else 'blocked'
    result = roles.seal(dict(id=task['id'], backend=backend, assignment=assignment['receipt'],
                             state=state, accepted=accepted, usage=meter.measure(), reason=reason,
                             **meter.account))
    study_runtime.atomic(directory/'result.json', result)
    return result


def candidate(root, plan, arm, fold):
    """Resolve source from an authenticated grant. A protected draw cannot change the implementation."""
    roles.verify(plan)
    if arm not in plan['arms'] or fold not in plan['folds']:
        raise ValueError('Unregistered study arm or fold')
    if plan['stage'] == 'contrast':
        source = plan['source_plan']
        roles.verify(source)
        if plan['search'] != source['search'] or plan['parent'] != source['parent']:
            raise ValueError('Changed half-contrast parent')
        method = plan['probes'][arm]['method']
        if method == source['parent']:
            return None
        return candidate(root, source, method, fold)
    revision = plan.get('revisions', {}).get(arm)
    if revision is None:
        if plan.get('implementation') is not None:
            raise ValueError('Missing approved source revision')
        return None
    protected = plan['stage'] in ('confirmation', 'outer')
    original = plan['source_plan'] if protected else plan
    roles.verify(original)
    if (original['stage'] != 'brightness' or original['search'] != plan['search']
            or (protected and plan['arm'] != arm) or arm not in original['arms']
            or any(plan[k][arm] != original[k][arm] for k in ('procedures', 'builds', 'revisions'))):
        raise ValueError('Different source, recipe, selection or study')
    area = Path(root).resolve()/'implementation'
    directory = area/digest(original['id'])
    assignment = _read(directory/'assignment.json')
    result = _read(directory/'result.json')
    task = assignment['task']
    if (assignment['receipt'] != result['assignment'] or result['state'] != 'accepted'
            or result['accepted'] != original['implementation'] or result['id'] != original['id']
            or any(original[k] != task[k] for k in ('id', 'search', 'trigger', 'parent', 'arms', 'folds'))
            or original['procedures'][arm] != Procedure(arm).record()):
        raise ValueError('Changed private implementation assignment')
    database = area/'research.sqlite'
    if not database.is_file():
        raise ValueError('Missing signed source database')
    with closing(ResearchStore(database)) as store:
        verified = study_native_plan.accepted_source(task, store, assignment['binding'])
        if (verified != result['accepted'] or verified['backend'] != result['backend']
                or result['backend'] != assignment['policy']['backend']):
            raise ValueError('Unverified implementation grant')
        if plan['stage'] == 'outer':
            if fold != original['search']:
                raise ValueError('Foreign outer fold')
            # No private grant for the excluded field exists. The selected recipe must be
            # common to every development fold before its independent outer retraining.
            bundles = [study_native_plan.candidate(original, arm, g, store) for g in original['folds']]
            if any(v != bundles[0] for v in bundles):
                raise ValueError('Split-dependent candidate source')
            return bundles[0]
        return study_native_plan.candidate(original, arm, fold, store)


def for_spec(root, plan, spec):
    """Return just the candidate.py and support.py texts for this registered procedure, or None."""
    split = roles.Split(**spec['split'])
    method = spec['method']
    if spec['revision'] is None and not (plan and plan.get('revisions', {}).get(method)):
        return None
    if not plan:
        raise ValueError('Missing implementation plan')
    roles.verify(plan)
    phase = plan['stage'] if plan['stage'] in ('outer', 'confirmation') else 'adaptive'
    if (split.search != plan['search'] or split.phase != phase or method not in plan['arms']
            or spec != study_queue.procedure(split, method, Procedure(**plan['procedures'][method]),
                                             plan['builds'][method], revision=plan['revisions'][method])):
        raise ValueError('Procedure differs from the registered grant')
    return candidate(root, plan, method, split.fold)


def for_lease(root, queue, lease):
    """Resolve only the current role. Dispatch strips the source before independent evaluation."""
    if not queue._matches(lease) or Path(root).resolve() != Path(queue.root).resolve():
        raise ValueError('Foreign or expired implementation lease')
    registered = queue.authorization(lease['comparison'])
    auth = registered['authorization']
    plan = auth.get('plan')
    role = lease['role']
    if role in ('fit', 'calibrate', 'infer', 'evaluate'):
        spec = queue.spec(lease['job'])
        if spec not in registered['jobs']:
            raise ValueError('Different leased procedure')
        return for_spec(root, plan, spec)
    if role in ('observe', 'assess'):
        return None
    if role != 'inspect':
        raise ValueError('Unexpected implementation role')
    task = auth['batch'][lease['field']]
    if task['kind'] not in ('profile', 'probe', 'replay'):
        return None
    roles.verify(plan)
    arm, fold = task['arm'], task['fold']
    if (task['search'] != registered['search'] or task['search'] != plan['search']
            or MARKED[task['field']]['group'] != fold):
        raise ValueError('Foreign inspection request')
    if task['kind'] == 'replay':
        spec = queue.spec(plan['source_job'])
        if (spec['method'] != arm or spec['split']['fold'] != fold or arm != plan['arm']
                or task['field'] != plan['replay']['field'] or spec['revision'] != plan['revisions'][arm]):
            raise ValueError('Saved replay source changed')
        return for_spec(root, plan['source_plan'], spec)
    if task['operation'] != plan['operations'][arm]:
        raise ValueError('Unmatched inspection operation')
    if task['kind'] == 'probe':
        if plan['stage'] != 'contrast':
            return None
        method = plan['probes'][arm]['method']
        spec = queue.spec(plan['control_jobs'][method][fold])
        if spec['method'] != method or spec['split']['fold'] != fold or spec['split']['search'] != plan['search']:
            raise ValueError('Changed contrast fit')
        return for_spec(root, plan['source_plan'], spec)
    return candidate(root, plan, arm, fold)


if __name__ == '__main__':
    _validate_child()
