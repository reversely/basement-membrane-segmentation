"""OS-owned controller locks and scoped worker shutdown."""
import os
from pathlib import Path

import psutil


def lock_controller(handle):
    """Hold the exclusive lock until the caller closes its handle."""
    if os.name == 'nt':
        import msvcrt
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except PermissionError as exc:
            raise BlockingIOError('Controller already running') from exc
    else:
        import fcntl
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)


def controller_running(root):
    with (root/'controller.lock').open('a+b') as handle:
        try:
            lock_controller(handle)
        except BlockingIOError:
            return True
    return False


def stop_tree(worker):
    processes = worker.children(recursive=True) + [worker]
    for process in processes:
        try:
            process.kill()
        except psutil.NoSuchProcess:
            pass
    _, alive = psutil.wait_procs(processes, timeout=5)
    if alive:
        raise TimeoutError('Worker shutdown incomplete')


def stop_stale_worker(root, pid):
    try:
        worker = psutil.Process(pid)
        args = worker.cmdline()
        if (len(args) >= 5 and args[-4:-2] == ['-m', 'nomad_harness.worker']
                and Path(args[-2]).parent == root/'staging'
                and Path(args[-1]) == Path(args[-2]).with_suffix('.npz')):
            stop_tree(worker)
    except psutil.NoSuchProcess:
        pass
