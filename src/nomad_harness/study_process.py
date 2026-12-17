"""Own one trusted role host and its isolated descendants, including resource accounting."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import psutil

from .study_queue import empty_cost
from .study_roles import seal, verify
from .study_runtime import atomic
from .supervision import stop_tree


class Stopped(RuntimeError):
    """Operator stop while a lease is running."""


class LimitExceeded(RuntimeError):
    """A measured resource, worker or heartbeat allowance was exhausted."""


def directory_size(root):
    if not root.is_dir():
        return 0
    total = 0
    for folder, _, files in root.walk():
        for name in files:
            try:
                total += (folder/name).stat(follow_symlinks=False).st_size
            except FileNotFoundError:
                pass
    return total


def stored(root):
    """Count artifacts and records, excluding transient write-ahead logs."""
    return sum(directory_size(root/k) for k in ('objects','grid-cache','features','reports','attempts','staging')) + sum(
        p.stat().st_size for p in root.iterdir() if p.is_file() and not p.name.endswith(('-shm','-wal')))


@contextmanager
def _windows_job(worker, host):
    """Bind the venv redirector and Python host before releasing their input pipe."""
    from . import windows_numeric as win
    c, w = win.c, win.w

    class Accounting(c.Structure):
        _fields_ = [(k,c.c_int64) for k in ('user','kernel','period_user','period_kernel')] + [
            (k,w.DWORD) for k in ('faults','total','active','terminated')]

    job = win.create_job(None,None)
    win.check(job)
    try:
        limits = win.ExtendedLimits()
        limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win.check(win.limit_job(job,9,c.byref(limits),c.sizeof(limits)))
        assign = win.api(win.kernel,'AssignProcessToJobObject',w.BOOL,w.HANDLE,w.HANDLE)
        contains = win.api(win.kernel,'IsProcessInJob',w.BOOL,w.HANDLE,w.HANDLE,c.POINTER(w.BOOL))
        open_process = win.api(win.kernel,'OpenProcess',w.HANDLE,w.DWORD,w.BOOL,w.DWORD)
        query = win.api(win.kernel,'QueryInformationJobObject',w.BOOL,w.HANDLE,c.c_int,win.P,w.DWORD,win.P)
        win.check(assign(job,int(worker._handle)))
        for sub in host.children(recursive=True):
            handle = open_process(0x1000 | 0x0100 | 0x0001,False,sub.pid)
            win.check(handle)
            try:
                member = w.BOOL()
                win.check(contains(handle,job,c.byref(member)))
                if not member.value:
                    win.check(assign(job,handle))
            finally:
                win.close(handle)

        def cpu():
            info = Accounting()
            win.check(query(job,1,c.byref(info),c.sizeof(info),None))
            return (info.user+info.kernel)/10**7

        yield cpu
    finally:
        win.close(job)


@contextmanager
def _process_group(worker, host):
    if os.name == 'nt':
        with _windows_job(worker,host) as cpu:
            yield cpu
    else:
        visited = {}
        def cpu():
            try:
                processes = [host,*host.children(recursive=True)]
            except psutil.NoSuchProcess:
                return sum(visited.values())
            for process in processes:
                try:
                    times = process.cpu_times()
                    visited[process.pid,process.create_time()] = times.user+times.system
                except psutil.NoSuchProcess:
                    continue
            return sum(visited.values())
        yield cpu


def _folder(queue, lease):
    return (queue.root/'staging'/lease['fence']).resolve()


def _response(folder, message):
    payload = json.loads((folder/'response.json').read_text(encoding='utf-8'))
    verify(payload)
    if (payload['request'] != message['receipt'] or payload['fence'] != message['fence']
            or (payload['result'] is None) == (payload['error'] is None)):
        raise ValueError('Invalid or crossed executor response')
    if payload['result'] is not None:
        verify(payload['result'])
    return payload


def _progress(queue, lease, usage, before, cpu, host, limits):
    usage.update(cpu_seconds=max(usage['cpu_seconds'],cpu()),
                 wall_seconds=max(usage['wall_seconds'],time.time()-lease['started']),
                 storage_bytes=max(0,stored(queue.root)-before))
    if not queue.heartbeat(lease, usage, pid=host.pid, created=host.create_time()):
        raise RuntimeError('Lost study role lease')
    if limits:
        for resource, limit in limits.items():
            if usage[resource] > limit:
                raise LimitExceeded(resource+' allowance exhausted')


def _attempt(queue, lease, data, runtime, usage, before, limits):
    folder = _folder(queue,lease)
    folder.mkdir(parents=True, exist_ok=False)
    message = seal(dict(fence=lease['fence'], request=data, runtime=runtime,
                        config=queue.config, storage_at_start=before))
    atomic(folder/'request.json',message)
    args = [sys.executable, '-B','-u','-m','nomad_harness.study_executor', str(folder)]
    deadline = time.monotonic()+queue.config['worker_timeout_seconds']
    log = queue.root/'attempts'/(lease['fence']+'.log')
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('xb') as output, subprocess.Popen(args,stdin=subprocess.PIPE, stdout=output,
                                                  stderr=subprocess.STDOUT) as worker:
        host = psutil.Process(worker.pid)
        try:
            with _process_group(worker,host) as cpu:
                _progress(queue,lease,usage,before,cpu,host,limits)
                worker.stdin.write((message['receipt']+'\n').encode('ascii'))
                worker.stdin.close()
                heartbeat = time.monotonic()+queue.config['heartbeat_seconds']
                try:
                    while worker.poll() is None:
                        if time.monotonic() >= deadline:
                            raise TimeoutError('Study worker exceeded its lease deadline')
                        if log.stat().st_size > 8*1024**2:
                            raise LimitExceeded('Study worker log allowance exhausted')
                        if queue.ledger.state()['state'] in ('stopping','stopped'):
                            raise Stopped('Operator stop')
                        if time.monotonic() >= heartbeat:
                            _progress(queue,lease,usage,before,cpu,host,limits)
                            heartbeat = time.monotonic()+queue.config['heartbeat_seconds']
                        try:
                            worker.wait(timeout=0.5)
                        except subprocess.TimeoutExpired:
                            pass
                finally:
                    if worker.poll() is None:
                        stop_tree(host)
                        worker.wait(timeout=10)
                    _progress(queue,lease,usage,before,cpu,host,limits)
        finally:
            if worker.poll() is None:
                stop_tree(host)
                worker.wait(timeout=10)
    if not (folder/'response.json').exists():
        tail = log.read_bytes()[-1300:].decode('utf-8','replace')
        raise RuntimeError(f'Executor exited {worker.returncode} without a receipt. {tail}')
    response = _response(folder,message)
    usage['cpu_seconds'] = max(usage['cpu_seconds'],response['cpu_seconds'])
    if response['error'] or worker.returncode:
        raise RuntimeError(response['error'] or 'Nonzero executor exit')
    return response['result']


def perform(queue, lease, data, *, runtime=None, limits=None):
    """Charge success, failure and interruptions. The host never writes the ledger."""
    if not queue._matches(lease) or lease['role'] != data['role']:
        raise ValueError('Unowned queue lease')
    usage = empty_cost()
    before = stored(queue.root)
    try:
        result = _attempt(queue,lease,data,runtime,usage,before,limits)
        usage.update(wall_seconds=max(time.time()-lease['started'],usage['wall_seconds']),
                     storage_bytes=max(stored(queue.root)-before,0))
        if limits and any(usage[k]>cap for k,cap in limits.items()):
            raise LimitExceeded('Role exceeded remaining study allowance')
        if not queue.commit(lease,result,usage):
            raise RuntimeError('Result was fenced out')
        return result
    except BaseException as exc:
        usage.update(wall_seconds=max(time.time()-lease['started'],usage['wall_seconds']),
                     storage_bytes=max(stored(queue.root)-before,0))
        queue.fail(lease, f'{type(exc).__name__}: {exc}'[:1700], usage)
        raise


def reconcile(queue):
    """Execution ownership follows the exclusive controller lock, never a PID alone."""
    for lease in queue.current():
        folder = _folder(queue,lease)
        if lease['pid']:
            try:
                process = psutil.Process(lease['pid'])
                if process.create_time() == lease['created']:
                    if process.cmdline()[-3:] != ['-m','nomad_harness.study_executor',str(folder)]:
                        raise RuntimeError('Unexpected command for the recorded study worker')
                    stop_tree(process)
            except psutil.NoSuchProcess:
                pass
        usage = json.loads(lease['usage'])
        if (folder/'request.json').exists():
            message = json.loads((folder/'request.json').read_text(encoding='utf-8'))
            verify(message)
            if message['fence'] != lease['fence'] or message['config'] != queue.config:
                raise ValueError('Changed interrupted lease request')
            usage['storage_bytes'] = max(stored(queue.root)-message['storage_at_start'],0)
            if (folder/'response.json').exists():
                response = _response(folder,message)
                usage['cpu_seconds'] = max(usage['cpu_seconds'],response['cpu_seconds'])
                usage['wall_seconds'] = max(usage['wall_seconds'],response['seconds'])
        queue.fail(lease, 'Controller lease interrupted before atomic commit', usage)
