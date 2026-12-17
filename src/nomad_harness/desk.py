"""A repository-scoped, attached tmux or psmux workspace for interactive operation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from urllib.request import urlopen
import uuid
import webbrowser

import psutil

from .data import ROOT
from .attempt_usage import totals
from .supervision import lock_controller
from .smoothing import write_record


STATE = ROOT / '.nomad' / 'desk'
SESSION = 'interplane-' + hashlib.sha256(os.path.normcase(str(ROOT)).encode()).hexdigest()[:6]
PANE = ROOT / 'scripts' / 'workspace_pane.py'
VIEWS = ('Overview', 'Research', 'Journal', 'Monitor', 'Jobs', 'Trials')


def microscopy_urls():
    """Find live microscopy desks for this checkout without assuming the default port."""
    addresses = set()
    for process in psutil.process_iter(['name']):
        if not (process.info['name'] or '').lower().startswith('python'):
            continue
        try:
            args = process.cmdline()
            if '-m' not in args:
                continue
            position = args.index('-m')+1
            if args[position:position+2]!=['microscopy','desk'] or Path(process.cwd()).resolve()!=ROOT.resolve():
                continue
            for socket in process.net_connections(kind='tcp'):
                if socket.status!=psutil.CONN_LISTEN:
                    continue
                host,port = socket.laddr
                if host in ('127.0.0.1','0.0.0.0'):
                    addresses.add(f'http://127.0.0.1:{port}/')
                elif host in ('::1','::'):
                    addresses.add(f'http://[::1]:{port}/')
        except (OSError,psutil.Error):
            continue
    return sorted(addresses)


def _timing_root(root):
    if os.name == 'nt':
        from .win_usage import SharedUsagePath
        return SharedUsagePath(root)
    return root


def _timings(db, root, identity):
    """Let a sampler replace its live snapshot while the desk reads the previous one."""
    root = _timing_root(root)
    until = time.monotonic()+0.5
    while True:
        try:
            return totals(db,root,identity)
        except PermissionError as exc:
            if (os.name!='nt' or not exc.filename or Path(exc.filename).parent != root/'usage'
                    or time.monotonic()>=until):
                raise
            time.sleep(0.025)


def trial_status(root=STATE.parent/'trials', *, timings=True, only=None):
    """Only disclose coverage and timing while a comparison is still in progress."""
    records = []
    for path in sorted(root.glob('*/ledger.sqlite')):
        if only is not None and path.parent.name not in only:
            continue
        try:
            db = sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=.3)
            try:
                db.execute('BEGIN')
                study = db.execute('SELECT id,state,started,updated,manifest_hash FROM study').fetchone()
                if not study:
                    continue
                stages = db.execute("""SELECT phase,count(*),sum(state='committed'),
                    sum(state='blocked'),sum(attempt) FROM jobs GROUP BY phase ORDER BY min(rowid)""").fetchall()
                current = db.execute("SELECT phase,fold,method,leased_at FROM jobs WHERE state='leased'").fetchone()
                usage = _timings(db,path.parent,study[-1]) if timings else {}
            finally:
                db.close()
        except sqlite3.OperationalError:
            # The first connection creates the schema before publishing the manifest.
            continue
        name,status,started,updated,identity = study
        records.append(dict(id=name,status=status,started=started,updated=updated,registration=identity,
            stages=[dict(phase=s,total=t,done=d,blocked=b,attempts=a) for s,t,d,b,a in stages],
            current=dict(phase=current[0],fold=current[1],method=current[2],since=current[3]) if current else None,
            **usage))
    return sorted(records,key=lambda r:r['started'])


def show_progress(records,trials):
    by_name = {t['id']:t for t in trials}
    for row in records:
        name = row.get('trial_id')
        if row['status']=='running' and name in by_name and by_name[name]['stages']:
            phase = by_name[name]['stages'][-1]
            row['label'] = f"{name} · {phase['phase']} {phase['done']}/{phase['total']}"
            row['progress'] = phase
    return records


def command_history(state=STATE, *, progress=True):
    """Expose command names, scope and status while keeping raw arguments and stdout local."""
    records = []
    for source in (state/'commands').glob('*/request.json'):
        request = json.loads(source.read_text(encoding='utf-8'))
        args = request['arguments']
        label = args[0]
        for key in ('--area','--id','--search','--thread','--round'):
            if key in args and args.index(key)+1 < len(args):
                value = args[args.index(key)+1]
                if re.fullmatch('[A-Za-z0-9_-]{1,64}',value):
                    label += ' · '+value
        if args[0] in ('diagnose','trial'):
            label += ''.join(' · '+arg for arg in args[1:] if arg in ('register','execute','replay'))
        directory = source.parent
        result, running = directory/'result.json', directory/'running.json'
        exit_code, ended = None, None
        if result.is_file():
            closed = json.loads(result.read_text())
            ended = closed['ended']
            exit_code = closed['exit_code']
            status = 'complete' if exit_code == 0 else 'failed'
        elif running.is_file():
            worker = json.loads(running.read_text())
            try:
                process = psutil.Process(worker['pid'])
                status = 'running' if process.create_time()==worker['created'] else 'interrupted'
            except psutil.NoSuchProcess:
                status = 'interrupted'
        else:
            status = 'starting' if time.time()-request['started'] < 30 else 'interrupted'
        row = dict(id=directory.name,label=label,started=request['started'],ended=ended,
                   exit_code=exit_code,status=status)
        if args[0] in ('start','resume') and '--id' in args and args.index('--id')+1<len(args):
            row['study_id'] = args[args.index('--id')+1]
        if args[0]=='trial' and '--id' in args and args.index('--id')+1<len(args):
            row['trial_id'] = args[args.index('--id')+1]
        if args[0]=='cycle' and args[-1] in ('run','resume') and '--id' in args and args.index('--id')+1<len(args):
            row['cycle_id'] = args[args.index('--id')+1]
        records.append(row)
    if progress:
        active = {r['trial_id'] for r in records if r.get('trial_id') and r['status']=='running'}
        if active:
            show_progress(records,trial_status(state.parent/'trials',timings=False,only=active))
    return sorted(records,key=lambda row: row['started'])


class Commands:
    """Share read-only command history between display requests. Admission uses a fresh scan."""
    def __init__(self, state=STATE):
        self.state = state
        self.lock = threading.Lock()
        self.version = None
        self.workers = []
        self.jobs = []

    def read(self):
        with self.lock:
            root = self.state/'commands'
            # Lifecycle files are atomically published in their command directory.
            version = ()
            if root.is_dir():
                with os.scandir(root) as entries:
                    version = tuple(sorted((e.name,e.stat().st_mtime_ns) for e in entries
                                           if e.is_dir(follow_symlinks=False)))
            if self.version != version or any(not p.is_running() for p in self.workers):
                jobs = command_history(self.state,progress=False)
                workers = []
                for job in jobs:
                    if job['status']=='starting':
                        version = None
                    elif job['status']=='running':
                        row = json.loads((root/job['id']/'running.json').read_text(encoding='utf-8'))
                        try:
                            process = psutil.Process(row['pid'])
                            if process.create_time()==row['created']:
                                workers.append(process)
                            else:
                                version = None
                        except psutil.NoSuchProcess:
                            version = None
                self.version, self.jobs, self.workers = version, jobs, workers
            return [dict(j) for j in self.jobs]


def executable():
    key = 'psmux' if os.name == 'nt' else 'tmux'
    found = shutil.which(key)
    if not found and os.name == 'nt':
        # A Winget installation can postdate the shell that launched this process.
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as environment:
            user_path = winreg.QueryValueEx(environment, 'Path')[0]
        found = shutil.which(key, path=os.path.expandvars(user_path))
    if not found:
        raise RuntimeError(f'{key} is required to open the research workspace')
    return found


def pane(view, arg):
    return [sys.executable, '-X', 'utf8', str(PANE), view, str(arg)]


class Workspace:
    def __init__(self, port):
        self.port = port
        self.program = executable()
        self.url = f'http://127.0.0.1:{port}'

    def mux(self, *args, check=True):
        result = subprocess.run([self.program, *args], cwd=ROOT, capture_output=True,
                                encoding='utf-8', errors='replace', timeout=12)
        if check and result.returncode:
            raise RuntimeError(f'{args[0]} failed. ' + (result.stderr or result.stdout).strip())
        return result

    def exists(self):
        return self.mux('has-session', '-t', SESSION, check=False).returncode == 0

    def windows(self):
        result = self.mux('list-windows', '-t', SESSION, '-F', '#{window_name}')
        return set(result.stdout.strip().splitlines())

    def attached(self):
        result = self.mux('list-clients', '-t', SESSION, '-F', '#{session_name}', check=False)
        return SESSION in result.stdout.splitlines()

    def attach(self, create):
        command = [self.program]
        if create:
            command += ['new-session', '-s', SESSION, '-n', VIEWS[0], '--', *pane(VIEWS[0], self.port)]
        else:
            command += ['attach-session', '-t', SESSION]
        if os.name == 'nt':
            wt = shutil.which('wt.exe')
            if not wt:
                raise RuntimeError('Windows Terminal is required to attach the headed research workspace')
            subprocess.run([wt, '-w', SESSION, 'new-tab', '--title', 'INTERPLANE  |  Research',
                            '--tabColor', '#247C69', '--suppressApplicationTitle', '-d', str(ROOT),
                            *command], cwd=ROOT, check=True, timeout=12)
        elif create:
            self.mux('new-session', '-d', '-s', SESSION, '-n', VIEWS[0], *pane(VIEWS[0], self.port))
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if self.exists() and (os.name != 'nt' or self.attached()):
                return
            time.sleep(.25)
        raise RuntimeError(f'No attached terminal for {SESSION}. Inspect {Path(self.program).stem} list-sessions.')

    def window(self, name, args):
        self.mux('new-window', '-d', '-t', SESSION+':', '-n', name, '-c', str(ROOT),
                 *(['--'] if os.name=='nt' else []), *args)

    def refresh(self, view):
        if view not in VIEWS or view not in self.windows():
            raise ValueError('Unknown workspace view')
        target = SESSION+':'+view
        current = self.mux('list-panes', '-t', target, '-F', '#{pane_start_command}').stdout.strip()
        if '\n' in current or not current.replace('"','').endswith(f'{PANE} {view} {self.port}'):
            raise ValueError('The requested window does not contain just the managed view')
        self.mux('respawn-pane', '-k', '-t', target, *(['--'] if os.name=='nt' else []),
                 *pane(view, self.port))

    def theme(self):
        for option, value in (
                ('status-style', 'bg=#163D39,fg=#B1CDC5'),
                ('status-left-length', '20'), ('status-left', '  INTERPLANE    '),
                ('status-right-length', '28'), ('status-right', '  #S   %H:%M  '),
                ('window-status-format', ' #I  #W '),
                ('window-status-current-format', ' #I  #W '),
                ('window-status-current-style', 'bg=#6CE0BC,fg=#101F23,bold'),
                ('mouse', 'on')):
            self.mux('set-option', '-t', SESSION, option, value)

    def healthy(self):
        try:
            with urlopen(self.url+'/api/health', timeout=1) as response:
                state = json.load(response)
            return state.get('service') == 'interplane' and state.get('session') == SESSION
        except (OSError, ValueError):
            return False

    def ensure(self, refresh=None):
        STATE.mkdir(parents=True, exist_ok=True)
        with (STATE / 'launch.lock').open('a+b') as lock:
            # Only serialize session setup. Independent jobs can run concurrently.
            deadline = time.monotonic() + 35
            while True:
                try:
                    lock_controller(lock)
                    break
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f'Another caller is still preparing {SESSION}')
                    time.sleep(.15)
            create = not self.exists()
            if create or (os.name == 'nt' and not self.attached()):
                self.attach(create)
            windows = self.windows()
            active = next((line.split()[0] for line in self.mux('list-windows', '-t', SESSION,
                           '-F', '#{window_index} #{window_active}').stdout.splitlines()
                           if line.endswith(' 1')), None)
            if not windows.intersection(VIEWS):
                raise RuntimeError(f'The session {SESSION} has no recognized harness windows')
            if create or refresh:
                self.theme()
            for name in VIEWS:
                if name not in windows:
                    self.window(name, pane(name, self.port))
                elif refresh in (name, 'all'):
                    self.refresh(name)
            if active and refresh:
                self.mux('select-window', '-t', SESSION+':'+active)
            deadline = time.monotonic()+12
            while time.monotonic() < deadline:
                if set(VIEWS) <= self.windows() and self.healthy():
                    print(f'{SESSION}    {self.url}    {Path(self.program).stem} attach -t {SESSION}', flush=True)
                    return
                time.sleep(.3)
            raise RuntimeError(f'Workspace or dashboard is incomplete. Inspect {SESSION} windows and port {self.port}.')


def execute(identifier):
    if not re.fullmatch('[a-f0-9]{32}', identifier):
        raise ValueError('Unknown command ID')
    work = STATE/'commands'/identifier
    request = json.loads((work/'request.json').read_text(encoding='utf-8'))
    args = request['arguments']
    if not args or args[0] in ('desk', 'monitor', 'submit'):
        raise ValueError('Invalid workspace command')
    result = work/'result.json'
    if result.exists():
        raise ValueError('This command has already finished')
    if args[0] in ('start', 'benchmark') and '--foreground' not in args:
        args.append('--foreground')
    with (work/'command.lock').open('a+b') as lock, (work/'output.log').open('x', encoding='utf-8') as log:
        lock_controller(lock)
        current = psutil.Process()
        write_record(work/'running.json',dict(pid=current.pid,created=current.create_time()))
        code = 1
        try:
            process = subprocess.Popen([sys.executable, '-X', 'utf8', '-u', '-m', 'nomad_harness.launch', *args],
                                       cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       encoding='utf-8',env=dict(os.environ,PYTHONUTF8='1'))
            for line in process.stdout:
                print(line, end='', flush=True)
                log.write(line)
                log.flush()
            code = process.wait()
        finally:
            write_record(result,dict(exit_code=code,ended=time.time()))
        return code


def dispatch(arguments, port=8765, wait=True):
    if (not arguments or not re.fullmatch('[a-z][a-z0-9-]*', arguments[0])
            or arguments[0] in ('submit','monitor','desk')):
        raise ValueError('Supply one finite harness command')
    desk = Workspace(port)
    desk.ensure()
    identifier = uuid.uuid4().hex
    work = STATE/'commands'/identifier
    work.mkdir(parents=True)
    write_record(work/'request.json',dict(arguments=arguments, started=time.time()))
    title = arguments[0]
    if title=='trial' and '--id' in arguments and arguments.index('--id')+1<len(arguments):
        candidate = arguments[arguments.index('--id')+1]
        if re.fullmatch('[a-z][a-z0-9-]{0,63}',candidate):
            title = candidate
    name = title+'-'+identifier[:5]
    try:
        desk.window(name, pane('Command', identifier))
    except Exception:
        write_record(work/'result.json',dict(exit_code=1,ended=time.time()))
        raise
    print(f'{name}    {work/"output.log"}', flush=True)
    if not wait:
        deadline = time.monotonic()+15
        while time.monotonic()<deadline:
            if (work/'result.json').exists():
                return json.loads((work/'result.json').read_text())['exit_code']
            if (work/'running.json').exists():
                print('Running in the attached workspace. Open Jobs to follow progress.',flush=True)
                return 0
            time.sleep(.1)
        raise TimeoutError('Command startup was not confirmed. Check the Jobs window.')
    position = 0
    while True:
        done = (work/'result.json').exists()
        if (work/'output.log').exists():
            with (work/'output.log').open(encoding='utf-8') as stream:
                stream.seek(position)
                print(stream.read(), end='', flush=True)
                position = stream.tell()
        if done:
            break
        if name not in desk.windows() and not (work/'result.json').exists():
            raise RuntimeError('Command pane closed without a result. Inspect ' + str(work))
        time.sleep(.6)
    return json.loads((work/'result.json').read_text())['exit_code']


def main():
    parser = argparse.ArgumentParser(prog='interplane desk')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--open', action='store_true')
    parser.add_argument('--jobs', action='store_true',help='Read the durable command history as JSON')
    parser.add_argument('--refresh', choices=(*VIEWS,'all'), help='Reload a harness view without touching job panes')
    args = parser.parse_args()
    if args.jobs:
        print(json.dumps(command_history(), indent=2))
        return
    desk = Workspace(args.port)
    desk.ensure(refresh=args.refresh)
    if args.open:
        webbrowser.open(desk.url)
    if os.name != 'nt' and not desk.attached():
        os.execv(desk.program, [desk.program, 'attach-session', '-t', SESSION])
