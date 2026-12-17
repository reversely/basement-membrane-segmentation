"""Share read-only Python files. Each fit, calibration and prediction gets a fresh boundary."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
import uuid

from .ledger import canonical, digest_bytes


MAX_LOG_BYTES = 1024**2
MAX_ARRAY_BYTES = 64*1024**2


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.partial')
    with temporary.open('w', encoding='utf-8', newline='\n') as stream:
        stream.write(canonical(data))
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def _path(token):
    if not re.fullmatch('[0-9a-f]{32}', token):
        raise ValueError('Invalid runtime key')
    return Path(tempfile.gettempdir()).resolve()/('nomad-study-'+token)


def _profile(name):
    from . import windows_numeric as win
    ptr, value = win.P(), win.w.LPWSTR()
    code = win.make_profile(name, name, 'NOMAD study role', None, 0, win.c.byref(ptr))
    if code < 0:
        raise OSError(f'Cannot create isolated study profile ({code})')
    try:
        win.check(win.sid_string(ptr, win.c.byref(value)))
        return value.value
    finally:
        if value:
            win.free(value)
        win.free_sid(ptr)


def _profile_name(token, index):
    return f'nomad.study.{token}.{index}'


def recover(storage):
    """Call under the exclusive study lock, after fencing or stopping previous leases."""
    marker = Path(storage)/'staging'/'runtime.json'
    if not marker.exists():
        return
    from . import windows_numeric as win
    spec = json.loads(marker.read_text(encoding='utf-8'))
    base = _path(spec['token'])
    if (spec['owner'] != digest_bytes(os.fsencode(Path(storage).resolve()))
            or base.is_symlink() or base.is_junction() or base.resolve() != base):
        raise ValueError('Runtime owner or path changed')
    for i in range(spec['count']):
        result = win.drop_profile(_profile_name(spec['token'],i))
        # A controller shutdown can precede profile creation or interrupt cleanup.
        if result < 0 and (result & 0xffffffff) not in (0x80070002, 0x80070003, 0x80070490):
            raise OSError(f'Cannot retire study profile ({result})')
    if base.is_dir():
        shutil.rmtree(base)
    marker.unlink()


@contextmanager
def provision(storage, count):
    """Issue at most count unique grants. No grant can see a sibling's inputs or outputs."""
    if type(count) is not int or count <= 0:
        raise ValueError('A bounded set of role invocations is required')
    if os.name != 'nt':
        yield iter([None]*count)
        return
    from . import windows_numeric as win
    storage = Path(storage).resolve()
    marker = storage/'staging'/'runtime.json'
    if marker.exists():
        raise RuntimeError('An unreconciled study runtime exists')
    token = uuid.uuid4().hex
    base = _path(token)
    base.mkdir()
    atomic(marker, dict(token=token, count=count, owner=digest_bytes(os.fsencode(storage))))
    try:
        shared = base/'runtime'
        shared.mkdir()
        grants = []
        for i in range(count):
            sid = _profile(_profile_name(token,i))
            win.grant(shared, sid, 'RX')
            grants.append(dict(token=token, profile=sid, index=i))
        # Subdirectories inherit read access only. No data enters this tree.
        win.runtime(shared)
        yield iter(grants)
    finally:
        recover(storage)


def _tree(folder):
    for item in (folder, *folder.rglob('*')):
        if item.is_symlink() or item.is_junction() or item.is_file() and item.stat().st_nlink != 1:
            raise ValueError('Numeric grants cannot contain links')


def isolated(grant, source, inputs, output, timeout):
    from . import windows_numeric as win
    start = time.monotonic()
    base = _path(grant['token'])
    runtime = base/'runtime'
    index = grant['index']
    if (type(index) is not int or index < 0 or base.resolve() != base
            or not (runtime/'python.exe').is_file() or output.exists()):
        raise ValueError('Invalid, missing or already used role grant')
    text = grant['profile']
    sid = win.P()
    decode = win.api(win.security,'ConvertStringSidToSidW',win.w.BOOL,win.w.LPCWSTR,win.c.POINTER(win.P))
    win.check(decode(text,win.c.byref(sid)))
    slot = base/str(index)
    root = slot/'grant'
    acquired = False
    try:
        slot.mkdir()
        acquired = True
        root.mkdir()
        win.grant(root,text,'RX')
        for folder, name in ((source,'source'),(inputs,'input')):
            _tree(folder)
            shutil.copytree(folder,root/name)
        work = root/'out'
        work.mkdir()
        win.grant(work,text,'M')
        output.mkdir()
        log = output/'worker.log'
        env = {k:os.environ[k] for k in ('SystemRoot','windir','ProgramData','ProgramFiles','SystemDrive')}
        env.update(PATH=str(runtime)+';'+os.environ['SystemRoot']+'\\System32',TEMP=str(work),TMP=str(work),
                   USERPROFILE=str(work),LOCALAPPDATA=str(work),APPDATA=str(work),
                   OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
        args = [str(runtime/'python.exe'),'-I','-B',str(root/'source/policy/study_worker.py'),str(root/'input')]
        stats = win.execute(args,work,sid,env,timeout,log,MAX_LOG_BYTES)
        if log.stat().st_size > MAX_LOG_BYTES:
            raise ValueError('Excessive worker log')
        _tree(work)
        for item in work.iterdir():
            if not item.is_file() or item.suffix != '.npy' or item.stat().st_size > MAX_ARRAY_BYTES:
                raise ValueError('Invalid worker output')
            shutil.copyfile(item,output/item.name)
        return dict(**stats, log=log.read_text(encoding='utf-8',errors='replace'),
                    wall_seconds=time.monotonic()-start)
    finally:
        win.free(sid)
        if acquired and root.is_dir() and not root.is_symlink() and not root.is_junction():
            shutil.rmtree(root)
