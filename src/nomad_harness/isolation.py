"""Deny-by-default numeric workers with explicit read/write grants.

This boundary is for numeric candidate/build processes. Coding backends require
a separate authority boundary; this module never grants network access.
"""
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def sandbox_command(command, readonly, writable):
    executable = shutil.which('sandbox-exec')
    if platform.system() != 'Darwin' or not executable:
        raise RuntimeError('This adapter requires macOS with sandbox-exec. Run on a supported host.')
    read = {Path(p).resolve() for p in readonly}
    write = {Path(p).resolve() for p in writable}
    # System libraries and the pinned interpreter are readable, never writable.
    read.update(Path(p).resolve() for p in ('/System', '/usr', '/bin', '/sbin', '/Library/Apple',
                                           sys.base_prefix, sys.prefix))
    profile = ['(version 1)', '(deny default)', '(allow process-exec process-fork)',
               '(allow signal (target self))', '(allow sysctl-read)', '(allow file-read-metadata)',
               '(allow file-read* (literal "/"))',
               '(allow file-read* (literal "/dev/urandom") (literal "/dev/random") (literal "/dev/null"))',
               '(allow file-write* (literal "/dev/null"))']
    profile += [f'(allow file-read* file-map-executable (subpath {json.dumps(str(p))}))' for p in sorted(read | write)]
    profile += [f'(allow file-write* (subpath {json.dumps(str(p))}))' for p in sorted(write)]
    return [executable, '-p', '\n'.join(profile), *map(str, command)]


def run_numeric(command, readonly, output, timeout=60, max_log_bytes=1024*1024):
    if os.name=='nt':
        from .windows_numeric import run
        return run(command,readonly,output,timeout,max_log_bytes)
    import resource
    started = time.monotonic()
    initial = resource.getrusage(resource.RUSAGE_CHILDREN)
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    environment = {'PATH': '/usr/bin:/bin', 'LANG': 'en_US.UTF-8', 'PYTHONNOUSERSITE': '1',
                   'PYTHONDONTWRITEBYTECODE': '1', 'OMP_NUM_THREADS': '2',
                   'PYTEST_DISABLE_PLUGIN_AUTOLOAD': '1',
                   'OPENBLAS_NUM_THREADS': '2', 'VECLIB_MAXIMUM_THREADS': '2',
                   'TMPDIR': str(output)}
    log = output/'worker.log'
    with log.open('wb') as stream:
        process = subprocess.Popen(sandbox_command(command, readonly, [output]), cwd=output,
                                   env=environment, stdin=subprocess.DEVNULL, stdout=stream,
                                   stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            from .engine import terminate_worker
            terminate_worker(process)
            raise
    if log.stat().st_size > max_log_bytes:
        raise ValueError('Candidate exceeded output log limit')
    final = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (final.ru_utime-initial.ru_utime)+(final.ru_stime-initial.ru_stime)
    elapsed = time.monotonic()-started
    return dict(returncode=code,log=log.read_text(errors='replace'),cpu_seconds=cpu,
                worker_seconds=elapsed,wall_seconds=elapsed)


def verify_boundary():
    with tempfile.TemporaryDirectory(prefix='nomad-isolation-') as temp:
        root = Path(temp)
        secret = root/'sealed.txt'
        secret.write_text('sealed sentinel')
        allowed = root/'allowed'; allowed.mkdir()
        program = allowed/'probe.py'
        program.write_text('''import pathlib,socket,sys
import numpy,scipy,sklearn
for action in (lambda:pathlib.Path(sys.argv[1]).read_text(),
               lambda:pathlib.Path(sys.argv[1]).write_text("overwrite"),
               lambda:pathlib.Path(__file__).write_text("overwrite")):
    try: action()
    except PermissionError: pass
    else: raise RuntimeError("Authority boundary did not deny access")
pathlib.Path("grant.txt").write_text("output works")
try: socket.create_connection(("127.0.0.1", int(sys.argv[2])), timeout=2)
except (PermissionError,TimeoutError): pass
else: raise RuntimeError("Worker reached a private listener")
print("read, write, network denied; pinned numeric runtime available")
''')
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0))
            listener.listen()
            endpoint = listener.getsockname()
            with socket.create_connection(endpoint,timeout=2),listener.accept()[0]:
                pass
            result = run_numeric([sys.executable, program, secret, str(endpoint[1])], [allowed], root/'output')
            listener.setblocking(False)
            try:
                client,_ = listener.accept()
            except BlockingIOError:
                pass
            else:
                client.close()
                raise RuntimeError('Worker connection reached the test listener')
        if (result['returncode'] or secret.read_text() != 'sealed sentinel'
                or (root/'output'/'grant.txt').read_text()!='output works'):
            raise RuntimeError(f'Isolation probe failed: {result["log"]}')
        return result
